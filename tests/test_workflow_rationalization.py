"""Actual Git fixtures and 1,000 conservative workflow-syntax counterexamples."""
from __future__ import annotations

import json
import hashlib
import subprocess
import tempfile
import unittest
from pathlib import Path

from cora.workflow_rationalization import audit_workflows, verify_workflows, _parse
from cora.reticulum import ordered_cut

ROOT = Path(__file__).resolve().parents[1]
SIMPLE = "on: [push]\njobs:\n  check:\n    runs-on: ubuntu-latest\n    steps:\n      - run: echo ok\n"


def cmd(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args],
                                   stderr=subprocess.PIPE).decode().strip()


def change(repo, files=None, removed=()):
    for name, content in (files or {}).items():
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    for name in removed:
        (repo / name).unlink()
    cmd(repo, "add", "-A")
    cmd(repo, "commit", "-qm", "source fixture")
    return cmd(repo, "rev-parse", "HEAD")


def create(folder, files):
    repo = folder / "repo"
    repo.mkdir()
    cmd(repo, "init", "-q")
    cmd(repo, "config", "user.name", "CORA fixture")
    cmd(repo, "config", "user.email", "fixture@example.invalid")
    change(repo, files)
    return repo


class WorkflowRationalizationTests(unittest.TestCase):
    def test_self_source_inventory_and_dod(self):
        r = audit_workflows(ROOT)
        self.assertEqual(r["source_status"], "PASS_SCOPED_SOURCE")
        self.assertGreaterEqual(r["workflow_count"], 12)
        self.assertEqual(r["authorization"], "NONE")
        self.assertEqual(r["governed_status"], "BLOCKED_EXTERNAL")
        self.assertTrue(all(not row["retirement_authorized"] for row in r["workflows"]))
        verify_workflows(ROOT, r)
        doc = json.loads((ROOT / ".cora/contracts/dod/workflow-dod.json").read_text("utf-8"))
        self.assertEqual(len(ordered_cut(doc["nodes"], "G_WORKFLOW_GOVERNED")), 15)

    def test_workflow_labels_express_permanent_business_obligations(self):
        workflows = sorted((ROOT / '.github/workflows').glob('*.yml'))
        self.assertEqual(len(workflows), 14)
        labels = []
        for path in workflows:
            with self.subTest(workflow=path.name):
                first = path.read_text(encoding='utf-8').splitlines()[0]
                self.assertTrue(first.startswith('name: CORA | '), first)
                label = first.partition('name: CORA | ')[2].strip()
                self.assertGreaterEqual(len(label.split()), 2)
                self.assertNotRegex(label, r'(?i)\bpr[-_# ]?\d+\b')
                labels.append(label)
        self.assertEqual(len(labels), len(set(labels)))

    def test_current_test_module_names_express_capabilities(self):
        modules = sorted((ROOT / 'tests').glob('test_*.py'))
        self.assertGreaterEqual(len(modules), 61)
        self.assertEqual(len({p.name for p in modules}), len(modules))
        for path in modules:
            with self.subTest(path=path.name):
                self.assertNotRegex(path.name, r'(?i)(?:^|_)pr\d+(?=_|\.|$)')
        # Falsifiers must be rejected regardless of the evolving module count.
        for forged in ('test_pr01.py', 'test_pr87_cockpit.py',
                       'test_continuous_pr14.py'):
            self.assertRegex(forged, r'(?i)(?:^|_)pr\d+(?=_|\.|$)')

    def test_all_explicit_unittest_patterns_reach_live_modules(self):
        # Detect the silent-zero-tests failure mode for quoted AND unquoted -p.
        import fnmatch
        import re
        modules = {p.name for p in (ROOT / 'tests').glob('test_*.py')}
        sources = sorted((ROOT / '.github/workflows').glob('*.yml'))
        pattern = re.compile(
            r"""python -m unittest discover -s tests -p\s+(?:'([^']+)'|"([^"]+)"|([^\s]+))""")
        selectors = []
        for workflow in sources:
            for match in pattern.finditer(workflow.read_text(encoding='utf-8')):
                selected_pattern = next(x for x in match.groups() if x is not None)
                selected = {n for n in modules if fnmatch.fnmatchcase(n, selected_pattern)}
                with self.subTest(workflow=workflow.name, pattern=selected_pattern):
                    self.assertTrue(selected, 'empty CI discovery selector')
                    self.assertNotRegex(selected_pattern,
                                        r'(?i)(?:^|_)pr\d+(?=_|\.|$)')
                selectors.append((workflow.name, selected_pattern, selected))
        self.assertGreaterEqual(len(selectors), 56)
        for forged in ('test_pr07.py', 'test_pr25_method_synthesis.py',
                       'test_nonexistent_module.py'):
            self.assertFalse(any(fnmatch.fnmatchcase(n, forged) for n in modules))

    def test_workflow_literal_test_paths_are_live_and_falsifiable(self):
        # A selector can be correct while a separate CLI --path is stale.
        import re
        live = {p.name for p in (ROOT / "tests").glob("test_*.py")}
        pattern = re.compile(r"tests/(test_[A-Za-z0-9_.-]+[.]py)")
        observed = 0
        for workflow in sorted((ROOT / ".github/workflows").glob("*.yml")):
            for name in pattern.findall(workflow.read_text(encoding="utf-8")):
                with self.subTest(workflow=workflow.name, source=name):
                    self.assertIn(name, live, "dangling workflow test-path consumer")
                observed += 1
        self.assertGreater(observed, 0, "no workflow test-path consumers inspected")
        for mutant in ("tests/test_pr10_artifact_roles.py",
                       "tests/test_nonexistent_semantic_contract.py"):
            self.assertTrue(set(pattern.findall(mutant)) - live,
                            "adversarial stale path escaped the source oracle")

    def test_real_git_inbound_and_priviliged_workflows(self):
        with tempfile.TemporaryDirectory() as t:
            repo = create(Path(t), {
                ".github/workflows/engine.yml": "on: [workflow_call]\njobs:\n  test:\n    runs-on: ubuntu-latest\n",
                ".github/workflows/caller.yml": "on: [push]\njobs:\n  gate:\n    uses: ./.github/workflows/engine.yml\n",
                ".github/workflows/release.yml": "on: [pull_request_target]\npermissions:\n  contents: write\njobs:\n  ship:\n    runs-on: ubuntu-latest\n    steps:\n      - run: gh release create\n",
                "README.md": "uses .github/workflows/engine.yml\n",
            })
            out = audit_workflows(repo)
            target = next(x for x in out["workflows"] if x["path"].endswith("engine.yml"))
            self.assertEqual(target["in_repo_callers"], [".github/workflows/caller.yml"])
            self.assertEqual(target["other_literal_references"], ["README.md"])
            self.assertFalse(target["retirement_authorized"])
            other = next(x for x in out["workflows"] if x["path"].endswith("release.yml"))
            self.assertIn("PR_TARGET_PRIVILEGE", other["flags"])
            self.assertIn("WRITE_OR_OIDC_PERMISSION", other["flags"])
            verify_workflows(repo, out)

    def test_real_git_retirement_plan_and_forged_receipt(self):
        with tempfile.TemporaryDirectory() as t:
            repo = create(Path(t), {".github/workflows/old.yml": SIMPLE,
                                    ".github/workflows/new.yml": SIMPLE})
            original = audit_workflows(repo)
            self.assertTrue(all(x["disposition"] == "REVIEW_CONSOLIDATION_CANDIDATE"
                                for x in original["workflows"]))
            previous = cmd(repo, "rev-parse", "HEAD")
            head = change(repo, removed=(".github/workflows/old.yml",))
            delta = audit_workflows(repo, head, base=previous)
            self.assertEqual(delta["changes"][0]["operation"], "REMOVE")
            self.assertEqual(delta["changes"][0]["governance"], "BLOCKED_EXTERNAL")
            self.assertFalse(delta["changes"][0]["retirement_authorized"])
            verify_workflows(repo, delta)
            tampered = json.loads(json.dumps(delta))
            tampered["changes"][0]["retirement_authorized"] = True
            with self.assertRaises(ValueError):
                verify_workflows(repo, tampered)
            with self.assertRaises(ValueError):
                verify_workflows(repo, dict(delta, commit=previous))
            self.assertNotEqual(original["receipt_sha256"], delta["receipt_sha256"])

    def test_dirty_tree_and_incomplete_scan_remain_honest(self):
        with tempfile.TemporaryDirectory() as t:
            repo = create(Path(t), {".github/workflows/a.yml": SIMPLE})
            original = audit_workflows(repo)
            (repo / ".github/workflows/a.yml").write_text("uncommitted", encoding="utf-8")
            self.assertEqual(original, audit_workflows(repo))
            change(repo, {"notes.json": "x" * 524400})
            outcome = audit_workflows(repo)
            self.assertFalse(outcome["source_scan_complete"])
            self.assertEqual(outcome["source_status"], "DEBT_BLOCKED_SOURCE_SCAN")
            self.assertFalse(outcome["workflows"][0]["retirement_authorized"])

    def test_documentation_and_core_ci_preserve_nonbypassable_evidence_gates(self):
        """Source-level falsifiers for 3.11/3.13 docs and native-suite AND-gate.

        This cannot prove GitHub runner policy, but detects silent weakening of
        the source CI wiring that allowed a stale PR63 assertion to turn red.
        """
        doc = (ROOT / '.github/workflows/ci-documentation.yml').read_text('utf-8')
        core = (ROOT / '.github/workflows/ci-verify-pull-request.yml').read_text('utf-8')
        def issues(doc_source, core_source):
            errors = []
            doc_required = {
                'two-interpreters': "python-version: ['3.11','3.13']",
                'test-owner': "-p 'test_enterprise_documentation.py' -v",
                'read-git': 'fetch-depth: 0',
                'exact-sha': 'ref: ${{ github.event.pull_request.head.sha || github.sha }}',
                'source-verifier': 'python tools/verify_documentation.py --repo .',
            }
            core_required = {
                'git-history': 'fetch-depth: 0',
                'exact-sha': 'ref: ${{ github.event.pull_request.head.sha || github.sha }}',
                'full-native': 'python -m unittest discover -s tests -v',
                'real-exit': 'status=0',
                'record-exit': 'echo "status=$status" >> "$GITHUB_OUTPUT"',
                'enforce-exit': 'test "${{ steps.full_native_suite.outputs.status }}" -eq 0',
                'two-cut-gate': 'needs: [native_suite, source_stress]',
                'always-execute-gate': '  verify:\n    needs: [native_suite, source_stress]\n    if: always()',
                'native-required': 'test "$NATIVE_RESULT" = success',
                'stress-required': 'test "$STRESS_RESULT" = success',
            }
            for name, marker in doc_required.items():
                if marker not in doc_source:
                    errors.append('documentation-' + name)
            for name, marker in core_required.items():
                if marker not in core_source:
                    errors.append('core-' + name)
            # Full packaging and activation must both vote. Keep the
            # expensive complete-tree witness outside discovery, on its
            # independent original-Git runner, not an optional sidecar.
            stress = core_source.split('  source_stress:\n', 1)[-1].split('  verify:\n', 1)[0]
            witness = stress.split('      - name: Verify complete current and ancestral Project ZIPs in original Git\n', 1)
            block = witness[1].split('      - name:', 1)[0] if len(witness)==2 else ''
            if ("ProjectAdapterV2Tests('verify_full_tree_project_zip')" not in block
                    or 'test "$(git rev-parse HEAD)" = "$EXPECTED_SHA"' not in block
                    or 'ok=result.wasSuccessful() and result.testsRun==1 and not result.skipped and not result.expectedFailures' not in block
                    or 'sys.exit(0 if ok else 1)' not in block
                    or 'id: project_zip_witness' not in block
                    or "python - <<'PY' || zip_status=$?" not in block
                    or 'echo "zip_status=$zip_status" >> "$GITHUB_OUTPUT"' not in block
                    or 'continue-on-error:' in block or '\n        if:' in block
                    or '      - name: "Enforce complete Project ZIP witness - ${{ steps.project_zip_witness.outputs.diagnostic }}"\n        if: always()\n        run: test "${{ steps.project_zip_witness.outputs.zip_status }}" = 0' not in stress):
                errors.append('core-project-zip-vote')
            return errors
        self.assertEqual(issues(doc, core), [])
        doc_mutants = (
            ("python-version: ['3.11','3.13']", "python-version: ['3.13']", 'documentation-two-interpreters'),
            ("-p 'test_enterprise_documentation.py' -v", "-p 'test_nonexistent.py' -v", 'documentation-test-owner'),
            ('fetch-depth: 0', 'fetch-depth: 1', 'documentation-read-git'),
            ('python tools/verify_documentation.py --repo .', 'echo no-verification', 'documentation-source-verifier'),
        )
        core_mutants = (
            ('python -m unittest discover -s tests -v', 'echo run-no-tests', 'core-full-native'),
            ('echo "status=$status" >> "$GITHUB_OUTPUT"', 'echo "status=0" >> "$GITHUB_OUTPUT"', 'core-record-exit'),
            ('test "${{ steps.full_native_suite.outputs.status }}" -eq 0', 'echo okay', 'core-enforce-exit'),
            ('needs: [native_suite, source_stress]', 'needs: [source_stress]', 'core-two-cut-gate'),
            ('  verify:\n    needs: [native_suite, source_stress]\n    if: always()', '  verify:\n    needs: [native_suite, source_stress]\n    if: success()', 'core-always-execute-gate'),
            ('test "$NATIVE_RESULT" = success', 'echo skip-native', 'core-native-required'),
            ('test "$STRESS_RESULT" = success', 'echo skip-stress', 'core-stress-required'),
            ("ProjectAdapterV2Tests('verify_full_tree_project_zip')", "ProjectAdapterV2Tests('test_source_contract_and_external_consumers')", 'core-project-zip-vote'),
            ('sys.exit(0 if ok else 1)', 'sys.exit(0)', 'core-project-zip-vote'),
            ('echo "zip_status=$zip_status" >> "$GITHUB_OUTPUT"', 'echo "zip_status=0" >> "$GITHUB_OUTPUT"', 'core-project-zip-vote'),
            ('run: test "${{ steps.project_zip_witness.outputs.zip_status }}" = 0', 'run: echo bypass', 'core-project-zip-vote'),
            ('        if: always()\n        run: test "${{ steps.project_zip_witness.outputs.zip_status }}" = 0', '        if: success()\n        run: test "${{ steps.project_zip_witness.outputs.zip_status }}" = 0', 'core-project-zip-vote'),
            ('- name: Verify complete current and ancestral Project ZIPs in original Git\n', '- name: Verify complete current and ancestral Project ZIPs in original Git\n        continue-on-error: true\n', 'core-project-zip-vote'),
        )
        for old, new, expected in doc_mutants:
            with self.subTest(falsifier=expected):
                self.assertIn(old, doc)
                self.assertIn(expected, issues(doc.replace(old, new), core))
        for old, new, expected in core_mutants:
            with self.subTest(falsifier=expected):
                self.assertIn(old, core)
                self.assertIn(expected, issues(doc, core.replace(old, new, 1)))

    def test_first_native_and_semantic_trace_preserve_real_exit(self):
        """Exercise the actual workflow shell with a controlled test emitter.

        This qualifies exit propagation and diagnostics, not the full CI suite.
        """
        import os
        import re
        import sys
        import textwrap
        sha = cmd(ROOT, 'rev-parse', 'HEAD')
        for path, job, capture, invocation, log, minimum, maximum in (
                ('ci-verify-pull-request.yml', 'native_suite', 'full_native_suite',
                 'python -m unittest discover -s tests -v',
                 '/tmp/cora-full-native-unit.log', 65, 90),
                ('ci-semantic-lattice.yml', 'semantic-lattice', 'full_semantic_suite',
                 'coverage run --branch --source=src/cora -m unittest discover -s tests -q',
                 '/tmp/cora-semantic-unit.log', 70, 90)):
            with self.subTest(path=path):
                source = (ROOT / '.github/workflows' / path).read_text('utf-8')
                section = source.split('  '+job+':\n', 1)[1]
                budget = re.search(r'(?m)^    timeout-minutes: (\d+)$', section)
                self.assertIsNotNone(budget)
                self.assertLessEqual(minimum, int(budget.group(1)))
                self.assertLessEqual(int(budget.group(1)), maximum)
                marker = '        id: '+capture+'\n        run: |\n'
                self.assertEqual(source.count(marker), 1)
                block = textwrap.dedent(source.split(marker, 1)[1].split('\n      - name:', 1)[0])
                self.assertIn('set -o pipefail', block)
                self.assertIn(' | tee '+log+' || status=$?', block)
                gate = 'test "${{ steps.'+capture+'.outputs.status }}" -eq 0'
                self.assertIn(gate, source)
                self.assertEqual(block.count(invocation), 1)
                with tempfile.TemporaryDirectory() as td:
                    root = Path(td)
                    fixture = root / 'emitter.py'
                    fixture.write_text('import sys\nstatus=int(sys.argv[1])\n'
                                       'print("FAIL: test_frozen_oracle (fixture)") if status == 1 else None\n'
                                       'print(\'ERROR: test_frozen_oracle (fixture)\\nTraceback (most recent call last):\\n  File \"/private/runner/tests/test_frozen_oracle.py\", line 37, in test_frozen_oracle\\n    secret_fixture_text\\nAssertionError: private_message\') if status == 2 else None\n'
                                       'print("Ran 2 tests in 0.1s") if status != 124 else print("partial trace")\n'
                                       'raise SystemExit(status)\n', encoding='utf-8')
                    local_log = root / 'first-run.log'
                    local_output = root / 'output'
                    block = (block.replace(invocation, '"$ORACLE_PYTHON" "$ORACLE_FIXTURE" "$ORACLE_EXIT"')
                             .replace(log, str(local_log))
                             .replace('${{ github.event.pull_request.head.sha || github.sha }}', sha))
                    for status in (0, 1, 2, 124):
                        with self.subTest(status=status):
                            local_output.write_text('', encoding='utf-8')
                            env = {**os.environ, 'GITHUB_OUTPUT': str(local_output),
                                   'ORACLE_PYTHON': sys.executable, 'ORACLE_FIXTURE': str(fixture),
                                   'ORACLE_EXIT': str(status)}
                            result = subprocess.run(['bash','-e','-c',block], cwd=ROOT, env=env,
                                                    capture_output=True, text=True, timeout=15)
                            self.assertEqual(result.returncode, 0, result.stderr)
                            observed = dict(line.split('=', 1) for line in local_output.read_text().splitlines())
                            expected_failure = 'test_frozen_oracle' if status in (1, 2) else 'NO_NAMED_FAIL'
                            if status == 2 and capture == 'full_native_suite':
                                expected_failure += '@test_frozen_oracle.py:37'
                            self.assertEqual(observed, {'status':str(status), 'ran':'UNKNOWN' if status == 124 else '2',
                                'failures':expected_failure})
                            self.assertNotIn('private', local_output.read_text())
                            self.assertNotIn('secret_fixture_text', local_output.read_text())
                            self.assertEqual(local_log.read_text(), result.stdout)
                            enforced = subprocess.run(['bash','-e','-c',gate.replace(
                                '${{ steps.'+capture+'.outputs.status }}', observed['status'])],
                                capture_output=True, timeout=15)
                            self.assertEqual(enforced.returncode == 0, status == 0)

    def test_one_thousand_typed_adversarial_patterns(self):
        distinct = set()
        for family in range(10):
            for i in range(100):
                text = SIMPLE + f"\n# family={family} vector={i}\n"
                if family == 0:
                    text = text.replace("on: [push]", "on: [workflow_dispatch]")
                    expected = "MANUAL_OR_SCHEDULED_ENTRY"
                elif family == 1:
                    text += "      - run: gh release create\n"
                    expected = "POSSIBLE_RELEASE_OR_DEPLOYMENT"
                elif family == 2:
                    text += "permissions:\n  contents: write\n"
                    expected = "WRITE_OR_OIDC_PERMISSION"
                elif family == 3:
                    text += "      - run: echo " + chr(36) + "{{ secrets.KEY }}\n"
                    expected = "POSSIBLE_SECRETS_ACCESS"
                elif family == 4:
                    text = text.replace("on: [push]", "on: [workflow_call]")
                    expected = "REUSABLE_WORKFLOW_ENTRY"
                elif family == 5:
                    text = text.replace("on: [push]", "on: [schedule]")
                    expected = "MANUAL_OR_SCHEDULED_ENTRY"
                elif family == 6:
                    text += f"      - uses: ./.github/workflows/t-{i}.yml\n"
                    expected = "EDGE"
                elif family == 7:
                    text = text.replace("jobs:", "unsupported:")
                    expected = "PARTIAL_YAML_PARSE"
                elif family == 8:
                    text = text.replace("on: [push]", "on: [pull_request_target]")
                    expected = "PR_TARGET_PRIVILEGE"
                else:
                    text += "      - uses: acme/tools/.github/workflows/build.yml@main\n"
                    expected = "EXTERNAL_REUSABLE_WORKFLOW_REFERENCE"
                row = _parse(text)
                if expected == "EDGE":
                    self.assertEqual(row["local_workflow_calls"],
                                     [f".github/workflows/t-{i}.yml"])
                else:
                    self.assertIn(expected, row["flags"])
                digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
                self.assertNotIn(digest, distinct)
                distinct.add(digest)
        self.assertEqual(len(distinct), 1000)



class WorkflowObservationTests(unittest.TestCase):
    def test_native_observation_and_replay(self):
        from cora.workflow_rationalization import observe_workflow, verify_workflow_observation
        with tempfile.TemporaryDirectory() as t:
            path = ".github/workflows/a.yml"
            repo = create(Path(t), {path: SIMPLE})
            expected = {"schema": "cora-workflow-observation-input/1",
                        "commit": cmd(repo, "rev-parse", "HEAD"),
                        "tree": cmd(repo, "rev-parse", "HEAD^{tree}"),
                        "workflow": path, "workflow_blob": cmd(repo, "rev-parse", "HEAD:" + path),
                        "run_id": 1, "run_attempt": 1, "job_id": 2, "recipe_sha256": "a" * 64,
                        "exit_code": 1, "registry": {"alpha": "A", "beta": "B", "gamma": "C"}}
            raw = b"TAP version 13\nnot ok 1 - alpha\nnot ok 2 - beta\nok 3 - gamma # SKIP\n1..3\n# tests 3\n# pass 0\n# fail 2\n# skipped 1\n# cancelled 0\n# todo 0\n"
            def observe(data=raw, **changes):
                return observe_workflow(repo, "HEAD", dict(expected, **changes), data)
            report = observe()
            self.assertTrue(report["complete_flat_observation"])
            self.assertEqual(report["approved_results"], {"A": "FAIL", "B": "FAIL", "C": "SKIPPED"})
            self.assertEqual(report["native_vote"], "UNCHANGED")
            self.assertEqual(report["observer"], "NOT_ATTESTED")
            verify_workflow_observation(repo, report, expected, raw)
            for data in (raw.split(b"# tests")[0], raw + b"    not ok 1 - nested\n",
                         raw + b"ok 2 - beta\n", raw.replace(b"alpha", b"private-token-example"),
                         raw + b"# fail 2\n", b"\xff", raw.replace(b"1..3", b"1..9")):
                with self.subTest(data=data[-30:]):
                    partial = observe(data)
                    self.assertFalse(partial["complete_flat_observation"])
                    self.assertNotIn("private-token-example", json.dumps(partial))
                    self.assertEqual(partial["native_vote"], "UNCHANGED")
            self.assertFalse(observe(exit_code=0)["complete_flat_observation"])
            self.assertEqual(observe(None, exit_code=None)["status"], "NOT_RUN")
            self.assertEqual(observe(None)["status"], "INCOMPLETE")
            for changes in ({"tree": "0" * 40}, {"workflow_blob": "0" * 40}, {"run_id": True},
                            {"registry": {"alpha": "A", "beta": "A"}}, {"exit_code": True}):
                with self.subTest(changes=changes), self.assertRaises(ValueError):
                    observe(**changes)
            for forged in (dict(report, observer="AUTHENTICATED"), dict(report, status="PASS"),
                           dict(report, approved_results={}), dict(report, native_vote="PASS")):
                with self.assertRaises(ValueError):
                    verify_workflow_observation(repo, forged, expected, raw)
            with self.assertRaises(ValueError):
                verify_workflow_observation(repo, report, dict(expected, run_attempt=2), raw)
            with self.assertRaises(ValueError):
                verify_workflow_observation(repo, report, expected, raw + b"\n")
            change(repo, {path: SIMPLE + "# changed\n"})
            with self.assertRaises(ValueError):
                observe()
            # Original committed scope remains replayable; no current HEAD promotion.
            verify_workflow_observation(repo, report, expected, raw)


    def test_structured_node_observation_keeps_nested_identities(self):
        from cora.workflow_rationalization import observe_workflow, verify_workflow_observation
        with tempfile.TemporaryDirectory() as td:
            path = ".github/workflows/a.yml"
            source = "test/example.test.mjs"
            repo = create(Path(td), {path: SIMPLE, source: "// declared fixture\n"})
            def event(name, line, nesting, number, outcome="fail", skip=False):
                return dict(type=outcome, file=source, line=line, column=1, nesting=nesting,
                            number=number, name=name, kind="test", skip=skip, todo=False)
            events = [event("same", 2, 1, 1), event("same", 3, 1, 2),
                      event("parent", 1, 0, 1), event("skip", 4, 0, 2, "pass", True)]
            summary = dict(type="summary", success=False, counts=dict(
                tests=4, failed=3, passed=0, cancelled=0, skipped=1, todo=0, suites=0, topLevel=2))
            registry = {json.dumps([source, line, 1, nesting, number, name, "test"],
                                   ensure_ascii=True, separators=(",", ":")): ident
                        for line, nesting, number, name, ident in
                        [(2, 1, 1, "same", "A"), (3, 1, 2, "same", "B"),
                         (1, 0, 1, "parent", "P"), (4, 0, 2, "skip", "S")]}
            expected = dict(schema="cora-workflow-observation-input/2",
                            commit=cmd(repo, "rev-parse", "HEAD"),
                            tree=cmd(repo, "rev-parse", "HEAD^{tree}"), workflow=path,
                            workflow_blob=cmd(repo, "rev-parse", "HEAD:" + path),
                            run_id=1, run_attempt=1, job_id=2, recipe_sha256="b"*64,
                            exit_code=1, registry=registry)
            def encode(items):
                return ("\n".join(json.dumps(x) for x in items) + "\n").encode()
            raw = encode(events + [summary])
            report = observe_workflow(repo, "HEAD", expected, raw)
            self.assertTrue(report["complete_node_observation"])
            self.assertNotIn("complete_flat_observation", report)
            self.assertEqual(report["approved_results"], dict(A="FAIL", B="FAIL", P="FAIL", S="SKIPPED"))
            self.assertEqual(report["observed_failure_count"], 3)
            verify_workflow_observation(repo, report, expected, raw)
            for items in (events, events + [events[0], summary], events + [dict(summary, success=True)],
                          [dict(events[0], file="../escape")] + events[1:] + [summary],
                          [dict(events[0], todo=True)] + events[1:] + [summary],
                          [dict(events[0], kind="suite")] + events[1:] + [summary]):
                with self.subTest(items=items):
                    self.assertFalse(observe_workflow(repo, "HEAD", expected, encode(items))["complete_node_observation"])
            partial = observe_workflow(repo, "HEAD", dict(expected, registry={}), raw)
            self.assertFalse(partial["complete_node_observation"])
            self.assertEqual(partial["unregistered_failure_count"], 3)
            self.assertEqual(partial["native_vote"], "UNCHANGED")
            self.assertNotIn("same", json.dumps(partial))
            with self.assertRaises(ValueError):
                verify_workflow_observation(repo, dict(report, observer="AUTHENTICATED"), expected, raw)


    def test_self_unittest_observation_uses_original_git_and_native_trace(self):
        import sys
        from cora.workflow_rationalization import self_unittest_context, observe_workflow, verify_workflow_observation
        from cora.reticulum import invalidated_witnesses
        with tempfile.TemporaryDirectory() as td:
            workflow = ".github/workflows/a.yml"
            path = "tests/test_sample.py"
            source = '''import unittest
class Sample(unittest.TestCase):
    def test_alpha(self):
        """A split description."""
        self.fail("first")
    def test_beta(self):
        raise RuntimeError("second")
    @unittest.skip("fixture")
    def test_gamma(self):
        pass
    def test_ok(self):
        pass
'''
            repo = create(Path(td), {workflow: SIMPLE, path: source})
            expected = self_unittest_context(repo, "HEAD", workflow, run_id=1,
                run_attempt=1, job_key="native_suite", exit_code=1, recipe_sha256="b"*64)
            native = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
                                    cwd=repo, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                    check=False, timeout=30)
            self.assertEqual(native.returncode, 1)
            report = observe_workflow(repo, "HEAD", expected, native.stdout)
            self.assertTrue(report["complete_unittest_observation"], report["warnings"])
            self.assertEqual(report["observed_failure_count"], 2)
            self.assertEqual(report["observed_count"], 4)
            self.assertEqual(report["native_vote"], "UNCHANGED")
            self.assertEqual(report["continuation"]["next_action"], "REVIEW_OBSERVED_FAILURES")
            self.assertEqual(len(report["continuation"]["failing_ids"]), 2)
            verify_workflow_observation(repo, report, expected, native.stdout)
            for raw in (native.stdout.split(b"Ran 4 tests")[0], native.stdout + b"\nFAILED\n",
                        native.stdout.replace(b"failures=1", b"failures=2")):
                self.assertFalse(observe_workflow(repo, "HEAD", expected, raw)["complete_unittest_observation"])
            with self.assertRaises(ValueError):
                observe_workflow(repo, "HEAD", dict(expected, registry={}), native.stdout)
            forged = json.loads(json.dumps(report))
            forged["continuation"]["next_action"] = "MERGE"
            with self.assertRaises(ValueError):
                verify_workflow_observation(repo, forged, expected, native.stdout)
            successor = change(repo, {path: source + "\n# successor\n"})
            dependencies = report["continuation"]["witnesses"]
            cut = invalidated_witnesses(dependencies, [path], source_revision=successor)
            self.assertTrue(all(x["state"] == "INVALIDATED_BY_CHANGED_SOURCE" for x in cut["witnesses"]))
            self.assertTrue(all(x["scope"] == "TARGET_RUNTIME" for x in cut["witnesses"]))
            with self.assertRaises(ValueError):
                observe_workflow(repo, "HEAD", expected, native.stdout)
            verify_workflow_observation(repo, report, expected, native.stdout)


    def test_self_observer_keeps_original_voting_gate_and_single_native_invocation(self):
        source = (ROOT / ".github/workflows/ci-verify-pull-request.yml").read_text("utf-8")
        boundary = "      - name: Observe retained native trace with CORA AoA (non-voting)"
        self.assertEqual(source.count(boundary), 1)
        original, tail = source.split(boundary)
        sidecar, voting = tail.split("  source_stress:\n", 1)
        command = "python -m unittest discover -s tests -v"
        self.assertEqual(source.count(command), 1)
        self.assertIn("recipe_sha256='" + hashlib.sha256(command.encode("ascii")).hexdigest() + "'", sidecar)
        self.assertEqual(original.count(command + " 2>&1"), 1)
        self.assertIn('test "${{ steps.full_native_suite.outputs.status }}" -eq 0', original)
        self.assertIn("Falsify self-assurance guards with six disposable source mutants", original)
        self.assertNotIn("python -m unittest discover -s tests -v 2>&1", sidecar)
        self.assertIn("cora workflow-audit", sidecar)
        self.assertIn("cora verify-workflows", sidecar)
        self.assertEqual(sidecar.count("continue-on-error: true"), 2)
        self.assertEqual(sidecar.count("timeout-minutes: 2"), 2)
        self.assertIn("needs: [native_suite, source_stress]", voting)


    def test_bound_capture_native_bytes_and_10000_adverse_transactions(self):
        import itertools
        from cora.workflow_rationalization import (
            BOUND_INPUT, CAPTURE_PINS, _validate_bound_capture, observe_workflow,
            verify_workflow_observation, read_observation_inputs)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            workflow = ".github/workflows/a.yml"
            repo = create(root, {workflow: SIMPLE})
            context = {"schema": "cora-workflow-observation-input/1",
                       "commit": cmd(repo, "rev-parse", "HEAD"),
                       "tree": cmd(repo, "rev-parse", "HEAD^{tree}"), "workflow": workflow,
                       "workflow_blob": cmd(repo, "rev-parse", "HEAD:" + workflow),
                       "run_id": 1, "run_attempt": 1, "job_id": 2, "recipe_sha256": "a"*64,
                       "exit_code": 1, "registry": {"alpha": "A", "beta": "B"}}
            trace = (b"TAP version 13\nnot ok 1 - alpha\nok 2 - beta\n1..2\n"
                     b"# tests 2\n# suites 0\n# pass 1\n# fail 1\n# cancelled 0\n"
                     b"# skipped 0\n# todo 0\n# duration_ms 1.2\n")
            encode = lambda x: json.dumps(x, sort_keys=True).encode()
            sha = lambda x: hashlib.sha256(x).hexdigest()
            def packet(files):
                inventory = {k: {"bytes": len(v), "sha256": sha(v)} for k,v in files.items()}
                manifest = encode(dict(schema="ikant-aoa-capture/1", native_exit=1,
                                       native_vote="UNCHANGED", files=inventory))
                pins = {"schema": CAPTURE_PINS, "commit": context["commit"],
                        "files": {k: sha(v) for k,v in files.items()} | {"manifest.json": sha(manifest)}}
                return {"schema": BOUND_INPUT, "commit": context["commit"], "pins": pins,
                        "files": files, "manifest": manifest, "ready": sha(manifest).encode()}
            base = packet({"context.json": encode(context), "native.tap": trace})
            self.assertEqual(_validate_bound_capture(base), context)
            report = observe_workflow(repo, "HEAD", base, None)
            self.assertTrue(report["complete_bound_observation"], report["warnings"])
            self.assertEqual(report["approved_results"], {"A": "FAIL", "B": "REPORTED_OK"})
            self.assertEqual(report["native_vote"], "UNCHANGED")
            self.assertEqual(report["continuation"]["next_action"], "REVIEW_OBSERVED_FAILURES")
            self.assertEqual(report["observer"], "NOT_ATTESTED")
            verify_workflow_observation(repo, report, base, None)
            with self.assertRaises(ValueError):
                verify_workflow_observation(repo, dict(report, observed_failure_count=True), base, None)
            # Four dimensions: independent manifest, marker, context and trace
            # variants. 9,999 non-neutral combinations + coherent rehash.
            manifests = [base["manifest"]]
            for changes in ({"native_vote":"PASS"},{"native_exit":True},{"native_exit":0},
                            {"schema":"forged"},{"authority":"GRANTED"},{"files":{}},
                            {"native_exit":7},{"files":{"../outside":{}}},{"files":None}):
                manifests.append(encode(dict(json.loads(base["manifest"]),**changes)))
            contexts = [base["files"]["context.json"]]
            for changes in ({"run_id":2},{"run_attempt":2},{"job_id":3},{"commit":"0"*40},
                            {"tree":"0"*40},{"workflow_blob":"0"*40},{"recipe_sha256":"0"*64},
                            {"registry":{"alpha":"FOREIGN"}},{"exit_code":0}):
                contexts.append(encode(dict(context,**changes)))
            traces = [trace,trace.replace(b"not ok 1",b"ok 1"),trace[:-10],
                      trace.replace(b"# tests 2\n",b""),trace+b"forged tail\n",
                      trace.replace(b"# fail 1",b"# fail 0"),trace.replace(b"1..2\n",b"not ok 1 - duplicate\n1..2\n"),
                      b"\xff"+trace,trace.replace(b"TAP version 13\n",b""),b""]
            markers = [base["ready"]]+[b" "*n for n in range(1,10)]
            cases = 0
            for a,b,c,d in itertools.product(range(10), repeat=4):
                if a == b == c == d == 0:
                    continue
                changed = dict(base, manifest=manifests[a],
                               ready=sha(manifests[a]).encode() if b == 0 else markers[b],
                               files={"context.json": contexts[c], "native.tap": traces[d]})
                with self.assertRaises(ValueError):
                    _validate_bound_capture(changed)
                cases += 1
            changed = packet({"context.json": encode(context), "native.tap": trace.replace(b"alpha", b"other")})
            with self.assertRaises(ValueError):
                _validate_bound_capture(dict(changed, pins=base["pins"]))
            self.assertEqual(cases + 1, 10000)
            # Reissued pins are a new declaration, not authentication.
            partial = observe_workflow(repo, "HEAD", changed, None)
            self.assertFalse(partial["complete_bound_observation"])
            self.assertEqual(partial["observer"], "NOT_ATTESTED")
            self.assertEqual(partial["continuation"]["next_action"], "REVIEW_OBSERVED_FAILURES")
            for bad in (trace.rstrip(b"\n"), trace.replace(b"# suites 0", b"# suites 1"),
                        trace.replace(b"TAP version 13\n", b""), trace+b"trailing\n"):
                candidate = packet({"context.json": encode(context), "native.tap": bad})
                self.assertFalse(observe_workflow(repo,"HEAD",candidate,None)["complete_bound_observation"])
            # Physical results are the producer's report, not a local execution.
            pc = {k: context[k] for k in ("commit","tree","workflow","workflow_blob","run_id",
                                          "run_attempt","job_id","recipe_sha256")}
            pc.update(schema="cora-physical-expectation/1", available=2, expected_ids=["M1"],
                      exit_code=0)
            pr = dict(schema="ikant-local-physical-mutation/1", available=2, expected=1,
                      counts={"KILLED":1}, mutants=[dict(id="M1",outcome="KILLED",matched=1,failed=1)])
            files = dict(base["files"], **{"physical-context.json":encode(pc),"physical.json":encode(pr)})
            physical = observe_workflow(repo,"HEAD",packet(files),None)["physical"]
            self.assertEqual(physical["state"],"ALL_SELECTED_KILLED_REPORTED")
            self.assertEqual(physical["available_declared"],2)
            self.assertEqual(physical["selected_expected"],1)
            bad = dict(pr, expected=2)
            physical = observe_workflow(repo,"HEAD",packet(dict(files, **{"physical.json":encode(bad)})),None)["physical"]
            self.assertEqual(physical["state"],"INCOMPLETE_OR_CONTRADICTED")
            for outcome, state in (("SURVIVED","SURVIVOR_REPORTED"),
                    ("INVALID_BASELINE_ORACLE","INVALID_BASELINE_REPORTED"),
                    ("TIMEOUT","INCONCLUSIVE_REPORTED")):
                variant = dict(pr,counts={outcome:1},mutants=[dict(id="M1",outcome=outcome)])
                pair = dict(files, **{"physical.json":encode(variant),
                                      "physical-context.json":encode(dict(pc,exit_code=1))})
                physical = observe_workflow(repo,"HEAD",packet(pair),None)["physical"]
                self.assertEqual(physical["state"],state)
                self.assertEqual(physical["approved_outcomes"],{"M1":outcome})
            with self.assertRaises(ValueError):
                observe_workflow(repo,"HEAD",packet(dict(files, **{"physical-context.json":encode(dict(pc,run_id=9))})),None)
            capture = root / "capture"
            capture.mkdir()
            for name, value in base["files"].items():
                (capture/name).write_bytes(value)
            (capture/"manifest.json").write_bytes(base["manifest"])
            (capture/"READY").write_bytes(base["ready"])
            pins = root/"pins.json"
            pins.write_bytes(encode(base["pins"]))
            self.assertEqual(read_observation_inputs(pins,capture),(base,None))
            # Read the contract exactly once, including schema selection.
            import os
            from unittest.mock import patch
            from types import SimpleNamespace
            import cora.workflow_rationalization as owner
            with patch.object(owner, "_capture_bytes", wraps=owner._capture_bytes) as opened:
                self.assertEqual(read_observation_inputs(pins,capture),(base,None))
                self.assertEqual(sum(call.args[0] == pins for call in opened.call_args_list),1)
            original_open = Path.open
            def reject_second_route(path, *args, **kwargs):
                if path == pins:
                    raise AssertionError("contract was read through the old path route")
                return original_open(path, *args, **kwargs)
            with patch.object(Path, "open", reject_second_route):
                self.assertEqual(read_observation_inputs(pins,capture),(base,None))
            alias = root/"alias.json"
            alias.symlink_to(pins)
            with self.assertRaises((ValueError,OSError)):
                read_observation_inputs(alias,capture)
            fifo = root/"fifo"
            os.mkfifo(fifo)
            with self.assertRaises((ValueError,OSError)):
                read_observation_inputs(fifo,capture)
            stat = pins.stat()
            changed = SimpleNamespace(st_dev=stat.st_dev,st_ino=stat.st_ino,
                                      st_size=stat.st_size,st_mode=stat.st_mode,
                                      st_mtime_ns=stat.st_mtime_ns+1,st_ctime_ns=stat.st_ctime_ns)
            with patch("os.fstat",side_effect=[stat,changed]), self.assertRaisesRegex(ValueError,"changed"):
                owner._capture_bytes(pins,owner.OBSERVATION_LIMIT)
            (capture/"extra").write_bytes(b"x")
            with self.assertRaises(ValueError):
                read_observation_inputs(pins,capture)
            (capture/"extra").unlink()
            (capture/"native.tap").unlink()
            (capture/"native.tap").symlink_to(pins)
            with self.assertRaises((ValueError,OSError)):
                read_observation_inputs(pins,capture)


if __name__ == "__main__":
    unittest.main()
