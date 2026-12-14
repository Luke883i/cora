"""PR-06 actual Git worktree fixtures + independent expected policy outcomes."""
import copy
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from cora.guard import install_guard
from cora.guard_runtime import verify
from cora.transform import plan_rename_docs, apply_rename_docs
from cora.transform_stress import decision_mutated, oracle_by_contract, stress_transform
from cora.cli import main


def g(repo,*args):
    return subprocess.check_output(['git','-C',str(repo),*args],stderr=subprocess.STDOUT).decode().strip()


class RealGitTransformFixtures(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.repo=Path(self.temp.name)
        g(self.repo,'init','-q');g(self.repo,'config','user.name','Fixture')
        g(self.repo,'config','user.email','fixture@invalid.example')
        (self.repo/'docs').mkdir()
        (self.repo/'docs/old.md').write_text('# Legacy\nuse docs/old.md\n')
        (self.repo/'README.md').write_text('Link docs/old.md and docs/old.md.\n')
        g(self.repo,'add','.');g(self.repo,'commit','-qm','initial docs')
    def tearDown(self):self.temp.cleanup()
    def plan(self):return plan_rename_docs(self.repo,'docs/old.md','docs/new.md')
    def test_plan_deterministic(self):self.assertEqual(self.plan(),self.plan())
    def test_plan_never_changes_worktree(self):
        status=g(self.repo,'status','--porcelain')
        x=self.plan();self.assertEqual(x['edits'][0]['path'],'README.md')
        self.assertEqual(g(self.repo,'status','--porcelain'),status)
    def test_apply_updates_all_tracked_document_references(self):
        p=self.plan()
        receipt=apply_rename_docs(self.repo,p,approval=p['plan_digest'],test_command=['python','-c',"import pathlib; assert pathlib.Path('docs/new.md').exists(); assert 'docs/old.md' not in pathlib.Path('README.md').read_text()"])
        self.assertEqual(receipt['status'],'SCOPED_APPLIED_TESTS_PASSED')
        self.assertFalse((self.repo/'docs/old.md').exists())
        self.assertIn('docs/new.md',(self.repo/'README.md').read_text())
        self.assertIn('docs/new.md',(self.repo/'docs/new.md').read_text())
    def test_test_failure_rollback(self):
        p=self.plan()
        before={x:(self.repo/x).read_bytes() for x in ('README.md','docs/old.md')}
        with self.assertRaises(ValueError):apply_rename_docs(self.repo,p,approval=p['plan_digest'],test_command=['python','-c','raise SystemExit(42)'])
        self.assertEqual(before,{x:(self.repo/x).read_bytes() for x in before})
        self.assertFalse((self.repo/'docs/new.md').exists())
        self.assertEqual(g(self.repo,'status','--porcelain'),'')
    def test_failure_rollback_preserves_executable_mode(self):
        original = self.repo/'docs/old.md'
        original.chmod(0o755)
        g(self.repo,'add','docs/old.md');g(self.repo,'commit','-qm','exec document fixture')
        p=self.plan()
        expected_bytes=original.read_bytes()
        expected_mode=original.stat().st_mode & 0o777
        with self.assertRaisesRegex(ValueError,'verification command failed'):
            apply_rename_docs(self.repo,p,approval=p['plan_digest'],
                test_command=['python','-c','raise SystemExit(42)'])
        self.assertEqual(original.read_bytes(),expected_bytes)
        self.assertEqual(original.stat().st_mode & 0o777,expected_mode)
        self.assertEqual(g(self.repo,'status','--porcelain'),'')
        self.assertFalse((self.repo/'docs/new.md').exists())

    def test_verifier_mode_mutation_fails_closed_and_rolls_back(self):
        p=self.plan()
        original_bytes=(self.repo/'docs/old.md').read_bytes()
        with self.assertRaisesRegex(ValueError,'verifier altered an owned postimage'):
            apply_rename_docs(self.repo,p,approval=p['plan_digest'],
                test_command=['python','-c',
                    "import pathlib; pathlib.Path('docs/new.md').chmod(0o755)"])
        self.assertEqual((self.repo/'docs/old.md').read_bytes(),original_bytes)
        self.assertEqual((self.repo/'docs/old.md').stat().st_mode & 0o777,0o644)
        self.assertFalse((self.repo/'docs/new.md').exists())
        self.assertEqual(g(self.repo,'status','--porcelain'),'')

    def test_missing_verification_command_blocks(self):
        p=self.plan()
        with self.assertRaises(ValueError):apply_rename_docs(self.repo,p,approval=p['plan_digest'],test_command=[])
    def test_approval_mismatch_blocks(self):
        p=self.plan()
        with self.assertRaises(ValueError):apply_rename_docs(self.repo,p,approval='forged',test_command=['python','-c','print(1)'])
    def test_reforged_plan_rejected(self):
        p=self.plan();p['edits'][0]['before_sha256']='0'*64
        from cora.evidence import domain_hash
        p['plan_digest']=domain_hash('CORA:transform-plan:1',{k:v for k,v in p.items() if k!='plan_digest'})
        with self.assertRaises(ValueError):apply_rename_docs(self.repo,p,approval=p['plan_digest'],test_command=['python','-c','print(1)'])
    def test_stale_plan_after_new_commit_blocks(self):
        p=self.plan();(self.repo/'README.md').write_text('something new')
        g(self.repo,'add','.');g(self.repo,'commit','-qm','new commit')
        with self.assertRaises(ValueError):apply_rename_docs(self.repo,p,approval=p['plan_digest'],test_command=['python','-c','print(1)'])
    def test_dirty_worktree_blocks(self):
        (self.repo/'README.md').write_text('dirty')
        with self.assertRaises(ValueError):self.plan()
    def test_binary_references_block(self):
        (self.repo/'app.bin').write_bytes(b'\x00docs/old.md\x00')
        g(self.repo,'add','.');g(self.repo,'commit','-qm','binary')
        with self.assertRaises(ValueError):self.plan()
    def test_code_references_block(self):
        (self.repo/'main.py').write_text("print('docs/old.md')\n")
        g(self.repo,'add','.');g(self.repo,'commit','-qm','code reference')
        with self.assertRaises(ValueError):self.plan()
    def test_symlink_source_blocks(self):
        (self.repo/'docs/old.md').unlink();(self.repo/'docs/old.md').symlink_to('/etc/passwd')
        g(self.repo,'add','-A');g(self.repo,'commit','-qm','symlink')
        with self.assertRaises(ValueError):self.plan()
    def test_destination_collision_blocks(self):
        (self.repo/'docs/new.md').write_text('collision')
        g(self.repo,'add','.');g(self.repo,'commit','-qm','dest')
        with self.assertRaises(ValueError):self.plan()
    def test_unexpected_test_side_effect_rolls_back_owned_paths(self):
        p=self.plan()
        with self.assertRaises(ValueError):apply_rename_docs(self.repo,p,approval=p['plan_digest'],test_command=['python','-c',"import pathlib; pathlib.Path('unowned.txt').write_text('side effect')"])
        self.assertTrue((self.repo/'docs/old.md').exists())
        self.assertFalse((self.repo/'docs/new.md').exists())
        # This side effect is intentionally NOT claimed to be rolled back by CORA.
        self.assertTrue((self.repo/'unowned.txt').exists())
    def test_verifier_modification_of_postimage_is_rejected(self):
        p=self.plan()
        with self.assertRaises(ValueError):
            apply_rename_docs(self.repo,p,approval=p['plan_digest'],
                test_command=['python','-c',"import pathlib; pathlib.Path('README.md').write_text('tampered')"])
        self.assertEqual((self.repo/'README.md').read_text(), 'Link docs/old.md and docs/old.md.\n')
        self.assertTrue((self.repo/'docs/old.md').exists())
    def test_cli_end_to_end(self):
        with tempfile.TemporaryDirectory() as outside:
            p=Path(outside)/'plan.json';r=Path(outside)/'receipt.json'
            self.assertEqual(main(['plan-rename-doc',str(self.repo),'--old','docs/old.md','--new','docs/new.md','--output',str(p)]),0)
            plan=json.loads(p.read_text())
            self.assertEqual(main(['apply-rename-doc',str(self.repo),'--plan',str(p),'--approve',plan['plan_digest'],'--test-command','python -c "assert True"','--output',str(r)]),0)
            self.assertTrue(r.exists())


class LocalGuardFixtures(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.repo=Path(self.temp.name)
        g(self.repo,'init','-q');g(self.repo,'config','user.name','Fixture')
        g(self.repo,'config','user.email','fixture@invalid.example')
        for folder in ('apps/alpha','apps/beta'):
            (self.repo/folder).mkdir(parents=True)
        (self.repo/'apps/alpha/main.py').write_text('VALUE=1\n')
        (self.repo/'apps/beta/core.py').write_text('VALUE=2\n')
        g(self.repo,'add','.');g(self.repo,'commit','-qm','initial')
        install_guard(self.repo,['alpha=apps/alpha=apps.alpha','beta=apps/beta=apps.beta'])
        g(self.repo,'add','.');g(self.repo,'commit','-qm','install guard')
        self.base=g(self.repo,'rev-parse','HEAD')
    def tearDown(self):self.temp.cleanup()
    def test_guard_clean(self):self.assertEqual(verify(self.repo,self.base)['status'],'PASS_SCOPED')
    def test_cross_product_import_blocks(self):
        (self.repo/'apps/alpha/main.py').write_text('import apps.beta.core\n')
        g(self.repo,'add','.');g(self.repo,'commit','-qm','cross import')
        self.assertIn('cross_product_import',{x['kind'] for x in verify(self.repo,self.base)['violations']})
    def test_guard_replacement_cannot_hide_cross_product_change(self):
        import os
        (self.repo/'apps/alpha/main.py').write_text('import apps.beta.core\n')
        g(self.repo,'add','.');g(self.repo,'commit','-qm','cross import')
        head=g(self.repo,'rev-parse','HEAD')
        expected=verify(self.repo,self.base)
        self.assertIn('cross_product_import',{x['kind'] for x in expected['violations']})
        g(self.repo,'replace',head,self.base)
        self.assertEqual(verify(self.repo,self.base),expected)
        # Execute the copied stdlib-only guard, not an installed package import.
        proc=subprocess.run(['python',str(self.repo/'.cora/verify.py'),'--repo',str(self.repo),
                             '--base',self.base],capture_output=True,timeout=30,
                            env={**os.environ,'GIT_NO_REPLACE_OBJECTS':'0'})
        self.assertNotEqual(proc.returncode,0)
        self.assertEqual(json.loads(proc.stdout),expected)

    def test_guard_bootstrap_reads_original_base_policy(self):
        expected = verify(self.repo,self.base)
        earlier = g(self.repo,'rev-parse',self.base+'^')
        g(self.repo,'replace',self.base,earlier)
        self.assertEqual(verify(self.repo,self.base),expected)

    def test_dynamic_import_blocks(self):
        (self.repo/'apps/alpha/main.py').write_text("__import__('apps.beta.core')\n")
        g(self.repo,'add','.');g(self.repo,'commit','-qm','dynamic')
        self.assertIn('dynamic_import_unknown',{x['kind'] for x in verify(self.repo,self.base)['violations']})
    def test_relative_import_blocks(self):
        (self.repo/'apps/alpha/main.py').write_text('from . import util\n')
        g(self.repo,'add','.');g(self.repo,'commit','-qm','relative')
        self.assertIn('relative_import_unknown',{x['kind'] for x in verify(self.repo,self.base)['violations']})
    def test_guard_self_edit_blocks(self):
        p=self.repo/'.cora/policy.json';d=json.loads(p.read_text());d['exceptions']=['self-approve'];p.write_text(json.dumps(d))
        g(self.repo,'add','.');g(self.repo,'commit','-qm','policy bypass')
        # Runtime raises fail-closed for unsupported exceptions before paths analysis.
        with self.assertRaises(ValueError):verify(self.repo,self.base)
    def test_guard_source_change_blocks(self):
        p=self.repo/'.cora/verify.py';p.write_text(p.read_text()+'\n# bypass\n')
        g(self.repo,'add','.');g(self.repo,'commit','-qm','guard edit')
        self.assertIn('guard_or_workflow_changed',{x['kind'] for x in verify(self.repo,self.base)['violations']})
    def test_cross_product_rename_blocks(self):
        g(self.repo,'mv','apps/alpha/main.py','apps/beta/main.py')
        g(self.repo,'commit','-qm','cross move')
        self.assertIn('cross_product_move',{x['kind'] for x in verify(self.repo,self.base)['violations']})
    def test_standalone_guard_executes(self):
        p=subprocess.run(['python',str(self.repo/'.cora/verify.py'),'--repo',str(self.repo),'--base',self.base],capture_output=True)
        self.assertEqual(p.returncode,0,p.stderr)
    def test_guard_rejects_dirty_worktree(self):
        (self.repo/'apps/alpha/main.py').write_text('uncommitted')
        with self.assertRaises(ValueError):verify(self.repo,self.base)
    def test_missing_policy_fails_closed(self):
        (self.repo/'.cora/policy.json').unlink()
        with self.assertRaises(ValueError):verify(self.repo,self.base)
    def test_guard_rejects_invalid_declared_baseline_even_with_override(self):
        policy_path = self.repo / '.cora/policy.json'
        original = json.loads(policy_path.read_text())
        for bad in (None, 42, 'bad-commit', 'f' * 39):
            with self.subTest(declared_baseline=bad):
                changed = dict(original, baseline_commit=bad)
                policy_path.write_text(json.dumps(changed, sort_keys=True) + '\n')
                g(self.repo, 'add', '.'); g(self.repo, 'commit', '-qm', 'invalid baseline fixture')
                with self.assertRaisesRegex(ValueError, 'invalid policy baseline_commit'):
                    verify(self.repo, base=self.base)

    def test_guard_rejects_empty_product_collection(self):
        policy_path = self.repo / '.cora/policy.json'
        policy = json.loads(policy_path.read_text())
        policy['products'] = []
        policy_path.write_text(json.dumps(policy, sort_keys=True) + '\n')
        g(self.repo, 'add', '.'); g(self.repo, 'commit', '-qm', 'empty products fixture')
        with self.assertRaisesRegex(ValueError, 'invalid policy collections'):
            verify(self.repo, base=self.base)

    def test_guard_rejects_empty_product_identity_fields(self):
        policy_path = self.repo / '.cora/policy.json'
        original = json.loads(policy_path.read_text())
        for field in ('id', 'root', 'module_prefix'):
            with self.subTest(field=field):
                changed = json.loads(json.dumps(original))
                changed['products'][0][field] = ''
                policy_path.write_text(json.dumps(changed, sort_keys=True) + '\n')
                g(self.repo, 'add', '.'); g(self.repo, 'commit', '-qm', 'empty identity fixture')
                with self.assertRaisesRegex(ValueError, 'invalid product policy entry'):
                    verify(self.repo, base=self.base)

    def test_no_guard_overwrite(self):
        with self.assertRaises(ValueError):install_guard(self.repo,['alpha=apps/alpha=apps.alpha'])
    def test_installer_rejects_overlapping_roots(self):
        with tempfile.TemporaryDirectory() as td:
            x=Path(td);g(x,'init','-q');g(x,'config','user.name','Fixture');g(x,'config','user.email','fixture@invalid.example')
            (x/'README.md').write_text('ok');g(x,'add','.');g(x,'commit','-qm','base')
            with self.assertRaises(ValueError):install_guard(x,['a=apps=apps','b=apps/b=b'])



class EnforcedMethodGuardFixtures(unittest.TestCase):
    """Host-side source gate: physical original-Git fixtures, never Host approval."""
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.repo=Path(self.temp.name)
        g(self.repo,'init','-q')
        g(self.repo,'config','user.name','Independent Fixture')
        g(self.repo,'config','user.email','fixture@invalid.example')
        (self.repo/'src').mkdir()
        (self.repo/'src/main.py').write_text('VALUE=1\n')
        g(self.repo,'add','.')
        g(self.repo,'commit','-qm','initial source')
        install_guard(self.repo,['app=src=src'],require_method_plan=True)
        g(self.repo,'add','.')
        g(self.repo,'commit','-qm','install governed source gate')
        self.base=g(self.repo,'rev-parse','HEAD')

    def plan(self, **changes):
        data={'schema':'cora-agent-method-plan/1','base_commit':self.base,
              'goal':'Correctly update the observable application value',
              'actors':['developer','user'],
              'observable_behavior':'Application returns the updated deterministic value',
              'negative_oracle':'Regression test detects the old wrong value',
              'target_native_oracle':'Run original target native tests on approved runner',
              'rollback':'Revert the bounded source change and its plan',
              'changed_paths':['src/main.py'],
              'evidence_state':'PROPOSED_UNVERIFIED','authorization':'NONE'}
        data.update(changes)
        return data

    def change(self, plan=None, *, invalid_json=False):
        (self.repo/'src/main.py').write_text('VALUE=2\n')
        if invalid_json:
            (self.repo/'cora.agent-plan.json').write_text('not-json {')
        elif plan is not None:
            (self.repo/'cora.agent-plan.json').write_text(json.dumps(plan,sort_keys=True)+'\n')
        g(self.repo,'add','.')
        g(self.repo,'commit','-qm','candidate source and method plan')
        return verify(self.repo,self.base)

    def test_required_method_gate_accepts_only_a_source_plan(self):
        report=self.change(self.plan())
        self.assertEqual(report['status'],'PASS_SCOPED',report['violations'])
        self.assertEqual(report['method_evidence'],'COMMITTED_PLAN_UNVERIFIED')
        self.assertEqual(report['authorization'],'NONE')
        host=subprocess.run(['python',str(self.repo/'.cora/verify.py'),
                             '--repo',str(self.repo),'--base',self.base],capture_output=True)
        self.assertEqual(host.returncode,0,host.stderr)

    def test_missing_and_forged_method_plans_fail_closed(self):
        cases=(
            ('absent',None,False,'method_plan_missing'),
            ('stale-base',self.plan(base_commit='f'*40),False,'method_plan_stale_base'),
            ('wrong-diff',self.plan(changed_paths=['not-changed.py']),False,'method_plan_diff_mismatch'),
            ('fake-pass',self.plan(authorization='MERGE',evidence_state='PASS_SCOPED'),False,'method_authority_forbidden'),
            ('missing-negative',self.plan(negative_oracle=''),False,'method_plan_invalid'),
            ('missing-actor',self.plan(actors=[]),False,'method_plan_invalid'),
            ('unknown-authority',dict(self.plan(),approved_by='agent'),False,'method_plan_invalid'),
            ('malformed-json',None,True,'method_plan_invalid'),
        )
        self.assertEqual(len(cases),8)
        for label,plan,invalid_json,expected in cases:
            with self.subTest(case=label):
                g(self.repo,'reset','--hard',self.base)
                (self.repo/'cora.agent-plan.json').unlink(missing_ok=True)
                report=self.change(plan,invalid_json=invalid_json)
                self.assertEqual(report['status'],'BLOCKED')
                self.assertIn(expected,{v['kind'] for v in report['violations']})
                self.assertEqual(report['method_evidence'],'BLOCKED_MISSING_OR_INVALID_PLAN')
                self.assertEqual(report['authorization'],'NONE')

    def test_physical_guard_bypass_is_killed_by_independent_oracle(self):
        import importlib.util
        baseline=self.change(None)
        self.assertEqual(baseline['status'],'BLOCKED')
        source=Path(__file__).resolve().parents[1]/'src/cora/guard_runtime.py'
        text=source.read_text()
        anchor="if doc.get('method_gate') == METHOD_GATE:"
        self.assertEqual(text.count(anchor),1)
        mutant=self.repo.parent/'mutated_guard_runtime.py'
        mutant.write_text(text.replace(anchor,'if False:',1))
        spec=importlib.util.spec_from_file_location('mutated_guard',mutant)
        module=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        altered=module.verify(self.repo,self.base)
        self.assertEqual(altered['status'],'PASS_SCOPED','physical guard mutant must actually bypass')
        self.assertNotEqual(altered['status'],baseline['status'])

    def test_host_policy_self_downgrade_and_legacy_compatibility(self):
        from cora.guard_runtime import METHOD_GATE
        self.assertEqual(METHOD_GATE,'COMMITTED_SOURCE_PLAN_REQUIRED')
        self.change(self.plan())
        policy=self.repo/'.cora/policy.json'
        doc=json.loads(policy.read_text())
        doc['method_gate']='NOT_CONFIGURED'
        policy.write_text(json.dumps(doc))
        g(self.repo,'add','.')
        g(self.repo,'commit','-qm','attempt policy downgrade')
        with self.assertRaisesRegex(ValueError,'invalid required agent method gate'):
            verify(self.repo,self.base)



    def test_cli_host_opt_in_does_not_change_original_help_contract(self):
        import os
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as folder:
            repo=Path(folder)
            g(repo,'init','-q')
            g(repo,'config','user.name','Fixture')
            g(repo,'config','user.email','fixture@invalid.example')
            (repo/'src').mkdir()
            (repo/'src/app.py').write_text('VALUE=1\n')
            g(repo,'add','.')
            g(repo,'commit','-qm','base')
            with patch.dict(os.environ, {'CORA_REQUIRE_METHOD_PLAN':'SOURCE_PLAN_REQUIRED'}):
                self.assertEqual(main(['guard-install',str(repo),'--product','app=src=src']),0)
            self.assertEqual(json.loads((repo/'.cora/policy.json').read_text())['method_gate'],
                             'COMMITTED_SOURCE_PLAN_REQUIRED')
        with patch.dict(os.environ, {'CORA_REQUIRE_METHOD_PLAN':'untrusted'},clear=False):
            with self.assertRaises(ValueError):
                install_guard(self.repo,['app=src=src'],require_method_plan='untrusted')


class StressRules(unittest.TestCase):
    def test_oracle_edge_states(self):
        for n in range(1<<16):
            self.assertEqual(decision_mutated(n)[0],oracle_by_contract(n))
    def test_1m_unique_at_small_scale(self):
        v=stress_transform(seed=883,cases=5000)
        self.assertEqual((v['distinct_risk_vectors'],v['mismatches']), (5000,0))
    def test_invalid(self):
        with self.assertRaises(ValueError):stress_transform(cases=1000001)

if __name__=='__main__':unittest.main()
