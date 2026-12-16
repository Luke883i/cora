"""Verify a source-only extension in existing CORA owners and original reticulum."""
from __future__ import annotations
import csv
import hashlib
import json
import copy
import unittest
from pathlib import Path
from cora.reticulum import MODEL, EXTERNAL, REFUTED, assess_cut, ordered_cut, invalidated_witnesses

ROOT=Path(__file__).resolve().parents[1]
OWNER=ROOT/'.cora/contracts/dod/pr99-portable-universal-dod.json'
SOURCE=ROOT/'.cora/assurance/convergence-source-reference.json'
CENSUS=ROOT/'.cora/assurance/convergence-issue-register.csv'

class ConvergenceOwnerTests(unittest.TestCase):
    def setUp(self):
        self.extension=json.loads(OWNER.read_text())['continuous_convergence_extension']
        self.reference=json.loads(SOURCE.read_text())
        with CENSUS.open(newline='') as handle:self.issues=list(csv.DictReader(handle))

    def test_owner_reference_and_complete_source_crosswalk(self):
        x=self.extension;r=self.reference
        self.assertEqual(x['schema'],'cora-continuous-convergence-owner-extension/1')
        self.assertEqual(x['authority'],'NONE')
        self.assertEqual(x['status'],'SOURCE_CONTRACT_ONLY_NOT_PRODUCT_ACCEPTANCE')
        self.assertEqual(x['origin_reference']['proposal'],SOURCE.relative_to(ROOT).as_posix())
        self.assertEqual(x['origin_reference']['issue_register'],CENSUS.relative_to(ROOT).as_posix())
        self.assertEqual(len(self.issues),109)
        self.assertEqual(len({i['id'] for i in self.issues}),109)
        self.assertEqual(len({i['action_id'] for i in self.issues}),20)
        self.assertEqual(len(r['tasks']),20)
        self.assertEqual({i['action_id'] for i in self.issues},{t['id'] for t in r['tasks']})
        self.assertEqual(len(r['nodes']),37)
        self.assertEqual(len(r['goals']),6)
        self.assertEqual(len(r['channel_scope']),4)
        self.assertEqual(x['origin_reference']['relations_original_count'],649)
        self.assertEqual(x['origin_reference']['relations_original_sha256'],
                         '899a5b61029d737ce7080c9d91162b4298313cf03bbaa1a30a0c296b3669df3f')
        self.assertEqual(len(x['local_dod']),5)
        self.assertEqual(len(x['checklists']),4)

    def test_reticulum_original_owner_external_and_refutation(self):
        nodes=rnodes=[{'id':n['id'],'scope':n['scope'],'depends_on':n['depends_on']} for n in self.reference['nodes']]
        root='GOVERNED_PRODUCT_CONVERGENCE'
        order=ordered_cut(nodes,root)
        leaves={n['id'] for n in nodes if not n['depends_on'] and n['id'] in order}
        model={n['id']:MODEL for n in nodes if n['id'] in leaves and n['scope']!='EXTERNAL'}
        statuses=assess_cut(nodes,root,model)
        self.assertEqual(statuses['states']['EXTERNAL_BRANCH_ENFORCEMENT'],EXTERNAL)
        self.assertEqual(statuses['status'],EXTERNAL)
        model['GIT_OUTPUT_BOUNDED']=REFUTED
        self.assertEqual(assess_cut(nodes,root,model)['status'],REFUTED)

    def test_negative_missing_leaf_cycle_and_false_promotion(self):
        nodes=[{'id':n['id'],'scope':n['scope'],'depends_on':n['depends_on']} for n in self.reference['nodes']]
        broken=[n for n in nodes if n['id']!='GIT_OUTPUT_BOUNDED']
        with self.assertRaisesRegex(ValueError,'dangling'):ordered_cut(broken,'GOVERNED_PRODUCT_CONVERGENCE')
        cycle=copy.deepcopy(nodes);cycle[0]['depends_on']=['GOVERNED_PRODUCT_CONVERGENCE']
        with self.assertRaisesRegex(ValueError,'cycle'):ordered_cut(cycle,'GOVERNED_PRODUCT_CONVERGENCE')
        with self.assertRaises(ValueError):assess_cut(nodes,'GOVERNED_PRODUCT_CONVERGENCE',{'GOVERNED_PRODUCT_CONVERGENCE':MODEL})

    def test_reuse_original_owners_and_no_second_roadmap(self):
        owners=self.extension['canonical_owners']
        self.assertEqual(owners['graph_kernel'],'src/cora/reticulum.py')
        self.assertEqual(owners['git_reader'],'src/cora/git_snapshot.py')
        self.assertEqual(owners['roadmap_reconciler'],'src/cora/continuous.py')
        self.assertEqual(owners['method_prompt'],'docs/AGENT_ADOPTION.md')
        self.assertTrue(self.extension['roadmap'].startswith('NONE_NEW'))
        self.assertIn('name artifacts by stable domain meaning',str(self.extension))

    def test_invalidate_impacted_witnesses_without_self_certifying(self):
        witness=[{'id':'git','dependencies':['src/cora/git_snapshot.py'],'revision':'b'*40,'scope':'SOURCE'},
                 {'id':'docs','dependencies':['docs/AGENT_ADOPTION.md'],'revision':'b'*40,'scope':'SOURCE'},
                 {'id':'human','dependencies':['src/cora/git_snapshot.py'],'revision':'b'*40,'scope':'EXTERNAL'}]
        got=invalidated_witnesses(witness,['src/cora/git_snapshot.py'],source_revision='a'*40)
        states={x['id']:x['state'] for x in got['witnesses']}
        self.assertEqual(states,{'git':'INVALIDATED_BY_CHANGED_SOURCE',
                                 'docs':'NOT_INVALIDATED_REQUIRES_REVALIDATION',
                                 'human':'BLOCKED_EXTERNAL'})



class GovernedHardeningDoDTests(unittest.TestCase):
    """H1-H8: finite source contract, never independent target acceptance."""

    @classmethod
    def setUpClass(cls):
        cls.contract=json.loads(OWNER.read_text())['main_hardening_extension']

    def validate(self, contract):
        if contract['schema']!='cora-main-hardened-reticulum/1' or contract['authority']!='NONE':
            raise ValueError('source-only contract authority')
        nodes=contract['nodes']
        order=ordered_cut(nodes,'G_GOVERNED_PRODUCT',require_all_nodes=True)
        by={n['id']:n for n in nodes}
        if len(order)!=28 or len([n for n in nodes if not n['depends_on']])!=19:
            raise ValueError('DoD cardinality incomplete')
        if by['G_GOVERNED_PRODUCT']['depends_on']!=[
            'G_SOURCE_ASSURANCE','G_TARGET_BEHAVIOR','G_HOST_AUTHORITY']:
            raise ValueError('noncompensatory global AND altered')
        if any(by[n]['scope']!='EXTERNAL' for n in contract['external_leaves']):
            raise ValueError('external oracle relabeled')
        if set(by[n]['scope'] for n in ordered_cut(nodes,'G_SOURCE_ASSURANCE')) & {'EXTERNAL'}:
            raise ValueError('source proof erroneously depends on human approval')
        if any(by[n]['scope']!='TARGET_RUNTIME' for n in contract['unknown_runtime_leaves']):
            raise ValueError('target-owned oracle promotion')
        if set(contract['traced_findings'])!={f'F{i:02d}' for i in range(1,35)}:
            raise ValueError('finding absorption incomplete')
        if set(contract['traced_golds'])!={f'GOLD{i:02d}' for i in range(1,13)}:
            raise ValueError('gold reticular mapping incomplete')
        actions=contract['actions']
        if set(a['id'] for a in actions)!={f'H{i}' for i in range(1,9)} or len(actions)!=8:
            raise ValueError('original owner actions not covered')
        if sorted(f for a in actions for f in a['findings'])!=sorted(contract['traced_findings']):
            raise ValueError('finding references not bijective')
        action_index={a['id']:a for a in actions}
        if not all(n.get('owner_action') in action_index and
                   n.get('positive_metric_ref')==n['owner_action']+'.positive_metric' and
                   n.get('negative_oracle_ref')==n['owner_action']+'.falsifier' and
                   n.get('rollback_ref')==n['owner_action']+'.rollback' and
                   all(action_index[n['owner_action']].get(k) for k in
                       ('positive_metric','falsifier','rollback'))
                   for n in nodes if not n['depends_on']):
            raise ValueError('local metric, oracle or rollback missing')
        if len(contract['checklists'])!=4 or len(contract['metrics'])<8:
            raise ValueError('DoD checklist and measurable contract missing')
        if 'NO_NEW_ROADMAP' not in contract['roadmap'] or 'src/cora/reticulum.py'!=contract['source_owners']['reticular_validation']:
            raise ValueError('second kernel/roadmap introduced')
        if 'SOURCE_CONTRACT' not in contract['installation_claim']:
            raise ValueError('self-approved product claim')
        return order

    def test_machine_derivation_complete_and_reusable(self):
        contract=self.contract
        self.assertEqual(len(self.validate(contract)),28)
        source=ordered_cut(contract['nodes'],'G_SOURCE_ASSURANCE')
        self.assertEqual(set(contract['external_leaves']) & set(source),set())
        self.assertEqual(len(contract['intermediate_dod']),8)
        all_leaves={n['id'] for n in contract['nodes'] if not n['depends_on']}
        hypothetical={n:MODEL for n in all_leaves if n not in contract['external_leaves']}
        model=assess_cut(contract['nodes'],'G_GOVERNED_PRODUCT',hypothetical,
                         require_all_nodes=True)
        self.assertIn(model['status'],(EXTERNAL,'BLOCKED_UNOBSERVED'))
        self.assertIn('L_INDEPENDENT_REVIEW',model['blocked_leaves'])
        self.assertEqual(model['authorization'],'NONE')
        self.assertEqual(model['states']['L_INDEPENDENT_REVIEW'],EXTERNAL)
        self.assertEqual(assess_cut(contract['nodes'],'G_SOURCE_ASSURANCE',
                                    {k:MODEL for k in all_leaves if k in source})['status'],MODEL)
        hypothetical['L_TYPED_SCOPE']=REFUTED
        self.assertEqual(assess_cut(contract['nodes'],'G_GOVERNED_PRODUCT',hypothetical,
                                    require_all_nodes=True)['status'],REFUTED)

    def test_physical_contract_mutations_cannot_self_certify(self):
        cases=(
            ('remove-source-dependency',lambda x:x['nodes'][0]['depends_on'].remove('G_SOURCE_ASSURANCE')),
            ('orphan-human-acceptance',lambda x: next(n for n in x['nodes'] if n['id']=='G_HOST_AUTHORITY')['depends_on'].remove('L_BEGINNER_ACCEPTANCE')),
            ('scope-typo',lambda x:next(n for n in x['nodes'] if n['id']=='L_INDEPENDENT_REVIEW').update(scope='EXTERANL')),
            ('external-relabeled-source',lambda x:next(n for n in x['nodes'] if n['id']=='L_PROTECTED_MAIN').update(scope='SOURCE')),
            ('runtime-relabeled',lambda x:next(n for n in x['nodes'] if n['id']=='L_GOLD_TARGET_TESTS').update(scope='SOURCE')),
            ('false-authority',lambda x:x.update(authority='SELF_APPROVED')),
            ('missing-finding',lambda x:x['traced_findings'].pop()),
            ('missing-gold',lambda x:x['traced_golds'].pop()),
            ('duplicate-ownership',lambda x:x['actions'][0]['findings'].append(x['actions'][1]['findings'][0])),
            ('missing-negative-oracle',lambda x:next(n for n in x['nodes'] if n['id']=='L_AGGREGATE_SNAPSHOT_MEMORY').pop('negative_oracle_ref')),
            ('missing-rollback',lambda x:next(n for n in x['nodes'] if n['id']=='L_TYPED_SCOPE').pop('rollback_ref')),
            ('new-parallel-roadmap',lambda x:x.update(roadmap='NEW_PARALLEL_ROADMAP')),
            ('self-accepted',lambda x:x.update(installation_claim='PRODUCT_ACCEPTED')),
        )
        for title,change in cases:
            with self.subTest(title=title):
                mutated=copy.deepcopy(self.contract)
                change(mutated)
                with self.assertRaises((ValueError,KeyError)):
                    self.validate(mutated)
        self.assertEqual(len(cases),13)



class EnforcedMethodDoDTests(unittest.TestCase):
    """Mechanical source cut does not impersonate target runtime or human authority."""
    @classmethod
    def setUpClass(cls):
        cls.extension=json.loads(OWNER.read_text())['enforced_method_extension']

    def validate(self, contract):
        if (contract.get('schema')!='cora-enforced-host-gate-extension/1' or
            contract.get('status')!='SOURCE_GATE_CANDIDATE_NOT_HOST_ENFORCEMENT' or
            contract.get('authority')!='NONE' or
            'UNVERIFIED_SOURCE_CLAIM' not in contract.get('nonpromotion','') or
            'NO_NEW_ROADMAP' not in contract.get('roadmap','')):
            raise ValueError('untrusted contract promoted')
        nodes=contract['nodes']
        ordered=ordered_cut(nodes,'G_CORA_ENFORCED',require_all_nodes=True)
        by={n['id']:n for n in nodes}
        if len(ordered)!=21 or len(by)!=21:
            raise ValueError('missing AND-DoD nodes')
        if (by['G_CORA_ENFORCED']['depends_on']!=[
            'G_SOURCE_ENFORCEMENT','I_RUNTIME_INTEGRATION','I_EXTERNAL_AUTHORITY'] or
            by['G_SOURCE_ENFORCEMENT']['depends_on']!=['I_INTENT_CONTRACT','I_SOURCE_ENFORCEMENT']):
            raise ValueError('broken global AND')
        if not (len(contract['source_leaf_ids'])==9 and len(contract['runtime_leaf_ids'])==2
                and len(contract['external_leaf_ids'])==4 and len(contract['intermediate_dod'])==6):
            raise ValueError('missing local obligation')
        leaves={n['id'] for n in nodes if not n['depends_on']}
        if leaves!=set(contract['source_leaf_ids']+contract['runtime_leaf_ids']+contract['external_leaf_ids']):
            raise ValueError('untraced DoD leaf')
        if any(by[i]['scope']!='SOURCE' for i in contract['source_leaf_ids']):
            raise ValueError('wrong source scope')
        if any(by[i]['scope']!='EXTERNAL' for i in contract['external_leaf_ids']+['L_HOST_PREWRITE_DISPATCH']):
            raise ValueError('host authority promoted')
        if by['L_ACTUAL_TARGET_TESTS']['scope']!='TARGET_RUNTIME':
            raise ValueError('native target proof promoted')
        if any(not all(n.get(k) for k in ('owner','success_metric','negative_oracle','rollback'))
               for n in nodes if not n['depends_on']):
            raise ValueError('unfalsifiable local leaf')
        owners=contract['existing_owners']
        if (owners['graph']!='src/cora/reticulum.py' or
            owners['guard_installer']!='src/cora/guard.py' or
            owners['gate']!='src/cora/guard_runtime.py' or
            owners['roadmap']!='src/cora/continuous.py' or len(contract['checklists'])!=4):
            raise ValueError('competing kernel or incomplete checklist')
        return ordered

    def test_source_cut_does_not_authorize_external_integration(self):
        x=self.extension
        self.assertEqual(len(self.validate(x)),21)
        source=set(ordered_cut(x['nodes'],'G_SOURCE_ENFORCEMENT'))
        self.assertFalse(source & set(x['external_leaf_ids']+x['runtime_leaf_ids']))
        model={i:MODEL for i in x['source_leaf_ids']+x['runtime_leaf_ids']}
        result=assess_cut(x['nodes'],'G_CORA_ENFORCED',model,require_all_nodes=True)
        self.assertEqual(result['status'],EXTERNAL)
        self.assertEqual(result['authorization'],'NONE')
        self.assertIn('L_REQUIRED_CI_STATUS',result['blocked_leaves'])
        self.assertIn('L_HOST_PREWRITE_DISPATCH',result['blocked_leaves'])
        model['L_DIFF_BINDING']=REFUTED
        self.assertEqual(assess_cut(x['nodes'],'G_CORA_ENFORCED',model,
                                    require_all_nodes=True)['status'],REFUTED)

    def test_finite_contract_mutations_are_detected(self):
        lesions=(
          lambda x:x['nodes'][-1]['depends_on'].remove('I_EXTERNAL_AUTHORITY'),
          lambda x:x['nodes'][-1]['depends_on'].remove('I_RUNTIME_INTEGRATION'),
          lambda x:x.update(authority='SELF_APPROVED'),
          lambda x:next(n for n in x['nodes'] if n['id']=='L_REQUIRED_CI_STATUS').update(scope='EXTERANL'),
          lambda x:next(n for n in x['nodes'] if n['id']=='L_HOST_PREWRITE_DISPATCH').update(scope='SOURCE'),
          lambda x:x['source_leaf_ids'].remove('L_DIFF_BINDING'),
          lambda x:next(n for n in x['nodes'] if n['id']=='L_NEGATIVE_ORACLE').pop('negative_oracle'),
          lambda x:next(n for n in x['nodes'] if n['id']=='L_METHOD_OPT_IN').pop('rollback'),
          lambda x:x['existing_owners'].update(graph='src/cora/another_graph.py'),
          lambda x:x.update(status='PRODUCT_ACCEPTED'),
          lambda x:x.update(nonpromotion='PASS'),
          lambda x:x['nodes'][-2]['depends_on'].remove('L_INDEPENDENT_REVIEW'),
        )
        self.validate(self.extension)
        for i,lesion in enumerate(lesions):
            with self.subTest(mutation=i):
                changed=copy.deepcopy(self.extension)
                lesion(changed)
                with self.assertRaises((ValueError,KeyError)):
                    self.validate(changed)
        self.assertEqual(len(lesions),12)


class EngineeringTomographyContractTests(unittest.TestCase):
    def test_root_template_reuses_reticulum_and_preserves_external_boundary(self):
        from cora.chat_bundle import TOMOGRAPHY_LENSES, TOMOGRAPHY_SCHEMA, TOMOGRAPHY_SCOPE_AXES
        from cora.reticulum import value_cut
        import subprocess
        extension = json.loads(OWNER.read_text())['continuous_convergence_extension']['engineering_tomography']
        self.assertEqual(extension['authority'], 'NONE')
        self.assertEqual(extension['default'], 'ADOPTED_HOST_METHOD_ONLY')
        self.assertEqual(extension['step_schema'], TOMOGRAPHY_SCHEMA)
        self.assertEqual(set(extension['lenses']), TOMOGRAPHY_LENSES)
        self.assertEqual(set(extension['scope_review']['axes']), TOMOGRAPHY_SCOPE_AXES)
        self.assertTrue(extension['scope_review']['default_for_new_host_work'])
        self.assertIn('scope_review', (ROOT / 'docs/AGENT_ADOPTION.md').read_text())
        self.assertEqual(extension['relay'], 'EXPLICIT_OPT_IN_ONLY')
        self.assertEqual(extension['root_owner'], 'src/cora/reticulum.py')
        self.assertEqual(extension['runtime_owner'], 'src/cora/chat_bundle.py')
        template = extension['qualification_template']
        self.assertNotIn('revision', template)
        sha = subprocess.check_output(['git', '-C', str(ROOT), 'rev-parse', 'HEAD'], text=True).strip()
        plan = value_cut(ROOT, {**template, 'revision': sha})
        self.assertEqual(len(plan['obligations']), 15)
        self.assertEqual(plan['authorization'], 'NONE')
        self.assertEqual(plan['goal_status'], EXTERNAL)
        leaves = [n for n in template['nodes'] if not n['depends_on']]
        self.assertEqual(len(leaves), 10)
        model = {n['id']: MODEL for n in leaves if n['scope'] != 'EXTERNAL'}
        self.assertEqual(assess_cut(template['nodes'], template['goal'], model)['status'], EXTERNAL)
        model['S_INTENT'] = REFUTED
        self.assertEqual(assess_cut(template['nodes'], template['goal'], model)['status'], REFUTED)

if __name__=='__main__':unittest.main()
