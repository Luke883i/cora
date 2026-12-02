"""Regression and hostile-archive checks for the portable chat session ledger."""
from __future__ import annotations
import copy
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from cora.chat_bundle import (append_chat_iteration, verify_chat_bundle,
                              validate_step, _json, load_chat_step)


class ChatBundleTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.repo = self.root / 'repo'
        self.repo.mkdir()
        self.bundle = self.root / 'chat-session.zip'
        self.sha = 'a' * 40

    def receipt(self, commit=None):
        return {'schema': 'cora-integrated-one-run/2', 'commit': commit or self.sha,
                'product_status': 'BLOCKED_EXTERNAL', 'authorization': 'NONE',
                'authority': 'NONE', 'release_authorized': False}

    def step(self, n=1):
        return {
            'schema':'cora-chat-iteration/1', 'session_id':'test-run-01',
            'iteration':n, 'intent':'Test chat continuity without promotion',
            'actions':[{'id':'A1','action':'Capture exact source and inspect DoD',
                        'status':'DONE_REPORTED'}],
            'roadmap':[{'id':'R1','action':'Seek a real reviewer before closing',
                        'depends_on':[], 'dod_refs':['D2'],
                        'falsifier_refs':['F1'], 'status':'BLOCKED'}],
            'falsifiers':[{'id':'F1','claim':'Reviewer independence is established',
                           'method':'Demand host readback and independent signature',
                           'oracle':'A separate trusted operator verifies approval',
                           'status':'NOT_RUN'}],
            'dod':{'goal':'G', 'nodes':[
                {'id':'D1','depends_on':[],'scope':'SOURCE','acceptance':'Git source identified',
                 'observation':'REPORTED_OBSERVED','evidence_refs':['original-git:HEAD']},
                {'id':'D2','depends_on':[],'scope':'EXTERNAL','acceptance':'Independent review',
                 'observation':'UNOBSERVED','evidence_refs':[]},
                {'id':'G','depends_on':['D1','D2'],'scope':'SOURCE',
                 'acceptance':'Source and independent review',
                 'observation':'UNOBSERVED','evidence_refs':[]}]},
            'gaps':[{'id':'X1','description':'Separate qualified reviewer absent',
                     'blocks':['D2'], 'next_action':'Obtain qualified reviewer readback'}],
            'next_step':'Keep proof claims BLOCKED_EXTERNAL until independently observed'}

    def test_strict_portable_json_rejects_nonfinite_and_duplicate_values(self):
        """Hostile JSON must not vary across Python and RFC-compliant parsers."""
        from cora.chat_bundle import _strict_json
        self.assertEqual(_strict_json(b'{"state":"BLOCKED_EXTERNAL"}'),
                         {"state": "BLOCKED_EXTERNAL"})
        for raw in (b'{"iteration":NaN}', b'{"iteration":Infinity}',
                    b'{"iteration":-Infinity}', b'{"a":{"x":NaN}}'):
            with self.subTest(raw=raw), self.assertRaisesRegex(
                    ValueError, "nonfinite JSON number"):
                _strict_json(raw)
        with self.assertRaisesRegex(ValueError, "duplicate JSON field"):
            _strict_json(b'{"a":1,"a":2}')
        with self.assertRaises(ValueError):
            _json({"unsafe": float("nan")})
        with self.assertRaises(ValueError):
            _json({"unsafe": float("inf")})

    def test_append_roundtrip_two_rounds_and_exact_handoff(self):
        r1 = append_chat_iteration(self.bundle,repo=self.repo,step=self.step(),receipt=self.receipt())
        self.assertEqual(r1['iterations'],1)
        with zipfile.ZipFile(self.bundle) as z:
            old = {i.filename:z.read(i.filename) for i in z.infolist()}
        r2 = append_chat_iteration(self.bundle,repo=self.repo,step=self.step(2),receipt=self.receipt('b'*40))
        self.assertEqual(r2['iterations'],2)
        self.assertEqual(r2['last_commit'],'b'*40)
        self.assertEqual(verify_chat_bundle(self.bundle,expected_receipt=self.receipt('b'*40)),r2)
        with zipfile.ZipFile(self.bundle) as z:
            for path,data in old.items(): self.assertEqual(z.read(path),data)
            handoff=z.read('iterations/000002/handoff.md').decode()
            self.assertIn('## Explicit unresolved gaps',handoff)
            self.assertIn('BLOCKED_EXTERNAL',handoff)
            self.assertIn('Git source: '+'b'*40,handoff)

    def test_nonsequential_and_identity_change_fail_without_modification(self):
        append_chat_iteration(self.bundle,repo=self.repo,step=self.step(),receipt=self.receipt())
        old=self.bundle.read_bytes()
        for bad in [self.step(1),self.step(3)]:
            with self.assertRaises(ValueError):
                append_chat_iteration(self.bundle,repo=self.repo,step=bad,receipt=self.receipt())
        other=self.step(2);other['session_id']='foreign-session'
        with self.assertRaises(ValueError):
            append_chat_iteration(self.bundle,repo=self.repo,step=other,receipt=self.receipt())
        self.assertEqual(old,self.bundle.read_bytes())

    def test_forged_receipt_and_source_promotion_refused(self):
        for key,value in [('product_status','PASS'),('authorization','MERGE'),
                          ('authority','ADMIN'),('release_authorized',True)]:
            bad=self.receipt();bad[key]=value
            with self.assertRaises(ValueError):
                append_chat_iteration(self.bundle,repo=self.repo,step=self.step(),receipt=bad)
        self.assertFalse(self.bundle.exists())

    def test_dod_unknowns_orphan_cycles_and_unlinked_gaps_fail(self):
        for transform in [
            lambda a: a['gaps'].clear(),
            lambda a: a['dod']['nodes'][2].update(depends_on=['G']),
            lambda a: a['dod']['nodes'][0].update(observation='PASS'),
            lambda a: a['dod']['nodes'][1].update(observation='REPORTED_OBSERVED'),
            lambda a: a['dod']['nodes'][0].update(evidence_refs=[]),
            lambda a: a['roadmap'][0].update(falsifier_refs=[]),
            lambda a: a['roadmap'][0].update(dod_refs=['D1']),
            lambda a: a['roadmap'][0].update(status='DONE_REPORTED'),
            lambda a: a['falsifiers'][0].update(status='PASSED'),
            lambda a: a['dod']['nodes'].append({'id':'ORPHAN','depends_on':[],
                           'scope':'SOURCE','acceptance':'orphan','observation':'UNOBSERVED',
                           'evidence_refs':[]}),
        ]:
            step=self.step();transform(step)
            with self.subTest(step=step),self.assertRaises(ValueError): validate_step(step)

    def test_writer_lock_cleanup_preserves_recovery(self):
        lock = self.bundle.with_name(self.bundle.name + '.lock')
        append_chat_iteration(self.bundle, repo=self.repo,
                              step=self.step(), receipt=self.receipt())
        self.assertFalse(lock.exists(), 'writer lock leaked after successful append')
        original = self.bundle.read_bytes()
        with self.assertRaisesRegex(ValueError, 'sequence violation'):
            append_chat_iteration(self.bundle, repo=self.repo,
                                  step=self.step(3), receipt=self.receipt())
        self.assertFalse(lock.exists(), 'writer lock leaked after rejected append')
        self.assertEqual(self.bundle.read_bytes(), original)
        append_chat_iteration(self.bundle, repo=self.repo,
                              step=self.step(2), receipt=self.receipt())
        self.assertFalse(lock.exists(), 'writer lock leaked after recovery')

    def test_session_id_input_constraints_and_atomic_append(self):
        # The previously surviving physical mutant removed this exact source guard.
        valid_ids = ('abc', 'a_3', 'a' + 'z' * 39)
        for sid in valid_ids:
            with self.subTest(valid=sid):
                candidate = self.step()
                candidate['session_id'] = sid
                self.assertIs(validate_step(candidate), candidate)
        bad_ids = (None, 8, False, '', 'a', 'ab', 'ABC', 'Abc',
                   'abc/def', '../escape', 'a space', 'a\nline',
                   'a' * 41, 'a\x00b', 'ébc')
        for sid in bad_ids:
            with self.subTest(invalid=sid):
                candidate = self.step()
                candidate['session_id'] = sid
                with self.assertRaisesRegex(ValueError, 'invalid chat session id'):
                    validate_step(candidate)
                with self.assertRaises(ValueError):
                    append_chat_iteration(self.bundle, repo=self.repo,
                                          step=candidate, receipt=self.receipt())
                self.assertFalse(self.bundle.exists())
        append_chat_iteration(self.bundle, repo=self.repo,
                              step=self.step(), receipt=self.receipt())
        original = self.bundle.read_bytes()
        for sid in bad_ids:
            with self.subTest(continuation=sid):
                candidate = self.step(2)
                candidate['session_id'] = sid
                with self.assertRaises(ValueError):
                    append_chat_iteration(self.bundle, repo=self.repo,
                                          step=candidate, receipt=self.receipt())
                self.assertEqual(self.bundle.read_bytes(), original)

    def test_aggregate_dod_claim_cannot_self_approve(self):
        candidate = self.step()
        candidate['dod']['nodes'][-1]['observation'] = 'REPORTED_OBSERVED'
        with self.assertRaisesRegex(ValueError, 'aggregate DoD nodes'):
            validate_step(candidate)
        with self.assertRaises(ValueError):
            append_chat_iteration(self.bundle, repo=self.repo,
                                  step=candidate, receipt=self.receipt())
        self.assertFalse(self.bundle.exists())

    def test_derived_dod_requires_external_witness(self):
        # No reported source evidence promotes an EXTERNAL AND leaf to accepted.
        from cora.chat_bundle import _derived
        trace = _derived(validate_step(self.step()))
        self.assertEqual(trace['states']['D1'], 'MODEL_ELIGIBLE_UNATTESTED')
        self.assertEqual(trace['states']['D2'], 'BLOCKED_EXTERNAL')
        self.assertEqual(trace['states']['G'], 'BLOCKED_UNOBSERVED')
        self.assertEqual(trace['next_unresolved'], 'D2')
        self.assertEqual(trace['authorization'], 'NONE')
        self.assertEqual(trace['product_status'], 'BLOCKED_EXTERNAL')

    def test_path_traversal_duplicate_and_modified_receipt_rejected(self):
        append_chat_iteration(self.bundle,repo=self.repo,step=self.step(),receipt=self.receipt())
        with zipfile.ZipFile(self.bundle,'a') as z:
            z.writestr('../evil','x')
        with self.assertRaises(ValueError): verify_chat_bundle(self.bundle)
        self.bundle.unlink()
        append_chat_iteration(self.bundle,repo=self.repo,step=self.step(),receipt=self.receipt())
        with zipfile.ZipFile(self.bundle,'a') as z:
            z.writestr('iterations/000001/source-receipt.json',_json(self.receipt('c'*40)))
        with self.assertRaises(ValueError): verify_chat_bundle(self.bundle)

    def test_archive_tampering_cannot_be_appended(self):
        append_chat_iteration(self.bundle,repo=self.repo,step=self.step(),receipt=self.receipt())
        original=self.bundle.read_bytes()
        with zipfile.ZipFile(self.bundle,'a') as z:
            z.writestr('unmanifested.txt','evil')
        with self.assertRaises(ValueError):
            append_chat_iteration(self.bundle,repo=self.repo,step=self.step(2),receipt=self.receipt())
        self.assertNotEqual(original,self.bundle.read_bytes())

    def test_escape_repo_and_lock_rejected(self):
        with self.assertRaises(ValueError):
            append_chat_iteration(self.repo/'out.zip',repo=self.repo,step=self.step(),receipt=self.receipt())
        lock=self.bundle.with_name(self.bundle.name+'.lock');lock.write_text('busy')
        with self.assertRaises(ValueError):
            append_chat_iteration(self.bundle,repo=self.repo,step=self.step(),receipt=self.receipt())
        self.assertEqual(lock.read_text(),'busy')

    def test_input_json_duplicate_key_and_size_rejected(self):
        p = self.root/'step.json'
        p.write_text(_json(self.step()).decode('utf-8'),encoding='utf-8')
        self.assertEqual(load_chat_step(p)['iteration'],1)
        p.write_text('{"schema":"x","schema":"y"}',encoding='utf-8')
        with self.assertRaisesRegex(ValueError,"duplicate JSON"):
            load_chat_step(p)
        p.write_bytes(b'x' * (8 * 1024 * 1024 + 1))
        with self.assertRaisesRegex(ValueError,"oversized"):
            load_chat_step(p)


    def test_continuation_proposes_external_witness_without_predeciding_n(self):
        report = append_chat_iteration(self.bundle, repo=self.repo,
                                       step=self.step(), receipt=self.receipt())
        advice = report['continuation']
        self.assertEqual(advice['iterations_observed'], 1)
        self.assertEqual(advice['next_iteration_if_authorized'], 2)
        self.assertIsNone(advice['predetermined_total_N'])
        self.assertEqual(advice['decision'], 'REQUEST_EXTERNAL_WITNESS')
        self.assertEqual(advice['next_falsification_actions'][0]['action_id'], 'R1')
        self.assertFalse(advice['automatic_execution'])
        self.assertFalse(advice['product_accepted'])
        self.assertEqual(advice['authorization'], 'NONE')

    def test_continuation_rewording_and_done_report_cannot_mask_stall(self):
        for i in range(1, 4):
            step = self.step(i)
            step['next_step'] = 'rephrased plan round ' + str(i)
            step['roadmap'][0]['status'] = 'BLOCKED' if i == 1 else 'IN_PROGRESS'
            report = append_chat_iteration(self.bundle, repo=self.repo,
                                           step=step, receipt=self.receipt())
        self.assertTrue(report['continuation']['repeated_no_progress_tail'])
        self.assertEqual(report['continuation']['decision'], 'REPLAN_STALLED_REPORTS')
        self.assertFalse(report['continuation']['product_accepted'])

    def test_continuation_changed_source_or_contract_is_not_product_pass(self):
        append_chat_iteration(self.bundle, repo=self.repo,
                              step=self.step(), receipt=self.receipt())
        next_round = append_chat_iteration(self.bundle, repo=self.repo,
                                           step=self.step(2), receipt=self.receipt('b'*40))
        self.assertEqual(next_round['continuation']['decision'], 'REVALIDATE_CHANGED_SOURCE')
        self.assertTrue(next_round['continuation']['source_revision_changed'])
        new_step = self.step(3)
        new_step['dod']['nodes'][1]['acceptance'] = 'Independent test AND human review'
        third = append_chat_iteration(self.bundle, repo=self.repo,
                                      step=new_step, receipt=self.receipt('b'*40))
        self.assertEqual(third['continuation']['decision'], 'REVIEW_CHANGED_CONTRACT')
        self.assertTrue(third['continuation']['contract_drift'])
        self.assertFalse(third['continuation']['product_accepted'])

    def test_continuation_caller_only_evidence_is_never_certification(self):
        append_chat_iteration(self.bundle, repo=self.repo,
                              step=self.step(), receipt=self.receipt())
        second = self.step(2)
        second['dod']['nodes'][0]['evidence_refs'] = ['arbitrary:claimed-proof']
        report = append_chat_iteration(self.bundle, repo=self.repo,
                                       step=second, receipt=self.receipt())
        self.assertTrue(report['continuation']['caller_only_evidence_delta'])
        self.assertEqual(report['continuation']['decision'], 'REQUEST_EXTERNAL_WITNESS')
        self.assertEqual(report['continuation']['proof_boundary'],
                         'SOURCE_REPLAY_AND_CALLER_REPORTS_NOT_TARGET_ATTESTATION')

    def test_continuation_all_self_reported_source_leaves_never_release(self):
        step = self.step()
        step['dod']['nodes'][1].update(scope='SOURCE',
                                      observation='REPORTED_OBSERVED',
                                      evidence_refs=['self-report:reviewer'])
        report = append_chat_iteration(self.bundle, repo=self.repo,
                                       step=step, receipt=self.receipt())
        self.assertIsNone(report['continuation']['next_unresolved'])
        self.assertEqual(report['continuation']['decision'], 'REQUEST_INDEPENDENT_ACCEPTANCE')
        self.assertFalse(report['continuation']['product_accepted'])

    def test_replay_latest_receipt_must_match(self):
        append_chat_iteration(self.bundle,repo=self.repo,step=self.step(),receipt=self.receipt())
        with self.assertRaises(ValueError):
            verify_chat_bundle(self.bundle,expected_receipt=self.receipt('f'*40))


class EngineeringTransitionTests(unittest.TestCase):
    """Prospective AND oracles: governance, evidence, regulation, economy."""
    setUp = ChatBundleTests.setUp
    step = ChatBundleTests.step
    receipt = ChatBundleTests.receipt

    def test_transition_three_way_and_unknown(self):
        from cora.chat_bundle import reconcile_contracts
        base = self.step()
        base['dod']['nodes'][0]['acceptance'] = 'preserve behavior of payment'
        repo, session = copy.deepcopy(base), copy.deepcopy(base)
        repo['dod']['nodes'][0]['acceptance'] = 'preservare il comportamento di payment'
        self.assertEqual(reconcile_contracts(base, repo, session)['changes'][0]['kind'], 'EQUIVALENT')
        session['dod']['nodes'][0]['acceptance'] = 'may change behavior of payment'
        self.assertEqual(reconcile_contracts(base, repo, session)['changes'][0]['kind'], 'SESSION_CHANGE')
        repo['dod']['nodes'][0]['acceptance'] = 'preserve behavior of reporting'
        self.assertEqual(reconcile_contracts(base, repo, session)['changes'][0]['kind'], 'CONFLICT')
        repo['dod']['nodes'][0]['acceptance'] = 'do not preserve behavior of payment'
        self.assertEqual(reconcile_contracts(base, repo, session)['changes'][0]['kind'], 'REVIEW_UNKNOWN')
        self.assertEqual(reconcile_contracts(base, repo, session)['authorization'], 'NONE')
        session['session_id'] = 'other-session'
        with self.assertRaises(ValueError):
            reconcile_contracts(base, repo, session)

    def test_transition_strategy_is_not_execution_or_progress(self):
        original = self.step()
        append_chat_iteration(self.bundle, repo=self.repo, step=original, receipt=self.receipt())
        for n in (2, 3):
            changed = self.step(n)
            changed['falsifiers'][0]['oracle'] = 'Different oracle ' + str(n)
            result = append_chat_iteration(self.bundle, repo=self.repo, step=changed, receipt=self.receipt())
        advice = result['continuation']
        self.assertTrue(advice['contract_drift'])
        self.assertTrue(advice['repeated_no_progress_tail'])
        self.assertEqual(advice['decision'], 'REVIEW_CHANGED_CONTRACT')
        self.assertEqual(advice['contract_review']['review_leaves'], ['D2'])
        self.assertEqual(advice['contract_review']['changes'][0]['path'], ['falsifiers', 'F1', 'oracle'])
        self.assertEqual(advice['next_falsification_actions'], [])
        self.assertFalse(advice['automatic_execution'])
        self.assertFalse(advice['product_accepted'])
        self.assertEqual(advice['authorization'], 'NONE')
        self.assertEqual(verify_chat_bundle(self.bundle), result)
        from cora.chat_bundle import render_verified_cockpit
        self.assertIn('F1', render_verified_cockpit(self.bundle))

    def test_transition_selective_revision_and_historical_anchor(self):
        append_chat_iteration(self.bundle, repo=self.repo, step=self.step(), receipt=self.receipt())
        changed = self.step(2)
        changed['dod']['nodes'][0]['acceptance'] = 'Other source oracle'
        a = append_chat_iteration(self.bundle, repo=self.repo, step=changed, receipt=self.receipt())['continuation']
        self.assertEqual(a['contract_review']['review_nodes'], ['D1', 'G'])
        self.assertEqual(a['contract_review']['review_leaves'], ['D1'])
        self.assertEqual(a['contract_review']['review_evidence_refs'], ['original-git:HEAD'])
        self.assertNotIn('D2', a['contract_review']['review_nodes'])
        changed['iteration'] = 3
        b = append_chat_iteration(self.bundle, repo=self.repo, step=changed, receipt=self.receipt())['continuation']
        self.assertFalse(b['contract_drift'])
        self.assertTrue(b['historical_contract_review']['changes'])
        self.assertEqual(b['historical_contract_review']['review_leaves'], ['D1'])
        self.assertFalse(b['product_accepted'])

    def test_transition_removed_leaf_and_global_intent(self):
        from cora.chat_bundle import reconcile_contracts
        base = self.step()
        session = copy.deepcopy(base)
        session['dod']['nodes'].pop(0)
        session['dod']['nodes'][-1]['depends_on'] = ['D2']
        out = reconcile_contracts(base, base, session)
        self.assertIn('D1', out['review_leaves'])
        self.assertIn('original-git:HEAD', out['review_evidence_refs'])
        session = copy.deepcopy(base)
        session['intent'] = 'Different product goal'
        self.assertEqual(reconcile_contracts(base, base, session)['review_leaves'], ['D1', 'D2'])

    def test_transition_runtime_witness_is_not_source_proof(self):
        from cora.reticulum import invalidated_witnesses
        witnesses = [{'id': 'w', 'dependencies': ['src/a.py'], 'revision': 'a'*40, 'scope': 'TARGET_RUNTIME'},
                     {'id': 'x', 'dependencies': ['src/a.py'], 'revision': 'a'*40, 'scope': 'EXTERNAL'}]
        result = invalidated_witnesses(witnesses, ['src/a.py'], source_revision='b'*40)
        self.assertEqual([x['state'] for x in result['witnesses']],
                         ['INVALIDATED_BY_CHANGED_SOURCE', 'BLOCKED_EXTERNAL'])
        self.assertTrue(all(not w['authenticated'] for w in result['witnesses']))
        self.assertEqual(result['authorization'], 'NONE')

    def test_transition_dependency_cut_and_sibling(self):
        from cora.reticulum import affected_cut
        nodes = [{'id': 'G', 'depends_on': ['A', 'B']}, {'id': 'A', 'depends_on': ['C']},
                 {'id': 'B', 'depends_on': ['D']}, {'id': 'C', 'depends_on': []}, {'id': 'D', 'depends_on': []}]
        self.assertEqual(affected_cut(nodes, 'G', ['A']), {'review_nodes': ['A', 'C', 'G'], 'review_leaves': ['C']})
        self.assertEqual(affected_cut(nodes, 'G', ['G'])['review_leaves'], ['C', 'D'])
        with self.assertRaises(ValueError):
            affected_cut(nodes, 'G', ['missing'])

    def test_transition_finite_comparison(self):
        from itertools import product
        from cora.chat_bundle import reconcile_contracts
        # Labels authored independently of the parser: eight distinct clauses.
        variants = [(None, 'ABSENT'), ('preserve behavior of payment', 'KEEP_PAYMENT'),
                    ('preservare il comportamento di payment', 'KEEP_PAYMENT'),
                    ('may change behavior of payment', 'CHANGE_PAYMENT'),
                    ('puo cambiare il comportamento di payment', 'CHANGE_PAYMENT'),
                    ('preserve behavior of reporting', 'KEEP_REPORTING'),
                    ('preserve behavior of payment unless needed', 'UNKNOWN'),
                    ('do not preserve behavior of payment', 'UNKNOWN')]
        def plan(text):
            step = self.step()
            if text is not None:
                step['falsifiers'].append(dict(step['falsifiers'][0], id='F2', oracle=text))
            return step
        literal_hits = 0
        for a, b, c in product(variants, repeat=3):
            av, al = a; bv, bl = b; cv, cl = c
            expected = ('UNCHANGED' if av == bv == cv else
                        'REVIEW_UNKNOWN' if 'UNKNOWN' in (al, bl, cl) else
                        'EQUIVALENT' if al == bl == cl else
                        'AGREED_CHANGE' if bl == cl else
                        'SESSION_CHANGE' if al == bl else
                        'REPOSITORY_CHANGE' if al == cl else 'CONFLICT')
            literal = ('UNCHANGED' if av == bv == cv else 'AGREED_CHANGE' if bv == cv else
                       'SESSION_CHANGE' if av == bv else 'REPOSITORY_CHANGE' if av == cv else 'CONFLICT')
            literal_hits += int(literal == expected)
            result = reconcile_contracts(plan(av), plan(bv), plan(cv))
            kinds = [r['kind'] for r in result['changes'] if r['path'] == ['falsifiers', 'F2', 'oracle']]
            self.assertEqual(kinds or ['UNCHANGED'], [expected], (av, bv, cv))
            self.assertEqual(result['authorization'], 'NONE')
        self.assertEqual(literal_hits, 158)

    def test_transition_git_three_way_replay_and_dirty_worktree(self):
        import subprocess
        from cora.continuous import reconcile_committed_contract, verify_committed_contract
        def git(*args):
            return subprocess.check_output(['git', '-C', str(self.repo), *args], text=True).strip()
        git('init', '-q'); git('config', 'user.name', 'Fixture'); git('config', 'user.email', 'fixture@example.invalid')
        path = self.repo / 'plan.json'
        base = self.step()
        base['dod']['nodes'][0]['acceptance'] = 'preserve behavior of payment'
        path.write_text(json.dumps(base))
        git('add', 'plan.json'); git('commit', '-qm', 'base plan'); before = git('rev-parse', 'HEAD')
        repository = copy.deepcopy(base)
        repository['dod']['nodes'][0]['acceptance'] = 'preserve behavior of reporting'
        path.write_text(json.dumps(repository))
        git('commit', '-qam', 'repository change'); head = git('rev-parse', 'HEAD')
        session = copy.deepcopy(base)
        session['dod']['nodes'][0]['acceptance'] = 'may change behavior of payment'
        report = reconcile_committed_contract(self.repo, before, head, path='plan.json', session=session)
        self.assertEqual(report['base_blob'], git('rev-parse', before + ':plan.json'))
        self.assertEqual(report['head_blob'], git('rev-parse', head + ':plan.json'))
        self.assertEqual(report['reconciliation']['changes'][0]['kind'], 'CONFLICT')
        self.assertEqual(report['authorization'], 'NONE')
        path.write_text('uncommitted and hostile')
        self.assertTrue(verify_committed_contract(self.repo, report, session=session))
        altered = copy.deepcopy(report); altered['reconciliation']['review_required'] = False
        self.assertFalse(verify_committed_contract(self.repo, altered, session=session))
        with self.assertRaises(ValueError):
            reconcile_committed_contract(self.repo, before, head, path='../plan.json', session=session)
        with self.assertRaises(ValueError):
            reconcile_committed_contract(self.repo, 'HEAD', head, path='plan.json', session=session)
        with self.assertRaises(ValueError):
            reconcile_committed_contract(self.repo, head, before, path='plan.json', session=session)

    def test_transition_revert_does_not_clear_review(self):
        append_chat_iteration(self.bundle, repo=self.repo, step=self.step(), receipt=self.receipt())
        changed = self.step(2)
        changed['falsifiers'][0]['oracle'] = 'Weakened oracle'
        append_chat_iteration(self.bundle, repo=self.repo, step=changed, receipt=self.receipt())
        for n in (3, 4):
            out = append_chat_iteration(self.bundle, repo=self.repo, step=self.step(n), receipt=self.receipt())['continuation']
        self.assertFalse(out['contract_drift'])
        self.assertFalse(out['historical_contract_review']['review_required'])
        self.assertTrue(out['unreconciled_contract_history'])
        self.assertEqual(out['decision'], 'REVIEW_CHANGED_CONTRACT')
        self.assertEqual(out['next_falsification_actions'], [])

    def test_transition_runtime_contextual_consumer(self):
        from cora.continuous import evaluate_contextual, verify_contextual_gate
        from cora.gold_assurance import load_convergence_contract
        from test_reticular_convergence import fixture
        repo, base, head = fixture(self.root / 'git-target')
        contract = load_convergence_contract(Path(__file__).resolve().parents[1] / '.cora/contracts/dod/convergence-dod.json')
        witness = {'id': 'w', 'dependencies': ['src/pkg/b.py'], 'revision': base, 'scope': 'TARGET_RUNTIME'}
        intent = 'Preserve the target consumer behavior while changing the source'
        report = evaluate_contextual(repo, base, head, contract=contract, witnesses=[witness], intent=intent)
        row = report['invalidation']['witnesses'][0]
        self.assertEqual(row['scope'], 'TARGET_RUNTIME')
        self.assertEqual(row['state'], 'INVALIDATED_BY_CHANGED_SOURCE')
        self.assertEqual(report['next_action'], 'REEXECUTE_AFFECTED_WITNESSES_WITH_INDEPENDENT_ORACLES')
        self.assertEqual(report['target_test_oracle'], 'NOT_EXECUTED')
        self.assertTrue(verify_contextual_gate(repo, report, contract=contract, witnesses=[witness], intent=intent))
        with self.assertRaises(ValueError):
            evaluate_contextual(repo, base, head, contract=contract, witnesses=[dict(witness, revision=head)], intent=intent)

    def test_transition_caller_reports_cannot_hide_source_stall(self):
        for n in (1, 2, 3):
            step = self.step(n)
            step['dod']['nodes'][0]['evidence_refs'] = ['caller-report-' + str(n)]
            advice = append_chat_iteration(self.bundle, repo=self.repo, step=step, receipt=self.receipt())['continuation']
        self.assertTrue(advice['caller_only_evidence_delta'])
        self.assertTrue(advice['repeated_no_progress_tail'])
        self.assertEqual(advice['decision'], 'REPLAN_STALLED_REPORTS')
        self.assertEqual(advice['next_falsification_actions'], [])

    def test_transition_source_change_withholds_old_actions(self):
        append_chat_iteration(self.bundle, repo=self.repo, step=self.step(), receipt=self.receipt())
        report = append_chat_iteration(self.bundle, repo=self.repo, step=self.step(2), receipt=self.receipt('b'*40))
        self.assertEqual(report['continuation']['decision'], 'REVALIDATE_CHANGED_SOURCE')
        self.assertEqual(report['continuation']['next_falsification_actions'], [])
        self.assertEqual(report['cockpit']['recommended'], 'REPLAN')

    def test_transition_physical_source_mutations(self):
        from cora_self_mutations import run_mutations, TRANSITION_MUTANTS
        root = Path(__file__).resolve().parents[1]
        result = run_mutations(root, TRANSITION_MUTANTS)
        self.assertEqual(result['total'], 12)
        self.assertEqual(result['result'], 'PASS_SCOPED', result)
        self.assertEqual(result['killed'], result['total'])

if __name__=='__main__': unittest.main()
