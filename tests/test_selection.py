"""Independent Git fixture oracle for the experimental conservative selector."""
from __future__ import annotations

import copy
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from cora.cli import main
from cora.evidence import domain_hash
from cora.selection import (selection_from_dossier, select_file,
                            verify_selection, PROTECTED_ROLES)
from cora.selection_stress import (stress_selection, model_selection,
                                   oracle_bit_spec, FAMILIES)


def git(repo, *args):
    return subprocess.check_output(['git','-C',str(repo),*args],stderr=subprocess.STDOUT).decode().strip()


class SelectionOnRealGit(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.repo = Path(self.t.name)
        git(self.repo,'init','-q')
        git(self.repo,'config','user.name','Independent Fixture')
        git(self.repo,'config','user.email','test@invalid.example')
        (self.repo/'src').mkdir()
        (self.repo/'src/main.py').write_text('import src.lib\n')
        (self.repo/'src/lib.py').write_text('VALUE=1\n')
        (self.repo/'src/dead_candidate.py').write_text('VALUE=2\n')
        (self.repo/'src/fake_test.py').write_text('VALUE=3\n')
        (self.repo/'docs').mkdir()
        (self.repo/'docs/arbitrary.txt').write_text('contract fixture\n')
        ontology={'schema':'cora-ontology/1', 'products':[
            {'id':'widget','roots':['src','docs'],'entrypoints':['src/main.py']}],
            'software':[{'id':'engine','roots':['src'],'product_ids':['widget']}]}
        # Commit role declarations separately from use; file names are irrelevant.
        roles={'schema':'cora-artifact-roles/1','rules':[
            {'pattern':'src/*.py','roles':['SOFTWARE_SOURCE'], 'rationale':'Declared software source files'},
            {'pattern':'docs/arbitrary.txt','roles':['CONTRACT_VERIFIER','FIXTURE'], 'rationale':'Declares an overlapping contract fixture and verifier role'},
        ]}
        (self.repo/'cora.ontology.json').write_text(json.dumps(ontology))
        (self.repo/'cora.artifact-roles.json').write_text(json.dumps(roles))
        git(self.repo,'add','.');git(self.repo,'commit','-qm','independent fixture')
        self.commit=git(self.repo,'rev-parse','HEAD')
    def tearDown(self):self.t.cleanup()

    def test_oracle_inbound_import_retains(self):
        x=select_file(self.repo,'src/lib.py')
        self.assertEqual(x['selection']['state'],'RETAIN_EVIDENCED')
        self.assertIn('static_import_candidate_inbound',x['selection']['positive_triggers'])
        self.assertFalse(x['selection']['safe_deletion_proven'])
        self.assertTrue(verify_selection(self.repo,x))

    def test_oracle_entrypoint_retains(self):
        x=select_file(self.repo,'src/main.py')
        self.assertEqual(x['selection']['state'],'RETAIN_EVIDENCED')
        self.assertIn('declared_entrypoint',x['selection']['positive_triggers'])

    def test_oracle_undeclared_test_filename_not_proof(self):
        x=select_file(self.repo,'src/fake_test.py')
        self.assertEqual(x['selection']['state'],'INVESTIGATE')
        self.assertEqual(x['selection']['authorized_action'],'NONE')

    def test_oracle_protected_roles_override_name(self):
        x=select_file(self.repo,'docs/arbitrary.txt')
        self.assertEqual(x['selection']['state'],'RETAIN_EVIDENCED')
        self.assertIn('declared_role:CONTRACT_VERIFIER',x['selection']['positive_triggers'])
        self.assertIn('declared_role:FIXTURE',x['selection']['positive_triggers'])

    def test_candidate_never_dead_code_claim(self):
        x=select_file(self.repo,'src/dead_candidate.py')
        self.assertTrue(x['selection']['selected_for_investigation'])
        self.assertFalse(x['selection']['dead_code_proven'])
        self.assertGreater(len(x['selection']['unclosed_obligations']),5)

    def test_dirty_tree_does_not_change_git_scope(self):
        x=select_file(self.repo,'src/dead_candidate.py')
        (self.repo/'src/dead_candidate.py').write_text('import irrelevant\n')
        self.assertEqual(x,select_file(self.repo,'src/dead_candidate.py'))
        self.assertTrue(verify_selection(self.repo,x))

    def test_signed_looking_forgery_rejected(self):
        x=select_file(self.repo,'src/dead_candidate.py')
        x['selection']['authorized_action']='DELETE'
        x['selection_digest']=domain_hash('CORA:selection:1',{k:v for k,v in x.items() if k!='selection_digest'})
        with self.assertRaises(ValueError):verify_selection(self.repo,x)

    def test_untracked_file_refused(self):
        (self.repo/'not-tracked.py').write_text('x=1')
        with self.assertRaises(ValueError):select_file(self.repo,'not-tracked.py')

    def test_missing_graph_blocks_selection(self):
        (self.repo/'cora.ontology.json').unlink()
        git(self.repo,'add','-A');git(self.repo,'commit','-qm','ontology removed')
        x=select_file(self.repo,'src/dead_candidate.py')
        self.assertEqual(x['selection']['state'],'DEBT_BLOCKED')

    def test_missing_roles_blocks_selection(self):
        (self.repo/'cora.artifact-roles.json').unlink()
        git(self.repo,'add','-A');git(self.repo,'commit','-qm','roles removed')
        x=select_file(self.repo,'src/dead_candidate.py')
        self.assertEqual(x['selection']['state'],'DEBT_BLOCKED')

    def test_undecidable_runtime_remains_unknown(self):
        x=select_file(self.repo,'src/dead_candidate.py')
        self.assertIn('all_runtime_paths_and_traffic',x['selection']['unclosed_obligations'])
        self.assertIn('cross_repository_and_external_consumers',x['selection']['unclosed_obligations'])

    def test_unresolved_symlink_blocks(self):
        (self.repo/'src/link.py').symlink_to('/etc/passwd')
        git(self.repo,'add','.');git(self.repo,'commit','-qm','symlink')
        x=select_file(self.repo,'src/link.py')
        self.assertEqual(x['selection']['state'],'DEBT_BLOCKED')
        self.assertEqual(x['selection']['authorized_action'],'NONE')

    def test_missing_product_ownership_blocks(self):
        (self.repo/'outside.py').write_text('VALUE=10\n')
        role_file=self.repo/'cora.artifact-roles.json'
        roles=json.loads(role_file.read_text())
        roles['rules'].append({'pattern':'outside.py','roles':['SOFTWARE_SOURCE'], 'rationale':'Explicit role, deliberately missing product owner'})
        role_file.write_text(json.dumps(roles))
        git(self.repo,'add','.');git(self.repo,'commit','-qm','unassigned file')
        x=select_file(self.repo,'outside.py')
        self.assertEqual(x['selection']['state'],'DEBT_BLOCKED')

    def test_declared_role_change_is_commit_scoped(self):
        original=select_file(self.repo,'src/fake_test.py')
        role_file=self.repo/'cora.artifact-roles.json'
        roles=json.loads(role_file.read_text())
        roles['rules'].append({'pattern':'src/fake_test.py','roles':['TEST'], 'rationale':'Explicit newly reviewed test role'})
        role_file.write_text(json.dumps(roles))
        git(self.repo,'add','.');git(self.repo,'commit','-qm','role change')
        changed=select_file(self.repo,'src/fake_test.py')
        self.assertEqual(changed['selection']['state'],'RETAIN_EVIDENCED')
        self.assertNotEqual(original['selection_digest'],changed['selection_digest'])
        self.assertTrue(verify_selection(self.repo,original))

    def test_invalid_subject_refused(self):
        with self.assertRaises(ValueError):select_file(self.repo,'../etc/passwd')

    def test_cli_end_to_end(self):
        with tempfile.TemporaryDirectory() as d:
            x=Path(d)/'selection.json'
            self.assertEqual(main(['select-file',str(self.repo),'--path','src/lib.py','--output',str(x)]),0)
            self.assertTrue(x.exists())
            self.assertEqual(main(['verify-selection',str(x),'--repo',str(self.repo)]),0)


class SelectionPolicyProperties(unittest.TestCase):
    def test_all_families_match_oracle_at_boundary_bits(self):
        for family in range(len(FAMILIES)):
            for flags in [0,63,127,255,511,(1<<20)-1, ((1<<20)-1) - (1<<6)]:
                self.assertEqual(model_selection(flags,family)[0],oracle_bit_spec(flags,family))

    def test_no_automatic_removal_anywhere_in_contract(self):
        x=stress_selection(seed=883,cases=10001)
        self.assertEqual((x['mismatches'],x['authorized_destructive_changes']), (0,0))

    def test_replay_is_byte_identical(self):
        self.assertEqual(stress_selection(seed=73,cases=4000),stress_selection(seed=73,cases=4000))

    def test_invalid_cases_refused(self):
        with self.assertRaises(ValueError):stress_selection(cases=1_000_001)

    def test_retain_monotonic_when_adding_positive_reference(self):
        for family in range(24):
            for mask in [63, 63|(1<<14),63|(1<<18)]:
                orig=model_selection(mask,family)[0]
                after=model_selection(mask|(1<<6),family)[0]
                if orig!='DEBT_BLOCKED':self.assertEqual(after,'RETAIN_EVIDENCED')

    def test_unknown_not_removal_authority(self):
        for role in PROTECTED_ROLES:self.assertIsInstance(role,str)
        x=stress_selection(cases=333)
        self.assertEqual(x['authorized_destructive_changes'],0)



class CiSchedulingSourceContract(unittest.TestCase):
    """Fail-closed CI owner/source contract; runner time needs external readback."""

    @staticmethod
    def _workflow_sources():
        root = Path(__file__).resolve().parents[1] / '.github' / 'workflows'
        return {p.name: p.read_text('utf-8') for p in root.glob('*.yml')}

    @staticmethod
    def _issues(workflows):
        errors = []
        cancel = "cancel-in-progress: ${{ github.event_name == 'pull_request' }}"
        if len(workflows) != 14:
            errors.append('workflow-owner-count-drift')
        seen = set()
        for path, source in sorted(workflows.items()):
            name = source.splitlines()[0] if source else ''
            if (not name.startswith('name: CORA | ') or name in seen
                    or __import__('re').search(r'(?i)\bpr[-_# ]?\d+\b', name)):
                errors.append(path + ':owner-identity')
            seen.add(name)
            if source.count('concurrency:') != 1 or cancel not in source:
                errors.append(path + ':pr-supersession-or-main-boundary')
            if '  pull_request:' not in source:
                errors.append(path + ':missing-pr-entry')
            if __import__('re').search(r'(?m)^\s+paths(?:-ignore)?:', source):
                errors.append(path + ':unproven-impact-selection')
        semantic = workflows.get('ci-semantic-lattice.yml', '')
        for job in ('diagnostic-unit-discovery', 'diagnostic-unit-discovery-313'):
            conditional = ("  " + job + ":\n    needs: [semantic-lattice]\n"
                           "    if: ${{ failure() && needs.semantic-lattice.result == 'failure' }}")
            if conditional not in semantic:
                errors.append(job + ':duplicate-unconditional-unit-suite')
        if ("coverage run --branch --source=src/cora -m unittest discover -s tests -q"
                not in semantic or "python-version: ['3.11', '3.13']" not in semantic):
            errors.append('semantic-lattice:missing-native-suite')
        # The full source suite, two original-Git paper campaigns and 162
        # physical DOCX lesions share one Python matrix job. A 50-minute job
        # budget cancelled the 3.13 candidate at its last source oracle.
        # Increase the bounded budget, but never omit or soften the oracles.
        semantic_parts = semantic.split('  semantic-lattice:\n', 1)
        primary = (semantic_parts[1].split('  diagnostic-unit-discovery:\n', 1)[0]
                   if len(semantic_parts) == 2 else '')
        budget = __import__('re').search(r'(?m)^    timeout-minutes: (\d+)\s*$', primary)
        if (not budget or not 70 <= int(budget.group(1)) <= 90):
            errors.append('semantic-lattice:bounded-runtime-budget')
        required_scoped_oracles = (
            'C6-C7 full unit regression with measured branch coverage',
            'Rebuild byte-pinned observer paper and replay 147 Word / 10k model faults',
            'Rebuild scientific paper and falsify 162 physical DOCX faults on exact HEAD',
            "assert audit['negative_physical_docx_mutations']==162",
            "audit['negatives_rejected']==162",
            "assert audit['survivors']==[] and audit['false_positives']==[]",
            'Archive evidence with explicit limitations',
            'if: always()',
            'test "$(git rev-parse HEAD)" = "$EXPECTED_SHA"',
        )
        if (any(term not in primary for term in required_scoped_oracles)
                or 'continue-on-error: true' in primary
                or 'if: false' in primary or '|| true' in primary):
            errors.append('semantic-lattice:original-oracles-bypassed')
        one = workflows.get('ci-one-run-integrated.yml', '')
        # Integrated-source executes original Git history plus full source-
        # only cross-repository pilots; the Python 3.11 job was cancelled at
        # the original 50-minute job budget, not by a failed source oracle.
        # Preserve a finite runtime cap without waiving original checks.
        integrated_parts = one.split('  integrated-source:\n', 1)
        integrated = (integrated_parts[1].split('  pr36-native-owner:\n', 1)[0]
                      if len(integrated_parts) == 2 else '')
        integrated_timeout = __import__('re').search(
            r'(?m)^    timeout-minutes: (\d+)\s*$', integrated)
        if not integrated_timeout or not 70 <= int(integrated_timeout.group(1)) <= 90:
            errors.append('integrated-source:bounded-job-timeout')
        original_integrated_oracles = (
            "python-version: ['3.11', '3.13']",
            'fail-fast: false',
            'Exact original candidate HEAD',
            'PR37 original-Git, 10k DoD mutants',
            'PR38 305 Git-commit units',
            'PR39 four-gate DoD',
            'PR50 portable reticular source contract and real negative target fixtures',
            'PR50 real public Git target source-only replay (Teddy and NILO)',
            'git clone --quiet https://github.com/Luke883i/teddy.git',
            'git clone --quiet https://github.com/Luke883i/NILO.git',
            'git clone --quiet https://github.com/Luke883i/lumen.git',
            '--portable-parse-js',
            'cora verify-process "/tmp/cora-pr50/$target.json"',
            "assert r['governed_status']=='BLOCKED_EXTERNAL'",
            "assert r['gold']['native_witnesses_bound']==0",
            "assert r['gold']['authorization']=='NONE'",
            'Preserve local source evidence without claiming independent attestation',
            'if: always()',
        )
        if (any(marker not in integrated for marker in original_integrated_oracles)
                or integrated.count('--portable-parse-js') != 2
                or 'continue-on-error: true' in integrated
                or 'if: false' in integrated or '|| true' in integrated):
            errors.append('integrated-source:critical-oracle-bypass')
        parts = one.split('  pr36-native-owner:\n', 1)
        block = parts[1].split('  diagnose-comprehensive:\n', 1)[0] if len(parts) == 2 else ''
        required = ('cora verify-process /tmp/cora-one-run.json --repo . --one-run --atlas-json /tmp/cora-one-run-atlas.json --atlas-html /tmp/cora-one-run.html',
                    '--model-stress-cases 100000',
                    "python -m unittest discover -s tests -p 'test_one_run_orchestration.py' -v",
                    'cmp /tmp/cora-one-run-100k.json /tmp/cora-one-run-100k-replay.json',
                    'r["unauthorized_promotions"]==0',
                    'not a["release_authorized"]',
                    "python-version: ['3.11', '3.13']")
        if any(x not in block for x in required):
            errors.append('pr36:required-original-git-coverage-lost')
        if ('PR36 replay underlying deterministic original source-process receipt' in block
                or 'PR36 verify one-run JSON original source identity' in block):
            errors.append('pr36:redundant-direct-replay')
        diag_parts = one.split('  diagnose-comprehensive:\n', 1)
        if len(diag_parts) != 2 or '  diagnose-visible:\n' not in diag_parts[1]:
            errors.append('pr37:missing-fast-diagnostic')
        else:
            diag, visible = diag_parts[1].split('  diagnose-visible:\n', 1)
            checks = (
                "if: ${{ github.event_name == 'pull_request' }}",
                "ref: ${{ github.event.pull_request.head.sha || github.sha }}",
                "cora process-run . --revision HEAD --process full --one-run --profile comprehensive",
                "cora verify-process /tmp/cora-pr37-diagnostic/run.json --repo . --one-run",
                "'model_optin_absent':a['baseline_pr36']['model_stress']=={",
                "'g_future_status':future.get('catalog_status')=='SOURCE_CATALOG_COVERED_NOT_BEHAVIORAL_PROOF'",
                "echo \"exit_code=$status\" >> \"$GITHUB_OUTPUT\"",
            )
            if (any(term not in diag for term in checks) or
                    '--model-stress-cases 100000' in diag or
                    "if: ${{ always() && needs.diagnose-comprehensive.result == 'success' }}" not in visible or
                    'run: test "$STATUS" -eq 0' not in visible):
                errors.append('pr37:fast-diagnostic-and-fail-visibility-degraded')
        if 'PR36 execute original Git one-run methods' in workflows.get('ci-documentation.yml', ''):
            errors.append('documentation:duplicate-pr36-owner')
        selection = workflows.get('ci-selection.yml', '')
        if (selection.count('cora stress-selection --seed 883 --cases 1000000') != 2
                or 'cmp /tmp/selection-a.json /tmp/selection-b.json' not in selection):
            errors.append('selection:dual-1m-source-replay-degraded')
        selector_checks = (
            'ref: ${{ github.event.pull_request.head.sha || github.sha }}',
            'fetch-depth: 0',
            'persist-credentials: false',
            'python -m pip install .',
            'python -m unittest discover -s tests -p test_selection.py -v',
            'test "$(git rev-parse HEAD)" = "$EXPECTED_SHA"',
            'cora select-file . --revision HEAD --path src/cora/selection.py',
            'cora verify-selection /tmp/selection.json --repo .',
            'not x["selection"]["safe_deletion_proven"]',
        )
        if (any(term not in selection for term in selector_checks) or
                'continue-on-error: true' in selection or '|| true' in selection):
            errors.append('selection:original-head-test-and-replay-degraded')
        return sorted(errors)

    def test_all_required_ci_owners_and_impact_unknown_fail_closed(self):
        self.assertEqual(self._issues(self._workflow_sources()), [])

    def test_thirteen_real_ci_config_counterexamples(self):
        base = self._workflow_sources()
        mutants = (
            ('ci-documentation.yml', 'concurrency:', 'missing-ci-owner-key:'),
            ('ci-documentation.yml',
             "cancel-in-progress: ${{ github.event_name == 'pull_request' }}",
             'cancel-in-progress: true'),
            ('ci-documentation.yml', '  pull_request:',
             '  pull_request:\n    paths-ignore: [README.md]'),
            ('ci-semantic-lattice.yml', '    needs: [semantic-lattice]', '    needs: []'),
            ('ci-semantic-lattice.yml',
             "    if: ${{ failure() && needs.semantic-lattice.result == 'failure' }}",
             '    if: ${{ always() }}'),
            ('ci-one-run-integrated.yml',
             'cora process-run . --revision HEAD --process full --one-run --output /tmp/cora-one-run.json --atlas-json /tmp/cora-one-run-atlas.json --atlas-html /tmp/cora-one-run.html --model-stress-cases 100000',
             'cora process-run . --revision HEAD --process full --one-run --output /tmp/cora-one-run.json --atlas-json /tmp/cora-one-run-atlas.json --atlas-html /tmp/cora-one-run.html --model-stress-cases 0'),
            ('ci-one-run-integrated.yml',
             'cora verify-process /tmp/cora-one-run.json --repo . --one-run',
             'echo forged-PASS'),
            ('ci-one-run-integrated.yml',
             'cora verify-process /tmp/cora-one-run.json --repo . --one-run --atlas-json /tmp/cora-one-run-atlas.json --atlas-html /tmp/cora-one-run.html',
             'cora verify-process /tmp/cora-one-run.json --repo . --one-run --atlas-json /tmp/cora-one-run-atlas.json --atlas-html /tmp/forged.html'),
            ('ci-selection.yml', 'cora stress-selection --seed 883 --cases 1000000',
             'echo finite model NOT_RUN'),
            ('ci-one-run-integrated.yml',
             "if: ${{ github.event_name == 'pull_request' }}",
             "if: ${{ false }}"),
            ('ci-one-run-integrated.yml',
             "cora verify-process /tmp/cora-pr37-diagnostic/run.json --repo . --one-run",
             "echo unverified-dossier"),
            ('ci-selection.yml',
             'ref: ${{ github.event.pull_request.head.sha || github.sha }}',
             'ref: ${{ github.sha }}'),
            ('ci-selection.yml',
             'cora verify-selection /tmp/selection.json --repo .',
             'echo forged-selection-pass'),
        )
        for path, old, altered in mutants:
            with self.subTest(path=path, altered=altered):
                self.assertIn(old, base[path])
                changed = dict(base)
                changed[path] = base[path].replace(old, altered, 1)
                self.assertTrue(self._issues(changed))
        self.assertEqual(len(mutants), 13)

    def test_semantic_lattice_runtime_budget_and_oracle_mutations(self):
        original = self._workflow_sources()
        source = original['ci-semantic-lattice.yml']
        # Independent negative controls: a raised timeout is not permission to
        # hide a timeout, skip physical lesions or forge source acceptance.
        alterations = (
            ('    timeout-minutes: 75', '    timeout-minutes: 50',
             'semantic-lattice:bounded-runtime-budget'),
            ('    timeout-minutes: 75', '    timeout-minutes: 121',
             'semantic-lattice:bounded-runtime-budget'),
            ('Rebuild scientific paper and falsify 162 physical DOCX faults on exact HEAD',
             'Paper review skipped', 'semantic-lattice:original-oracles-bypassed'),
            ("assert audit['negative_physical_docx_mutations']==162",
             "assert audit['negative_physical_docx_mutations']==0",
             'semantic-lattice:original-oracles-bypassed'),
            ('Rebuild byte-pinned observer paper and replay 147 Word / 10k model faults',
             'Paper replay skipped', 'semantic-lattice:original-oracles-bypassed'),
            ('    timeout-minutes: 75',
             '    timeout-minutes: 75\n    continue-on-error: true',
             'semantic-lattice:original-oracles-bypassed'),
            ('    timeout-minutes: 75',
             '    timeout-minutes: 75\n    if: false',
             'semantic-lattice:original-oracles-bypassed'),
            ("assert audit['survivors']==[] and audit['false_positives']==[]",
             'print("falsifier passed")',
             'semantic-lattice:original-oracles-bypassed'),
        )
        self.assertEqual(self._issues(original), [])
        for old, replacement, expected in alterations:
            with self.subTest(mutated=old):
                self.assertIn(old, source)
                changed = dict(original)
                changed['ci-semantic-lattice.yml'] = source.replace(old, replacement, 1)
                self.assertIn(expected, self._issues(changed))
        self.assertEqual(len(alterations), 8)

    def test_integrated_source_budget_and_oracle_counterexamples(self):
        original = self._workflow_sources()
        source = original['ci-one-run-integrated.yml']
        prefix, opening, remainder = source.partition('  integrated-source:\n')
        integrated, closing, suffix = remainder.partition('  pr36-native-owner:\n')
        self.assertTrue(opening and closing)
        mutations = (
            ('    timeout-minutes: 75', '    timeout-minutes: 50',
             'integrated-source:bounded-job-timeout'),
            ('    timeout-minutes: 75', '    timeout-minutes: 121',
             'integrated-source:bounded-job-timeout'),
            ('    timeout-minutes: 75', '    timeout-minutes: 75\n    if: false',
             'integrated-source:critical-oracle-bypass'),
            ('    timeout-minutes: 75',
             '    timeout-minutes: 75\n    continue-on-error: true',
             'integrated-source:critical-oracle-bypass'),
            ('PR50 real public Git target source-only replay (Teddy and NILO)',
             'PR50 target replay not run',
             'integrated-source:critical-oracle-bypass'),
            ('git clone --quiet https://github.com/Luke883i/teddy.git',
             'echo no-teddy-source',
             'integrated-source:critical-oracle-bypass'),
            ('git clone --quiet https://github.com/Luke883i/NILO.git',
             'echo no-nilo-source',
             'integrated-source:critical-oracle-bypass'),
            ('git clone --quiet https://github.com/Luke883i/lumen.git',
             'echo no-lumen-source',
             'integrated-source:critical-oracle-bypass'),
            ('cora verify-process "/tmp/cora-pr50/$target.json"',
             'echo no-exact-head-replay',
             'integrated-source:critical-oracle-bypass'),
            ('--portable-parse-js', '--no-portable-parse-js',
             'integrated-source:critical-oracle-bypass'),
            ("assert r['gold']['native_witnesses_bound']==0",
             "assert True # fake native witness",
             'integrated-source:critical-oracle-bypass'),
            ("assert r['gold']['authorization']=='NONE'",
             "assert True # fabricated authority",
             'integrated-source:critical-oracle-bypass'),
            ("python-version: ['3.11', '3.13']",
             "python-version: ['3.13']",
             'integrated-source:critical-oracle-bypass'),
        )
        self.assertEqual(self._issues(original), [])
        for marker, lesion, error in mutations:
            with self.subTest(lesion=marker):
                self.assertIn(marker, integrated)
                mutated = dict(original)
                # Mutate the owning job, not an unrelated Python matrix job.
                mutated['ci-one-run-integrated.yml'] = (
                    prefix + opening + integrated.replace(marker, lesion, 1)
                    + closing + suffix)
                self.assertIn(error, self._issues(mutated))
        self.assertEqual(len(mutations), 13)

    def test_source_cost_metrics_not_claimed_as_runner_benchmark(self):
        paths = self._workflow_sources()
        summary = {
            'owners': len(paths),
            'pr_supersession_configured': sum(
                "cancel-in-progress: ${{ github.event_name == 'pull_request' }}" in s
                for s in paths.values()),
            'pr16_suite_source_invocations': paths['ci-semantic-lattice.yml'].count(
                'coverage run --branch --source=src/cora -m unittest discover -s tests -q'),
            'pr16_diagnostic_runs_on_green': 0,
            'pr36_redundant_direct_replays': 0,
            'scope': 'SOURCE_ONLY_NOT_RUNNER_TIME',
        }
        self.assertEqual(summary['pr_supersession_configured'], 14)
        self.assertEqual(summary['pr16_suite_source_invocations'], 3)
        print('CORA_CI_OWNER_COST ' + json.dumps(summary, sort_keys=True))

if __name__=='__main__':unittest.main()
