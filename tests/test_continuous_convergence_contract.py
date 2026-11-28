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

if __name__=='__main__':unittest.main()
