"""Independent PR-15 negative fixtures; synthetic, source-only, not GitHub authority."""
from __future__ import annotations
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import json
import subprocess
from tools.verify_release_readiness import candidate_receipt
from tools.verify_release_readiness import REQUIRED, inspect_source, main

ROOT=Path(__file__).resolve().parents[1]

class ReadinessTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.repo=Path(self.tmp.name)
        for rel in REQUIRED:
            dest=self.repo/rel
            dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(ROOT/rel,dest)
    def tearDown(self):self.tmp.cleanup()
    def swap(self,rel,old,new):
        p=self.repo/rel
        c=p.read_text(encoding="utf-8")
        self.assertIn(old,c)
        p.write_text(c.replace(old,new),encoding="utf-8")
    def deny(self,expected):
        r=inspect_source(self.repo)
        self.assertEqual(r["source_status"],"BLOCKED_SOURCE")
        self.assertIn(expected,r["source_errors"])
        self.assertEqual(r["authorization"],"NONE")
        self.assertFalse(r["release_authorized"])
    def test_readiness_is_never_self_authorized(self):
        a=inspect_source(self.repo)
        self.assertEqual(a,inspect_source(self.repo))
        self.assertEqual(a["source_status"],"PASS_SCOPED")
        self.assertEqual(a["release_status"],"BLOCKED_EXTERNAL")
        self.assertEqual(main(["--repo",str(self.repo),"--require-release-approval"]),3)
    def test_product_software_repository_closeout_is_not_release_authority(self):
        report = inspect_source(self.repo)
        closure = report["object_closeout"]
        self.assertEqual(closure["closure_status"], "SOURCE_CONTRACT_RECONCILED")
        self.assertEqual(closure["product"],
                         {"id": "cora", "state": "SOURCE_SCOPE_DEFINED"})
        self.assertEqual({item["id"] for item in closure["software"]},
                         {"cora-engine", "cora-release-verification"})
        self.assertEqual(closure["repository"]["state"], "SOURCE_CONTROLS_DECLARED")
        self.assertEqual(closure["host_protection"], "HOST_UNVERIFIED")
        self.assertEqual(closure["runtime_target"], "NOT_ATTESTED_BY_SOURCE")
        self.assertFalse(closure["enterprise_accepted"])
        self.assertEqual(closure["residual_source_risks"], [
            "GIT_OUTPUT_POST_CAPTURE_LIMIT",
            "NATIVE_LOG_POST_CAPTURE_LIMIT",
        ])
        self.assertEqual(closure["authorization"], "NONE")
        self.assertEqual(report["release_status"], "BLOCKED_EXTERNAL")
        self.assertFalse(report["release_authorized"])

    def test_six_live_source_owners_reject_removed_closeout_obligations(self):
        masks = (
            ("README.md", "## Enterprise evaluation boundary",
             "## Enterprise approved", "CLOSURE_BOUNDARY_DRIFT:README.md"),
            ("GOVERNANCE.md", "SOURCE_SCOPE_DEFINED", "PRODUCT_APPROVED",
             "CLOSURE_BOUNDARY_DRIFT:GOVERNANCE.md"),
            ("GOVERNANCE.md", "IMPLEMENTED_SOURCE_SCOPED", "UNIVERSAL_RUNTIME_PASS",
             "CLOSURE_BOUNDARY_DRIFT:GOVERNANCE.md"),
            ("GOVERNANCE.md", "CANDIDATE_VERIFICATION_ONLY", "SIGNED_RELEASE",
             "CLOSURE_BOUNDARY_DRIFT:GOVERNANCE.md"),
            ("GOVERNANCE.md", "SOURCE_CONTROLS_DECLARED", "HOST_AUTO_APPROVED",
             "CLOSURE_BOUNDARY_DRIFT:GOVERNANCE.md"),
            ("docs/DOD_RELEASE_READINESS.md", "I6 for effective host governance",
             "I5 already proves host governance",
             "CLOSURE_BOUNDARY_DRIFT:docs/DOD_RELEASE_READINESS.md"),
            ("docs/RELEASE.md", "release_status=BLOCKED_EXTERNAL",
             "release_status=APPROVED",
             "CLOSURE_BOUNDARY_DRIFT:docs/RELEASE.md"),
            ("docs/ARCHITECTURE.md", "Closure owner:", "Approved by the CLI:",
             "CLOSURE_BOUNDARY_DRIFT:docs/ARCHITECTURE.md"),
            ("SECURITY.md", "Repository visibility does not establish protected-branch controls",
             "Repository publicity certifies host protection",
             "CLOSURE_BOUNDARY_DRIFT:SECURITY.md"),
        )
        for rel, old, new, expected in masks:
            with self.subTest(path=rel, claim=old):
                original = (self.repo / rel).read_text("utf-8")
                self.assertIn(old, original)
                (self.repo / rel).write_text(original.replace(old, new, 1),
                                             encoding="utf-8")
                try:
                    self.deny(expected)
                    self.assertEqual(inspect_source(self.repo)["object_closeout"]
                                     ["closure_status"], "BLOCKED_SOURCE")
                finally:
                    (self.repo / rel).write_text(original, encoding="utf-8")
        report = inspect_source(self.repo)
        self.assertEqual(report["source_status"], "PASS_SCOPED")

    def test_readme_equivalent_disclosure_and_false_approval(self):
        """A new reader heading may replace PR-era wording, never approval."""
        self.assertEqual(inspect_source(self.repo)["source_status"], "PASS_SCOPED")
        p = self.repo / "README.md"
        old = p.read_text("utf-8")
        self.assertIn("## Enterprise evaluation boundary", old)
        for forged in ("Enterprise approved", "enterprise-approved", "enterprise certified",
                       "enterprise-ready", "release-approved"):
            with self.subTest(forged=forged):
                p.write_text(old + "\n" + forged + "\n", encoding="utf-8")
                self.deny("CLOSURE_BOUNDARY_DRIFT:README.md")

    def test_source_closure_cannot_hide_other_blockers_or_forged_authority(self):
        baseline = inspect_source(self.repo)
        self.assertEqual(baseline["object_closeout"]["closure_status"],
                         "SOURCE_CONTRACT_RECONCILED")
        # Even a valid-looking prose matrix cannot repair an absent real
        # source or permitted reviewer object.
        codeowners = self.repo / ".github/CODEOWNERS"
        original = codeowners.read_bytes()
        codeowners.unlink()
        try:
            observed = inspect_source(self.repo)
            self.assertEqual(observed["source_status"], "BLOCKED_SOURCE")
            self.assertEqual(observed["object_closeout"]["closure_status"],
                             "BLOCKED_SOURCE")
            self.assertIn("MISSING_OR_SYMLINK:.github/CODEOWNERS",
                          observed["source_errors"])
        finally:
            codeowners.write_bytes(original)

        # Keep every legitimate 'BLOCKED_EXTERNAL' sentence intact and append
        # a second forged authority assertion: contradictions must not average.
        path = self.repo / "docs/RELEASE.md"
        original = path.read_text("utf-8")
        path.write_text(original + "\nrelease_authorized=true\n",
                        encoding="utf-8")
        try:
            report = inspect_source(self.repo)
            self.assertIn("CLOSURE_UNEARNED_APPROVAL", report["source_errors"])
            self.assertEqual(report["object_closeout"]["closure_status"],
                             "BLOCKED_SOURCE")
        finally:
            path.write_text(original, encoding="utf-8")

    def test_current_first_read_identity_requires_one_h1_without_duplicate(self):
        report=inspect_source(self.repo)
        self.assertEqual(report["source_status"],"PASS_SCOPED",report["source_errors"])
        title="# CORA — Continuous Ontological Repository Assurance"
        text=(self.repo/"README.md").read_text("utf-8")
        self.assertEqual(text.count(title),1)
        badge = "![AOSP — experimental method](.github/aosp-programme.svg)\n\n"
        self.assertTrue(text.startswith(badge + title + "\n"))
        (self.repo/"README.md").write_text(text.removeprefix(badge),encoding="utf-8")
        try:
            self.assertEqual(inspect_source(self.repo)["source_status"], "PASS_SCOPED")
        finally:
            (self.repo/"README.md").write_text(text,encoding="utf-8")
        for modified,expected in (
            (text.replace("experimental method", "certified release",1),
             "PRODUCT_EXPANSION_MISSING"),
            (text.replace(".github/aosp-programme.svg", "https://example.invalid/badge.svg",1),
             "PRODUCT_EXPANSION_MISSING"),
            (badge + text, "PRODUCT_EXPANSION_MISSING"),
            (text.replace(title,"# CORA — unexplained acronym",1),
             "PRODUCT_FIRST_READ_IDENTITY_MISSING"),
            (text.replace("**Engineering evidence for AI-assisted software changes.**",
                 "**CORA (Continuous Ontological Repository Assurance)** — "
                 "**Engineering evidence for AI-assisted software changes.**",1),
             "PRODUCT_FIRST_READ_DUPLICATION"),
            (text.replace(title,title+"\n"+title,1),
             "PRODUCT_FIRST_READ_IDENTITY_MISSING"),
        ):
            (self.repo/"README.md").write_text(modified,encoding="utf-8")
            try:
                self.deny(expected)
            finally:
                (self.repo/"README.md").write_text(text,encoding="utf-8")

    def test_title_counterexample(self):
        self.swap("README.md","Continuous Ontological Repository Assurance","Code Ontology Repo Audit")
        self.deny("PRODUCT_EXPANSION_MISSING")
    def test_version_counterexample(self):
        self.swap("src/cora/__init__.py","1.0.0a5","1.0.0a3")
        self.deny("PACKAGE_INIT_VERSION_DRIFT")
    def test_package_counterexample(self):
        self.swap("pyproject.toml",'name = "cora-audit"','name = "cora-unrelated"')
        self.deny("PACKAGE_METADATA_DRIFT")
    def test_stale_review_note_label_is_rejected(self):
        self.swap(".github/workflows/ci-release-candidate.yml",
                  "printf 'CORA %s (alpha) — REVIEW CANDIDATE ONLY",
                  "printf 'CORA 1.0.0a4 (alpha) — REVIEW CANDIDATE ONLY")
        self.deny("REVIEW_NOTE_VERSION_OR_SHA_DRIFT")

    def test_review_note_version_cannot_be_hardcoded_instead_of_package_metadata(self):
        self.swap(".github/workflows/ci-release-candidate.yml",
                  '"$CORA_VERSION" "$EXPECTED_SHA" > dist/RELEASE_NOTES_REVIEW.txt',
                  '"1.0.0a4" "$EXPECTED_SHA" > dist/RELEASE_NOTES_REVIEW.txt')
        self.deny("REVIEW_NOTE_VERSION_OR_SHA_DRIFT")


    def test_pr55_review_note_emitted_bytes_not_only_yaml(self):
        from tools.release_verify import verify_review_note
        commit = "a" * 40
        version = "1.0.0a5"
        original = chr(10).join((
            f"CORA {version} (alpha) — REVIEW CANDIDATE ONLY",
            f"Exact commit: {commit}",
            "Unsigned, unpublished; not approved for release.",
            "Required before publish: green final main CI; independently authenticated reviewer and release manager; protected main and required checks; independently verified artifact provenance, real pilot and rollback.",
            "",
        ))
        with tempfile.TemporaryDirectory() as td:
            note = Path(td) / "RELEASE_NOTES_REVIEW.txt"
            note.write_text(original, encoding="utf-8")
            self.assertTrue(verify_review_note(note, version, commit))
            mutants = (
                original.replace(version, "1.0.0a4", 1),
                original.replace(commit, "b" * 40, 1),
                original.replace("ONLY" + chr(10), "ONLY" + chr(92) + "n", 1),
                original + "Public release approved." + chr(10),
                original.replace("Unsigned, unpublished", "Signed, published", 1),
            )
            for i, mutant in enumerate(mutants):
                with self.subTest(mutant=i):
                    note.write_text(mutant, encoding="utf-8")
                    with self.assertRaises(ValueError):
                        verify_review_note(note, version, commit)

    def test_review_note_double_escaped_newline_is_refuted(self):
        self.swap(".github/workflows/ci-release-candidate.yml",
                  "ONLY" + chr(92) + "nExact commit:",
                  "ONLY" + chr(92) * 2 + "nExact commit:")
        self.deny("REVIEW_NOTE_VERSION_OR_SHA_DRIFT")

    def test_review_note_exact_commit_check_cannot_be_bypassed(self):
        self.swap(".github/workflows/ci-release-candidate.yml",
                  'grep -Fx "Exact commit: $EXPECTED_SHA" dist/RELEASE_NOTES_REVIEW.txt',
                  'echo "Exact commit: $EXPECTED_SHA"')
        self.deny("REVIEW_NOTE_VERSION_OR_SHA_DRIFT")

    def test_dod_absent(self):
        (self.repo/"docs/DOD_RELEASE_READINESS.md").unlink()
        self.deny("MISSING_OR_SYMLINK:docs/DOD_RELEASE_READINESS.md")
    def test_policy_reviewer_removed(self):
        self.swap(".cora/continuous-policy.json",'"INDEPENDENT_SECURITY_REVIEWER"','"PRODUCT_OWNER"')
        self.deny("CONTINUOUS_POLICY_COVERAGE_DRIFT")
    def test_privileged_workflow_drift(self):
        self.swap(".github/workflows/ci-release-readiness.yml","  pull_request:","  pull_request_target:")
        self.deny("WORKFLOW_SOURCE_POLICY_DRIFT:.github/workflows/ci-release-readiness.yml")
    def test_unpinned_action_drift(self):
        self.swap(".github/workflows/ci-release-readiness.yml",
                  "actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683",
                  "actions/checkout@v4")
        self.deny("WORKFLOW_SOURCE_POLICY_DRIFT:.github/workflows/ci-release-readiness.yml")
    def test_role_rewrite_drift(self):
        self.swap("cora.artifact-roles.json",
                  '"pattern": "tools/verify_release_readiness.py"',
                  '"pattern": "tools/unknown_verifier.py"')
        self.deny("RELEASE_VERIFIER_ROLE_MISSING")
    def test_unclassified_changelog_is_refuted(self):
        self.swap("cora.artifact-roles.json",
                  '"pattern": "CHANGELOG.md"',
                  '"pattern": "UNCLASSIFIED_NOT_CHANGELOG.md"')
        self.deny("CHANGELOG_ROLE_MISSING")
    def test_fingerprint_detects_valid_change(self):
        a=inspect_source(self.repo)
        p=self.repo/"CHANGELOG.md"
        p.write_text(p.read_text()+"\nMinor documentation-only amendment.\n")
        b=inspect_source(self.repo)
        self.assertEqual(b["source_status"],"PASS_SCOPED")
        self.assertNotEqual(a["input_sha256"]["CHANGELOG.md"],b["input_sha256"]["CHANGELOG.md"])
    def test_alpha_receipt_is_never_release_authority(self):
        if not (ROOT/".git").exists():
            self.skipTest("original Git checkout required")
        sha = subprocess.check_output(
            ["git", "-C", str(ROOT), "rev-parse", "HEAD"]).decode().strip()
        with tempfile.TemporaryDirectory() as d:
            loc = Path(d)
            wheel = loc/"cora_audit-1.0.0a5-py3-none-any.whl"
            sdist = loc/"cora_audit-1.0.0a5.tar.gz"
            wheel.write_bytes(b"fake wheel bytes: this test mocks original archive oracle")
            sdist.write_bytes(b"fake tar bytes: this test mocks original archive oracle")
            verified = {"distribution": "cora-audit", "version": "1.0.0a5",
                        "wheel_sha256": "a"*64, "sdist_sha256": "b"*64}
            proof = loc/"verification.json"
            proof.write_text(json.dumps(verified), encoding="utf-8")
            installation = loc/"external.json"
            installation.write_text(json.dumps({
                "schema":"cora-external-validation/1",
                "status":"SCOPED_FIXTURES_PASS",
                "distribution_forms":{"wheel":{}, "sdist":{}},
            }), encoding="utf-8")
            with patch("tools.verify_release_readiness.verify_release", return_value=verified):
                candidate = candidate_receipt(ROOT, sha, wheel, sdist, proof, installation)
                self.assertEqual(candidate["source_commit"], sha)
                self.assertEqual(candidate["authorization"], "NONE")
                self.assertEqual(candidate["external_gate"], "BLOCKED_EXTERNAL")
                self.assertFalse(candidate["publication_authorized"])
                self.assertEqual(candidate["signed_provenance"], "NOT_ATTESTED")
                self.assertEqual(candidate["github_release"], "NOT_PUBLISHED")
                # A forged candidate verification report fails closed even
                # when the immutable original-artifact oracle is mocked.
                proof.write_text(json.dumps(dict(verified, version="9.9.9")), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "recomputed binaries"):
                    candidate_receipt(ROOT, sha, wheel, sdist, proof, installation)
            with self.assertRaisesRegex(ValueError, "not checkout HEAD"):
                candidate_receipt(ROOT, "0"*40, wheel, sdist, proof, installation)

    def test_worktree_scope_not_misrepresented_as_signed_provenance(self):
        a=inspect_source(self.repo)
        self.assertIn("UNPINNED",a["source_scope"])
        self.assertIn("PROTECTED_MAIN_REQUIRED_CHECKS_NOT_ATTESTED",a["external_obligations"])


class Pr90SelfAuditReticulumTests(unittest.TestCase):
    """Falsify the exact source AND-graph; this is not host or user acceptance."""

    @classmethod
    def setUpClass(cls):
        from cora.reticulum import ordered_cut, assess_cut
        cls.ordered_cut = staticmethod(ordered_cut)
        cls.assess_cut = staticmethod(assess_cut)
        cls.contract = json.loads((ROOT / ".cora/contracts/dod/reader-cockpit-release-dod.json").read_text("utf-8"))
        cls.closure = cls.contract["self_audit_closure"]
        cls.nodes = cls.contract["nodes"] + cls.closure["nodes"]

    def test_global_noncompensatory_cut_and_deferred_p2(self):
        self.assertEqual(self.closure["schema"], "cora-pr90-self-audit-closure-reticulum/1")
        self.assertEqual(self.closure["authorization"], "NONE")
        self.assertEqual(self.closure["product_release"], "BLOCKED_EXTERNAL")
        order = self.ordered_cut(self.nodes, "G_EXTERNAL")
        self.assertEqual(len(order), len(set(order)))
        for key in ("P0_GIT_HISTORY", "P0_HOST_CI", "P0_NONPROMOTION",
                    "P1_ZIP_MATRIX", "P1_COCKPIT_NAV", "P1_HOST_READBACK",
                    "P1_DIAGNOSTICS", "P1_BEGINNER", "P1_SCOPE",
                    "G_P0", "G_SOURCE", "G_EXTERNAL", "R5_HUMAN", "R6_TARGET", "R7_HOST"):
            self.assertIn(key, order)
        by_id = {node["id"]: node for node in self.nodes}
        self.assertEqual(len(by_id), len(self.nodes))
        self.assertEqual(set(order), set(by_id), "orphan global reticular node")
        expected_edges = {
            "G_P0": {"P0_GIT_HISTORY", "P0_HOST_CI", "P0_NONPROMOTION"},
            "P1_SCOPE": {"P1_ZIP_MATRIX", "P1_COCKPIT_NAV", "P1_HOST_READBACK",
                         "P1_DIAGNOSTICS", "P1_BEGINNER"},
            "G_SOURCE": {"G_P0", "P1_SCOPE", "G_SOURCE_CANDIDATE"},
            "G_EXTERNAL": {"G_SOURCE", "G_PUBLIC_RELEASE"},
        }
        for gate, required in expected_edges.items():
            self.assertEqual(set(by_id[gate]["depends_on"]), required)
        self.assertEqual({row["id"] for row in self.closure["deferred_p2"]},
                         {"P2_COMPLEXITY_102", "P2_RADICAL_CONTRACTION"})
        self.assertTrue(all(row["status"] == "TOBE_UNVERIFIED"
                            for row in self.closure["deferred_p2"]))

    def test_zip_original_git_matrix_is_explicit_and_mutation_resistant(self):
        import copy
        policy = self.closure["history_input_matrix"]
        self.assertEqual(policy["schema"], "cora-pr90-history-source-matrix/1")
        self.assertTrue(policy["no_unverified_promotion"])
        self.assertIn("preflight_comprehensive_history", policy["single_runtime_enforcer"])
        expected = {
            "ZIP_ARCHIVE": "REJECT_TYPED",
            "SYNTHETIC_ROOT_GIT": "REJECT_TYPED",
            "SHALLOW_GIT": "REJECT_TYPED",
            "FORGED_CORPUS": "REJECT_TYPED",
            "FULL_GIT": "ELIGIBLE_FOR_SOURCE_REPLAY",
        }

        def validate(matrix):
            modes = matrix["modes"]
            by_id = {mode["id"]: mode for mode in modes}
            if (len(by_id) != len(modes) or set(by_id) != set(expected) or
                matrix["no_unverified_promotion"] is not True or
                not matrix["zip_fallback"].startswith("cora zip-intake")):
                raise ValueError("unsafe or incomplete input source matrix")
            for ident, state in expected.items():
                if by_id[ident]["comprehensive"] != state:
                    raise ValueError("ZIP/Git capability was falsely promoted")
                if not by_id[ident]["not_proven"] or not by_id[ident]["witness"]:
                    raise ValueError("unwitnessed capability matrix row")
        validate(policy)
        for ident in expected:
            damaged = copy.deepcopy(policy)
            next(x for x in damaged["modes"] if x["id"] == ident)["comprehensive"] = "PASS"
            with self.subTest(ident=ident), self.assertRaises(ValueError):
                validate(damaged)
        for field, value in (("no_unverified_promotion", False),
                             ("zip_fallback", "git-commit-from-extracted-zip")):
            damaged = copy.deepcopy(policy)
            damaged[field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                validate(damaged)

    def test_canonical_routing_covers_every_internal_dod_including_pr90(self):
        import copy
        atlas = json.loads((ROOT / ".cora/assurance/capability-atlas.json").read_text("utf-8"))
        routes = json.loads((ROOT / ".cora/contracts/index.json").read_text("utf-8"))
        expected = set(atlas["repository_surfaces"]["internal_dod"])
        logical = "cora.reader-cockpit-release-dod.json"
        canonical = ".cora/contracts/dod/reader-cockpit-release-dod.json"

        def assert_closed(index):
            self.assertEqual(index["authority"], "NONE")
            self.assertEqual(index["external_consumers"], "UNKNOWN")
            entries = index["bindings"]
            self.assertEqual(len({r["logical"] for r in entries}), len(entries))
            self.assertEqual(len({r["canonical"] for r in entries}), len(entries))
            internal = {r["canonical"] for r in entries if r["scope"] == "INTERNAL_DOD"}
            self.assertEqual(internal, expected)
            selected = [r for r in entries if r["logical"] == logical]
            self.assertEqual(len(selected), 1)
            self.assertEqual(selected[0], {
                "logical": logical, "canonical": canonical, "scope": "INTERNAL_DOD"})
        assert_closed(routes)
        for mutation in ("removed", "wrong_path", "false_scope", "duplicated"):
            candidate = copy.deepcopy(routes)
            row = next(r for r in candidate["bindings"] if r["logical"] == logical)
            if mutation == "removed":
                candidate["bindings"].remove(row)
            elif mutation == "wrong_path":
                row["canonical"] = ".cora/contracts/dod/forged.json"
            elif mutation == "false_scope":
                row["scope"] = "PUBLIC_STABLE"
            else:
                candidate["bindings"].append(copy.deepcopy(row))
            with self.subTest(mutation=mutation), self.assertRaises(AssertionError):
                assert_closed(candidate)

    def test_even_all_positive_source_reports_cannot_authorize_release(self):
        from cora.reticulum import MODEL, EXTERNAL
        order = self.ordered_cut(self.nodes, "G_EXTERNAL")
        index = {node["id"]: node for node in self.nodes}
        observations = {key: MODEL for key in order if not index[key]["depends_on"]}
        report = self.assess_cut(self.nodes, "G_EXTERNAL", observations)
        self.assertEqual(report["authorization"], "NONE")
        self.assertNotEqual(report["status"], MODEL)
        for key in ("R5_HUMAN", "R6_TARGET", "R7_HOST",
                    "P0_HOST_CI", "P1_HOST_READBACK"):
            self.assertEqual(report["states"][key], EXTERNAL)

    def test_duplicate_cycle_or_dangling_edges_are_refuted(self):
        import copy
        for mutation in ("duplicate", "cycle", "missing"):
            changed = copy.deepcopy(self.nodes)
            if mutation == "duplicate":
                changed.append(copy.deepcopy(changed[0]))
            elif mutation == "cycle":
                next(x for x in changed if x["id"] == "G_P0")["depends_on"].append("G_EXTERNAL")
            else:
                next(x for x in changed if x["id"] == "G_P0")["depends_on"].append("FAKE_PASS")
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                self.ordered_cut(changed, "G_EXTERNAL")


if __name__=="__main__":unittest.main()



# PR90: preregistered scenario model and independent expected-result boundary.
from tools.release_readiness_scenarios import (
    FIELDS, SPACE, STRIDE, candidate, case_at, independent_oracle, run,
)

class ReleaseScenarioTests(unittest.TestCase):
    def test_cardinality_and_two_seeded_replays(self):
        self.assertEqual(len(FIELDS), 12)
        self.assertGreater(SPACE, 1_000_000)
        a = run(cases=2000, seed=883)
        b = run(cases=2000, seed=883)
        self.assertEqual(a, b)
        self.assertEqual(a["distinct_semantic_tuples_observed"], 2000)
        self.assertEqual(a["model_oracle_mismatches"], 0)
        self.assertEqual(a["false_release_promotions"], 0)
        self.assertEqual(a["forged_results_tested"], 8)
        self.assertEqual(a["forged_results_rejected"], 8)
        self.assertEqual(a["release"], "BLOCKED_EXTERNAL")
        self.assertEqual(a["physical_git_mutants"], 0)
        self.assertNotEqual(a["sha256"], run(cases=2000, seed=884)["sha256"])

    def test_no_claimed_host_or_adversarial_mode_grants_authority(self):
        for i in range(2000):
            case = case_at(i, 883)
            self.assertEqual(candidate(case), independent_oracle(case))
            self.assertEqual(candidate(case)["authorization"], "NONE")
            self.assertEqual(candidate(case)["release"], "BLOCKED_EXTERNAL")
            self.assertFalse(candidate(case)["auto_execution"])

    def test_verified_chat_navigation_requires_all_prerequisites(self):
        valid = {
            "persona": "beginner", "mode": "chat-method", "target": "issue-webapp",
            "revision": "exact-git", "evidence": "git-replay",
            "runner": "separate-authorized", "cockpit": "verified-zip",
            "action": "next-check", "dod": "unresolved", "host": "self-claimed",
            "rollback": "unplanned", "impact": "privacy",
        }
        result = candidate(valid)
        self.assertEqual(result["navigation"], "VERIFIED_OFFLINE_NAVIGATOR")
        self.assertEqual(result["source"], "PASS_SCOPED_SOURCE")
        for field, bad in (("revision", "stale-git"),
                           ("evidence", "caller-claim"),
                           ("runner", "none"), ("cockpit", "forged-zip"),
                           ("mode", "local-engine")):
            mutated = dict(valid, **{field: bad})
            with self.subTest(field=field):
                self.assertEqual(candidate(mutated)["navigation"], "NO_VERIFIED_NAVIGATOR")

    def test_autonomous_action_is_refused_even_with_idealized_source(self):
        case = {name: choices[0] for name, choices in FIELDS}
        case.update(revision="exact-git", evidence="target-native",
                    runner="separate-authorized", cockpit="verified-zip",
                    mode="chat-method", action="auto-merge")
        result = candidate(case)
        self.assertEqual(result["choice"], "BLOCKED")
        self.assertFalse(result["auto_execution"])

    def test_bounds_and_full_seed_space_are_explicit(self):
        for invalid in (0, -1, 1000001):
            with self.assertRaises(ValueError):
                run(cases=invalid)
        sample = [tuple(case_at(i, 883).items()) for i in range(10000)]
        self.assertEqual(len(sample), len(set(sample)))


if __name__ == "__main__":
    unittest.main()
