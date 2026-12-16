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

    def tomography_step(self, n=1, commit=None):
        from cora.chat_bundle import TOMOGRAPHY_LENSES
        step = self.step(n)
        step['schema'] = 'cora-chat-iteration/2'
        step['roadmap'][0]['dod_refs'].append('D1')
        step['tomography'] = {
            'context': {'revision': commit or self.sha, 'tree': 'c'*40,
                        'base': 'd'*40, 'focus': None},
            'domains': [
                {'id': 'source', 'disposition': 'REQUIRED', 'reason': '<source> identity',
                 'owner': 'maintainer', 'rollback': 'retain original commit',
                 'lenses': sorted(TOMOGRAPHY_LENSES - {'governance', 'dynamic'}), 'dod_refs': ['D1'], 'falsifier_refs': ['F1']},
                {'id': 'review', 'disposition': 'UNKNOWN', 'reason': 'review absent',
                 'owner': 'independent reviewer', 'rollback': 'keep blocked',
                 'lenses': ['governance'], 'dod_refs': ['D2'], 'falsifier_refs': ['F1']},
                {'id': 'runtime', 'disposition': 'EXCLUDED', 'reason': 'source-only fixture',
                 'owner': 'target owner', 'rollback': 'reopen if behavior needed',
                 'lenses': ['dynamic'], 'dod_refs': [], 'falsifier_refs': ['F1']}]}
        return step

    def tomography_receipt(self, commit=None):
        receipt = self.receipt(commit)
        receipt['tree'] = 'c'*40
        receipt['baseline_pr36'] = {'commit': receipt['commit'], 'tree': receipt['tree'],
                                    'focus': None, 'source_process': {'commit': receipt['commit'],
                                    'change_base': 'd'*40, 'focus': None}}
        return receipt

    def test_tomography_declared_domain_coverage(self):
        step = self.tomography_step()
        self.assertIs(validate_step(step), step)
        for change in (
                lambda s: s['tomography']['domains'].pop(),
                lambda s: s['tomography']['domains'][0].update(dod_refs=[]),
                lambda s: s['tomography']['domains'][2].update(dod_refs=['D1']),
                lambda s: s['tomography']['domains'][2].update(falsifier_refs=[]),
                lambda s: s['tomography']['domains'][0].update(falsifier_refs=['missing']),
                lambda s: s['tomography']['domains'][0].update(disposition='UNKNOWN'),
                lambda s: s['tomography']['domains'][0].update(dod_refs=['D2']),
                lambda s: s['roadmap'][0].update(dod_refs=['D2']),
                lambda s: s['tomography']['domains'][0].update(rollback=''),
                lambda s: s['dod']['nodes'][1].update(observation='REPORTED_OBSERVED', evidence_refs=['self']),
                lambda s: s['dod']['nodes'][1].update(scope='SOURCE'),
                lambda s: s['tomography']['context'].update(revision='HEAD')):
            bad = copy.deepcopy(step); change(bad)
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                validate_step(bad)

    def test_tomography_semantic_omission_requires_target_oracle(self):
        # A persistent-data target requires retention. A structurally coherent
        # but false host classification is not discoverable from the map alone.
        step = self.tomography_step()
        step['tomography']['domains'][0]['id'] = 'data-retention'
        self.assertIs(validate_step(step), step)
        def target_oracle(s):
            return any(d['id'] == 'data-retention' and d['disposition'] == 'REQUIRED'
                       for d in s['tomography']['domains'])
        self.assertTrue(target_oracle(step))
        step['tomography']['domains'][0]['id'] = 'unrelated-domain'
        self.assertIs(validate_step(step), step)  # deliberate semantic survivor
        self.assertFalse(target_oracle(step))

    def test_tomography_context_binding_and_atomic_rejection(self):
        step = self.tomography_step()
        receipt = self.tomography_receipt()
        append_chat_iteration(self.bundle, repo=self.repo, step=step, receipt=receipt)
        original = self.bundle.read_bytes()
        for key, value in [('revision', 'b'*40), ('tree', 'b'*40), ('base', 'b'*40), ('focus', 'other.py')]:
            bad = self.tomography_step(2); bad['tomography']['context'][key] = value
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, 'context mismatch'):
                append_chat_iteration(self.bundle, repo=self.repo, step=bad, receipt=receipt)
            self.assertEqual(self.bundle.read_bytes(), original)
        bad = self.tomography_receipt(); bad['baseline_pr36']['source_process']['focus'] = 'other.py'
        with self.assertRaisesRegex(ValueError, 'context mismatch'):
            append_chat_iteration(self.bundle, repo=self.repo, step=self.tomography_step(2), receipt=bad)

    def test_tomography_contract_change_suppresses_stale_next(self):
        receipt = self.tomography_receipt()
        append_chat_iteration(self.bundle, repo=self.repo, step=self.tomography_step(), receipt=receipt)
        changed = self.tomography_step(2)
        changed['tomography']['domains'][0]['reason'] = 'different declared need'
        report = append_chat_iteration(self.bundle, repo=self.repo, step=changed, receipt=receipt)
        c = report['continuation']
        self.assertEqual(c['decision'], 'REVIEW_CHANGED_CONTRACT')
        self.assertEqual(c['next_falsification_actions'], [])
        self.assertIn('D1', c['contract_review']['review_leaves'])
        self.assertIn('D2', c['contract_review']['review_leaves'])
        # Removing the projection cannot silently return to legacy next advice.
        report = append_chat_iteration(self.bundle, repo=self.repo, step=self.step(3), receipt=self.receipt())
        self.assertEqual(report['continuation']['decision'], 'REVIEW_CHANGED_CONTRACT')

    def test_tomography_source_change_and_stall(self):
        append_chat_iteration(self.bundle, repo=self.repo, step=self.tomography_step(), receipt=self.tomography_receipt())
        sha = 'b'*40
        for i in (2, 3, 4):
            report = append_chat_iteration(self.bundle, repo=self.repo,
                step=self.tomography_step(i, sha), receipt=self.tomography_receipt(sha))
            if i == 2:
                self.assertEqual(report['continuation']['decision'], 'REVALIDATE_CHANGED_SOURCE')
        self.assertEqual(report['continuation']['decision'], 'REPLAN_STALLED_REPORTS')
        self.assertFalse(report['continuation']['product_accepted'])

    def test_tomography_cockpit_details_do_not_hide_blockers(self):
        from cora.chat_bundle import render_verified_cockpit
        receipt = self.tomography_receipt()
        append_chat_iteration(self.bundle, repo=self.repo, step=self.tomography_step(), receipt=receipt)
        html = render_verified_cockpit(self.bundle, expected_receipt=receipt)
        self.assertIn('<details><summary>Engineering domains', html)
        self.assertIn('&lt;source&gt; identity', html)
        self.assertNotIn('<source> identity', html)
        self.assertIn('Separate qualified reviewer absent', html.split('</details>', 1)[1])
        self.assertIn('Authorization: NONE', html)

    def reviewed_tomography_step(self, n=1):
        from cora.chat_bundle import TOMOGRAPHY_SCOPE_AXES
        step = self.tomography_step(n)
        step['tomography']['scope_review'] = [
            {'id': axis, 'reason': 'Fixture review of ' + axis,
             'domain_refs': ['source', 'review', 'runtime']}
            for axis in sorted(TOMOGRAPHY_SCOPE_AXES)]
        return step

    def test_scope_review_coverage_and_legacy(self):
        step = self.reviewed_tomography_step()
        self.assertIs(validate_step(step), step)
        self.assertIsNotNone(validate_step(self.tomography_step()))
        for change in (
                lambda rows: rows.pop(),
                lambda rows: rows[0].update(domain_refs=['missing']),
                lambda rows: rows[0].update(reason=''),
                lambda rows: rows[0].update(domain_refs=[]),
                lambda rows: [r.update(domain_refs=['source']) for r in rows]):
            bad = copy.deepcopy(step)
            change(bad['tomography']['scope_review'])
            with self.assertRaises(ValueError):
                validate_step(bad)

    def test_scope_review_change_requires_reconciliation(self):
        receipt = self.tomography_receipt()
        append_chat_iteration(self.bundle, repo=self.repo, step=self.reviewed_tomography_step(), receipt=receipt)
        changed = self.reviewed_tomography_step(2)
        changed['tomography']['scope_review'][0]['reason'] = 'New effect needs review'
        report = append_chat_iteration(self.bundle, repo=self.repo, step=changed, receipt=receipt)
        self.assertEqual(report['continuation']['decision'], 'REVIEW_CHANGED_CONTRACT')
        self.assertFalse(report['continuation'].get('value_next'))
        from cora.chat_bundle import render_verified_cockpit
        html = render_verified_cockpit(self.bundle, expected_receipt=receipt)
        edge = html.split('data-slot="EDGE"', 1)[1].split('</p>', 1)[0]
        self.assertIn('verification strategy changed', edge)

    def test_reviewed_cockpit_keeps_visible_boundary(self):
        from cora.chat_bundle import render_verified_cockpit
        step = self.reviewed_tomography_step()
        step['tomography']['scope_review'][0]['reason'] = '<script>untrusted</script>'
        receipt = self.tomography_receipt()
        append_chat_iteration(self.bundle, repo=self.repo, step=step, receipt=receipt)
        html = render_verified_cockpit(self.bundle, expected_receipt=receipt)
        import re
        self.assertEqual(re.findall(r'data-slot="([A-Z]+)"', html),
                         ['ESITO', 'A', 'B', 'PROVA', 'EDGE', 'NEXT'])
        self.assertIn('Independent acceptance remains open.', html.split('<details id="technical">')[0])
        self.assertIn('&lt;script&gt;untrusted&lt;/script&gt;', html)
        self.assertNotIn('<script>untrusted</script>', html)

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

    def test_value_route_intent_conflict_is_reviewed_and_not_erased_by_later_match(self):
        def with_value(intent, version):
            value = {'schema': 'cora-value-cut/1', 'intent': intent, 'revision': self.sha}
            contract = value if version == 1 else {'schema': 'cora-value-cut/2', 'value': value}
            plan = {'schema': 'cora-value-plan/1', 'intent': intent, 'revision': self.sha}
            if version == 2:
                plan = {'schema': 'cora-value-plan/2', 'shared_value': plan, 'revision': self.sha}
            return dict(self.receipt(), baseline_pr36={'value_route': {'contract': contract, 'plan': plan}})
        # Portable bytes alone do not attest the original value contract.
        first = self.step()
        report = append_chat_iteration(self.bundle, repo=self.repo, step=first,
                                       receipt=with_value('A different end-user outcome', 2))
        advice = report['continuation']
        self.assertEqual(advice['decision'], 'REVIEW_CHANGED_CONTRACT')
        self.assertEqual(advice['next_falsification_actions'], [])
        self.assertIsNotNone(advice['first_unreconciled_contract_review'])
        self.assertEqual(advice['first_unreconciled_contract_review']['iteration'], 1)
        self.assertEqual(advice['first_unreconciled_contract_review']['review_leaves'], ['D1', 'D2'])
        self.assertIn({'path': ['value_route', 'intent'], 'kind': 'REVIEW_UNKNOWN'},
                      advice['contract_review']['changes'])
        self.assertEqual(report['cockpit']['recommended'], 'REPLAN')
        self.assertEqual(report['authorization'], 'NONE')
        with zipfile.ZipFile(self.bundle) as z:
            earlier = {p: z.read(p) for p in z.namelist()}
        matching = with_value(first['intent'], 1)
        later = append_chat_iteration(self.bundle, repo=self.repo, step=self.step(2), receipt=matching)
        self.assertEqual(later['continuation']['decision'], 'REVIEW_CHANGED_CONTRACT')
        self.assertEqual(later['continuation']['next_falsification_actions'], [])
        self.assertEqual(later['continuation']['first_unreconciled_contract_review']['iteration'], 1)
        self.assertEqual(verify_chat_bundle(self.bundle, expected_receipt=matching), later)
        with zipfile.ZipFile(self.bundle) as z:
            self.assertTrue(all(z.read(p) == b for p, b in earlier.items()))

    def test_value_route_literal_only_or_malformed_projection_blocks(self):
        step = self.step()
        for variant in ('v1', 'v2', 'missing', 'wrong_epoch', 'plan_disagrees'):
            with self.subTest(variant=variant):
                value = {'schema': 'cora-value-cut/1', 'intent': step['intent'], 'revision': self.sha}
                plan = {'schema': 'cora-value-plan/1', 'intent': step['intent'], 'revision': self.sha}
                contract = value
                if variant == 'v2':
                    contract = {'schema': 'cora-value-cut/2', 'value': value}
                    plan = {'schema': 'cora-value-plan/2', 'shared_value': plan, 'revision': self.sha}
                elif variant == 'missing':
                    contract = None
                elif variant == 'wrong_epoch':
                    value['revision'] = 'b' * 40
                elif variant == 'plan_disagrees':
                    plan['intent'] = 'Incompatible plan'
                receipt = dict(self.receipt(), baseline_pr36={'value_route': {'contract': contract, 'plan': plan}})
                bundle = self.root / (variant + '.zip')
                report = append_chat_iteration(bundle, repo=self.repo, step=step, receipt=receipt)
                # These legacy fixtures omit all obligations and next projection;
                # equal literal intent alone is no longer sufficient.
                expected = 'REVIEW_CHANGED_CONTRACT'
                self.assertEqual(report['continuation']['decision'], expected)
                self.assertEqual(report['authorization'], 'NONE')
                self.assertEqual(report['status'], 'PORTABLE_BYTES_REPLAYED_NOT_INDEPENDENTLY_ATTESTED')

    def _value_route_fixture(self, *, aligned=True, source_status='PASS_SCOPED'):
        from cora.one_run import _value_next
        step = self.step()
        step['dod']['nodes'][0]['scope'] = 'TARGET_RUNTIME'
        rows = [dict(id=n['id'], scope=n['scope'], depends_on=n['depends_on'],
                     oracle=n['acceptance'], outcome='Observe '+n['id'],
                     falsifier='Break '+n['id'], rollback='Revert '+n['id'])
                for n in step['dod']['nodes']]
        if not aligned:
            rows[0]['oracle'] = 'Different required source check'
        plan = dict(schema='cora-value-plan/1', revision=self.sha,
                    intent=step['intent'], goal='G', poc='D1', obligations=rows,
                    next_unresolved='D1')
        contract = dict(schema='cora-value-cut/1', revision=self.sha, intent=step['intent'])
        route = dict(contract=contract, plan=plan, next=_value_next(plan,source_status),
                     status='PLANNING_ONLY', authorization='NONE')
        receipt = dict(self.receipt(), baseline_pr36=dict(value_route=route, source_status=source_status))
        return step, receipt

    def _v3_route_fixture(self):
        from cora.evidence import domain_hash
        from cora.one_run import _value_next
        step, receipt = self._value_route_fixture()
        base = receipt['baseline_pr36']; route = base['value_route']
        value, shared = route['contract'], route['plan']
        shared.update(authorization='NONE', status='NOT_RUN', goal_status='BLOCKED_EXTERNAL', poc_status='NOT_RUN')
        for n in shared['obligations']:
            n['status'] = 'BLOCKED_EXTERNAL' if n['scope'] == 'EXTERNAL' else 'NOT_RUN'
        contract = dict(schema='cora-value-cut/3', graph_version=2, value=value)
        plan = dict(schema='cora-value-plan/3', graph_version=2, revision=self.sha,
                    shared_value=shared, preferred_for_investigation=None, alternatives=[],
                    next_unresolved=None, next_choice='INVESTIGATE_UNKNOWN_REQUIREMENTS',
                    authorization='NONE', status='NOT_RUN', goal_status='BLOCKED_EXTERNAL',
                    contract_digest=domain_hash('CORA:value-contract:3',contract))
        plan['digest'] = domain_hash('CORA:value-plan:3',plan)
        route.update(contract=contract, plan=plan, next=_value_next(plan,base['source_status']))
        return step, receipt

    def test_v3_projection_preserves_unknown_and_version_drift(self):
        from cora.chat_bundle import _value_projection, _route_contract
        step, receipt = self._v3_route_fixture()
        route = receipt['baseline_pr36']['value_route']
        self.assertEqual(_value_projection(step,receipt),(None,route['next']))
        result = append_chat_iteration(self.bundle,repo=self.repo,step=step,receipt=receipt)
        self.assertEqual(result['continuation']['decision'],'FOLLOW_VALUE_ROUTE')
        self.assertEqual(result['continuation']['value_next'],route['next'])
        self.assertEqual(result['authorization'],'NONE')
        epoch = copy.deepcopy(receipt)
        epoch['baseline_pr36']['value_route']['contract']['value']['revision']='b'*40
        self.assertEqual(_route_contract(receipt),_route_contract(epoch))
        epoch['baseline_pr36']['value_route']['contract']['graph_version']=1
        self.assertNotEqual(_route_contract(receipt),_route_contract(epoch))

    def test_v3_projection_rejects_rehashed_version_and_promotion(self):
        from cora.chat_bundle import _value_projection
        from cora.evidence import domain_hash
        step, receipt = self._v3_route_fixture()
        for change in (lambda r:r['plan'].update(graph_version=1),
                       lambda r:r['plan'].update(graph_version=True),
                       lambda r:r['plan'].update(authorization='MERGE'),
                       lambda r:r['plan']['shared_value'].update(poc_status='PASS'),
                       lambda r:r['plan']['shared_value']['obligations'][0].update(status='PASS'),
                       lambda r:r['contract'].update(graph_version=1)):
            bad=copy.deepcopy(receipt); route=bad['baseline_pr36']['value_route']; change(route)
            plan=route['plan']; plan['digest']=domain_hash('CORA:value-plan:3',{k:v for k,v in plan.items() if k!='digest'})
            self.assertEqual(_value_projection(step,bad),('version_or_plan',None))

    def test_unified_route_never_skips_unrun_value_leaf_for_reported_external(self):
        step, receipt = self._value_route_fixture()
        result = append_chat_iteration(self.bundle, repo=self.repo, step=step, receipt=receipt)
        advice = result['continuation']
        self.assertEqual(advice['decision'], 'FOLLOW_VALUE_ROUTE')
        self.assertEqual(advice['next_unresolved'], 'D1')
        self.assertEqual(advice['next_falsification_actions'], [])
        self.assertEqual(advice['value_next'], receipt['baseline_pr36']['value_route']['next'])
        self.assertEqual(advice['reported_next_unresolved'], 'D2')
        self.assertEqual(result['cockpit']['recommended'], 'PROPOSE_NEXT_CHECK')
        self.assertEqual(result['cockpit']['value_next'], advice['value_next'])
        self.assertEqual(result['authorization'], 'NONE')
        self.assertEqual(verify_chat_bundle(self.bundle, expected_receipt=receipt), result)
        from cora.chat_bundle import render_verified_cockpit
        page = render_verified_cockpit(self.bundle, expected_receipt=receipt)
        self.assertIn('Break D1', page)
        self.assertIn('Revert D1', page)

    def test_unified_route_same_intent_different_cut_blocks_and_retains_history(self):
        step, receipt = self._value_route_fixture(aligned=False)
        result = append_chat_iteration(self.bundle, repo=self.repo, step=step, receipt=receipt)
        advice = result['continuation']
        self.assertEqual(advice['decision'], 'REVIEW_CHANGED_CONTRACT')
        self.assertIsNone(advice['next_unresolved'])
        self.assertIsNone(advice['value_next'])
        self.assertEqual(advice['next_falsification_actions'], [])
        self.assertIsNotNone(advice['first_unreconciled_contract_review'])
        step, receipt = self._value_route_fixture()
        step['iteration'] = 2
        later = append_chat_iteration(self.bundle, repo=self.repo, step=step, receipt=receipt)
        self.assertEqual(later['continuation']['decision'], 'REVIEW_CHANGED_CONTRACT')
        self.assertIsNone(later['continuation']['value_next'])

    def test_unified_route_source_debt_and_user_question_are_single_next(self):
        from cora.one_run import _value_next
        for mode in ('debt', 'question'):
            with self.subTest(mode=mode):
                step, receipt = self._value_route_fixture(source_status='DEBT_BLOCKED')
                base = receipt['baseline_pr36']; route = base['value_route']
                if mode == 'question':
                    shared = route['plan']
                    route['contract'] = dict(schema='cora-value-cut/2', value=route['contract'])
                    route['plan'] = dict(schema='cora-value-plan/2', revision=self.sha,
                        shared_value=shared, alternatives=[], preferred_for_investigation=None,
                        next_unresolved=None, next_choice='CONFIRM_USER_REQUIREMENT', next_question='Must data stay local?')
                    route['next'] = _value_next(route['plan'], base['source_status'])
                result = append_chat_iteration(self.root/(mode+'.zip'), repo=self.repo, step=step, receipt=receipt)
                advice = result['continuation']
                self.assertEqual(advice['decision'], 'FOLLOW_VALUE_ROUTE')
                self.assertIsNone(advice['next_unresolved'])
                self.assertEqual(advice['next_falsification_actions'], [])
                self.assertEqual(advice['value_next'], route['next'])
                self.assertEqual(result['cockpit']['recommended'], 'REPLAN')

    def test_unified_route_refuted_report_or_forged_next_blocks(self):
        for mode in ('refuted', 'forged'):
            with self.subTest(mode=mode):
                step, receipt = self._value_route_fixture()
                if mode == 'refuted':
                    step['dod']['nodes'][0]['observation'] = 'REFUTED'
                    step['roadmap'][0]['dod_refs'].append('D1')
                    step['gaps'][0]['blocks'].append('D1')
                else:
                    receipt['baseline_pr36']['value_route']['next']['action'] = 'Implement without review'
                report = append_chat_iteration(self.root/(mode+'.zip'), repo=self.repo, step=step, receipt=receipt)
                self.assertEqual(report['continuation']['decision'], 'REVIEW_CHANGED_CONTRACT')
                self.assertIsNone(report['continuation']['value_next'])
                self.assertEqual(report['continuation']['next_falsification_actions'], [])

    def test_unified_route_removal_and_same_intent_contract_drift_require_review(self):
        for mode in ('removed', 'changed'):
            with self.subTest(mode=mode):
                step, receipt = self._value_route_fixture()
                bundle = self.root/(mode+'.zip')
                first = append_chat_iteration(bundle, repo=self.repo, step=step, receipt=receipt)
                self.assertEqual(first['continuation']['decision'], 'FOLLOW_VALUE_ROUTE')
                step['iteration'] = 2
                changed = copy.deepcopy(receipt)
                if mode == 'removed':
                    changed.pop('baseline_pr36')
                else:
                    changed['baseline_pr36']['value_route']['contract']['exclusions'] = 'Different exclusions'
                report = append_chat_iteration(bundle, repo=self.repo, step=step, receipt=changed)
                self.assertEqual(report['continuation']['decision'], 'REVIEW_CHANGED_CONTRACT')
                self.assertIsNone(report['continuation']['next_unresolved'])
                self.assertIsNone(report['continuation']['value_next'])
                self.assertEqual(report['continuation']['next_falsification_actions'], [])
                step['iteration'] = 3
                restored = append_chat_iteration(bundle, repo=self.repo, step=step, receipt=receipt)
                self.assertEqual(restored['continuation']['decision'], 'REVIEW_CHANGED_CONTRACT')
                self.assertEqual(restored['continuation']['first_unreconciled_contract_review']['iteration'], 2)

    def test_unified_route_scope_edge_epoch_and_next_tamper(self):
        for mode in ('scope', 'edge', 'epoch', 'next'):
            with self.subTest(mode=mode):
                step, receipt = self._value_route_fixture()
                route = receipt['baseline_pr36']['value_route']
                if mode == 'scope':
                    route['plan']['obligations'][0]['scope'] = 'SOURCE'
                elif mode == 'edge':
                    route['plan']['obligations'][-1]['depends_on'] = ['D2', 'D1']
                elif mode == 'epoch':
                    route['plan']['revision'] = 'b'*40
                else:
                    route['next']['action'] = 'Bypass review'
                result = append_chat_iteration(self.root/(mode+'.zip'), repo=self.repo, step=step, receipt=receipt)
                self.assertEqual(result['continuation']['decision'], 'REVIEW_CHANGED_CONTRACT')
                self.assertIsNone(result['continuation']['value_next'])

    def test_value_route_nested_authority_status_and_duplicate_rows_require_review(self):
        for mode in ('authority', 'status', 'duplicate'):
            with self.subTest(mode=mode):
                step, receipt = self._value_route_fixture()
                route = receipt['baseline_pr36']['value_route']
                if mode == 'authority':
                    route['authorization'] = 'GRANTED'
                elif mode == 'status':
                    route['status'] = 'PASS'
                else:
                    route['plan']['obligations'].append(copy.deepcopy(route['plan']['obligations'][0]))
                result = append_chat_iteration(self.root/(mode+'.zip'), repo=self.repo,
                                               step=step, receipt=receipt)
                advice = result['continuation']
                self.assertEqual(advice['decision'], 'REVIEW_CHANGED_CONTRACT')
                self.assertIsNone(advice['value_next'])
                self.assertEqual(advice['next_falsification_actions'], [])
                self.assertEqual(result['authorization'], 'NONE')

    def test_value_route_source_epoch_and_stall_override_aligned_next(self):
        from cora.chat_bundle import render_verified_cockpit
        for mode, decision, reason in (
                ('epoch', 'REVALIDATE_CHANGED_SOURCE', 'The Git revision changed'),
                ('stall', 'REPLAN_STALLED_REPORTS', 'Recent reports show no new source evidence')):
            with self.subTest(mode=mode):
                step, receipt = self._value_route_fixture()
                bundle = self.root/(mode+'.zip')
                first = append_chat_iteration(bundle, repo=self.repo, step=step, receipt=receipt)
                self.assertEqual(first['continuation']['decision'], 'FOLLOW_VALUE_ROUTE')
                step['iteration'] = 2
                if mode == 'epoch':
                    receipt['commit'] = 'b'*40
                    route = receipt['baseline_pr36']['value_route']
                    route['contract']['revision'] = receipt['commit']
                    route['plan']['revision'] = receipt['commit']
                result = append_chat_iteration(bundle, repo=self.repo, step=step, receipt=receipt)
                if mode == 'stall':
                    step['iteration'] = 3
                    result = append_chat_iteration(bundle, repo=self.repo, step=step, receipt=receipt)
                self.assertEqual(result['continuation']['decision'], decision)
                self.assertIsNone(result['continuation']['value_next'])
                self.assertEqual(result['continuation']['next_falsification_actions'], [])
                self.assertEqual(result, verify_chat_bundle(bundle, expected_receipt=receipt))
                page = render_verified_cockpit(bundle, expected_receipt=receipt)
                self.assertIn('Value route suspended; ' + reason, page)
                self.assertIn('No ordinary check is selected; resolve the continuation decision first.', page)
                self.assertNotIn('Use only that NEXT as a copy-only proposal', page)
                self.assertIn('Caller history, not the combined NEXT.', page)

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
