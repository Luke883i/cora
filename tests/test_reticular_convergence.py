"""PR-20: independent Git fixtures, retrograde controls and bounded adversaries."""
from __future__ import annotations

import copy
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from cora.agent_assurance import load_contract, backward_plan
from cora.gold_assurance import (
    load_gold_contract, retrograde_gold, load_convergence_contract, convergent_plan,
    SOURCE_LEAVES, EXTERNAL_LEAVES,
)
from cora.gold_saturation import saturate_convergence
from cora.reticulum import ordered_cut, assess_cut, invalidated_witnesses, MODEL
from cora.continuous import evaluate_contextual, verify_contextual_gate
from cora.cli import main

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / ".cora/contracts/dod/convergence-dod.json"


def git(path: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(path), *args], check=True,
                          capture_output=True, text=True).stdout.strip()


def fixture(where: Path, *, ambiguous: bool = False, ontology: bool = True,
            workflow: bool = False) -> tuple[Path, str, str]:
    where.mkdir(parents=True)
    git(where, "init", "-q")
    git(where, "config", "user.name", "Reticular Fixture")
    git(where, "config", "user.email", "fixture@example.invalid")
    (where / "src/pkg").mkdir(parents=True)
    (where / "src/pkg/__init__.py").write_text("", encoding="utf-8")
    (where / "src/pkg/a.py").write_text("def answer():\n    return 1\n", encoding="utf-8")
    (where / "src/pkg/b.py").write_text("import pkg.a\nx = pkg.a.answer()\n", encoding="utf-8")
    (where / ".cora").mkdir()
    policy = {
        "schema": "cora-continuous-policy/1", "version": 1,
        "max_changed_paths": 256, "high_risk_prefixes": [".github/workflows"],
        "high_risk_paths": ["src/pkg/a.py"],
        "required_human_roles": ["MAINTAINER", "INDEPENDENT_SECURITY_REVIEWER"],
        "review_processes": ["source", "architecture", "verification"],
    }
    (where / ".cora/continuous-policy.json").write_text(json.dumps(policy), encoding="utf-8")
    if ontology:
        products = [{"id": "demo", "roots": ["src/pkg"],
                     "entrypoints": ["src/pkg/b.py"]}]
        if ambiguous:
            products.append({"id": "demo-overlap", "roots": ["src/pkg"],
                             "entrypoints": ["src/pkg/b.py"]})
        ontology_data = {"schema": "cora-ontology/1",
                         "products": products,
                         "software": [{"id": "demo-engine", "roots": ["src/pkg"],
                                       "product_ids": ["demo"]}]}
        (where / "cora.ontology.json").write_text(
            json.dumps(ontology_data), encoding="utf-8")
    git(where, "add", ".")
    git(where, "commit", "-qm", "baseline with trusted continuous policy")
    base = git(where, "rev-parse", "HEAD")
    (where / "src/pkg/a.py").write_text("def answer():\n    return 2\n", encoding="utf-8")
    if workflow:
        (where / ".github/workflows").mkdir(parents=True)
        (where / ".github/workflows/writer.yml").write_text(
            "name: publish\npermissions:\n  contents: write\njobs:\n  publish:\n"
            "    runs-on: ubuntu-latest\n    steps:\n      - run: git push\n", encoding="utf-8")
    git(where, "add", ".")
    git(where, "commit", "-qm", "material behavior delta")
    return where, base, git(where, "rev-parse", "HEAD")


class ConvergenceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.profile = load_convergence_contract(CONTRACT)

    def test_one_canonical_kernel_preserves_both_legacy_profiles(self):
        a = load_contract(ROOT / ".cora/contracts/dod/agent-dod.json")
        g = load_gold_contract(ROOT / ".cora/contracts/dod/gold-assurance.json")
        self.assertEqual(len(backward_plan(a)["local_cut"]), 18)
        self.assertEqual(len(retrograde_gold(g)["local_cut"]), 12)
        self.assertEqual(len(backward_plan(a, goal="G_GOVERNED_AGENT")["local_cut"]), 24)
        self.assertEqual(len(retrograde_gold(g, "G_GOLD_GOVERNED")["local_cut"]), 16)
        self.assertEqual(ordered_cut(a["nodes"], "G_SOURCE_AGENT"),
                         backward_plan(a)["prerequisites_in_topological_order"])
        self.assertEqual(ordered_cut(g["nodes"], "G_GOLD_SOURCE"),
                         retrograde_gold(g)["nodes"])

    def test_complete_reticulum_noncompensatory_and_external(self):
        source = convergent_plan(self.profile, "G_SOURCE_CONVERGENCE")
        full = convergent_plan(self.profile, "G_R1_R4_COMPLETE")
        governed = convergent_plan(self.profile, "G_GOVERNED")
        self.assertEqual(len(source["source_locals"]), 10)
        self.assertEqual(len(source["external_locals"]), 0)
        self.assertEqual(len(full["external_locals"]), 9)
        self.assertEqual(len(governed["external_locals"]), 10)
        self.assertEqual(len(governed["prerequisites"]), 28)
        source_claims = {x: MODEL for x in SOURCE_LEAVES}
        full_claims = {x: MODEL for x in SOURCE_LEAVES + EXTERNAL_LEAVES
                       if x != "E_REVIEW"}
        s = assess_cut(self.profile["nodes"], "G_SOURCE_CONVERGENCE",
                       source_claims)
        f = assess_cut(self.profile["nodes"], "G_R1_R4_COMPLETE", full_claims)
        # Caller-supplied assertions outside the selected reverse cut must
        # not be silently accepted by a more permissive implementation.
        with self.assertRaises(ValueError):
            assess_cut(self.profile["nodes"], "G_R1_R4_COMPLETE",
                       {**full_claims, "E_REVIEW": MODEL})
        self.assertEqual(s["status"], "MODEL_ELIGIBLE_UNATTESTED")
        self.assertEqual(f["status"], "BLOCKED_EXTERNAL")
        self.assertEqual(f["states"]["E_R4_PRIVATE"], "BLOCKED_EXTERNAL")
        self.assertEqual(f["authorization"], "NONE")
        # A source counterexample must be preserved across EXTERNAL global
        # cuts; hiding REFUTED under a generic external debt loses the oracle.
        from cora.reticulum import REFUTED
        refuted = assess_cut(self.profile["nodes"], "G_R1_R4_COMPLETE",
                             {**full_claims, "S06": REFUTED})
        self.assertEqual(refuted["states"]["R2_PHYSICAL"], "REFUTED")
        self.assertEqual(refuted["status"], "REFUTED")
        self.assertEqual(refuted["states"]["E_R2_BEHAVIOR"], "BLOCKED_EXTERNAL")
        self.assertEqual(refuted["authorization"], "NONE")

    def test_mutated_policy_and_edges_are_not_reclassified_as_pass(self):
        with tempfile.TemporaryDirectory() as td:
            file = Path(td) / "policy.json"
            mutations = []
            for i in range(16):
                candidate = copy.deepcopy(self.profile)
                candidate["faults"][i]["kind"] += "-forged"
                mutations.append(candidate)
            for i in range(10):
                candidate = copy.deepcopy(self.profile)
                candidate["nodes"][i]["scope"] = "EXTERNAL"
                mutations.append(candidate)
            for op in (
                lambda x: x["nodes"][-1]["depends_on"].pop(),
                lambda x: x["nodes"][-2].update({"scope": "SOURCE"}),
                lambda x: x["goals"].update({"complete": "G_SOURCE_CONVERGENCE"}),
                lambda x: x["campaign"].update({"executed_target_mutants": 10_000_000}),
                lambda x: x["evidence"].update({"external": "SELF_AUTHORIZED"}),
            ):
                candidate = copy.deepcopy(self.profile)
                op(candidate)
                mutations.append(candidate)
            self.assertEqual(len(mutations), 31)
            for i, candidate in enumerate(mutations):
                file.write_text(json.dumps(candidate), encoding="utf-8")
                with self.subTest(mutant=i), self.assertRaises(ValueError):
                    load_convergence_contract(file)

    def test_cycle_dangling_and_duplicate_fail_closed(self):
        nodes = [{"id": "A", "depends_on": ["B"]},
                 {"id": "B", "depends_on": ["A"]}]
        with self.assertRaises(ValueError):
            ordered_cut(nodes, "A")
        nodes[1]["depends_on"] = ["C"]
        with self.assertRaises(ValueError):
            ordered_cut(nodes, "A")
        nodes[1]["id"] = "A"
        with self.assertRaises(ValueError):
            ordered_cut(nodes, "A")

    def test_precise_path_invalidation_is_not_proof_promotion(self):
        witnesses = [
            {"id": "A", "dependencies": ["src/pkg/a.py"],
             "revision": "a"*40, "scope": "SOURCE"},
            {"id": "B", "dependencies": ["src/pkg/b.py"],
             "revision": "a"*40, "scope": "SOURCE"},
            {"id": "C", "dependencies": ["docs/independent.md"],
             "revision": "a"*40, "scope": "SOURCE"},
            {"id": "EXTERNAL", "dependencies": ["docs/independent.md"],
             "revision": "a"*40, "scope": "EXTERNAL"},
        ]
        report = invalidated_witnesses(witnesses, ["src/pkg/a.py"], source_revision="b"*40)
        self.assertEqual([x["state"] for x in report["witnesses"]],
                         ["INVALIDATED_BY_CHANGED_SOURCE",
                          "NOT_INVALIDATED_REQUIRES_REVALIDATION",
                          "NOT_INVALIDATED_REQUIRES_REVALIDATION",
                          "BLOCKED_EXTERNAL"])
        self.assertEqual(report["authorization"], "NONE")
        forged = copy.deepcopy(witnesses)
        forged[0]["dependencies"] = ["../escape"]
        with self.assertRaises(ValueError):
            invalidated_witnesses(forged, ["src/pkg/a.py"], source_revision="b"*40)

    def test_contextual_git_graph_reverse_import_and_witness_dependencies(self):
        with tempfile.TemporaryDirectory() as td:
            repo, base, head = fixture(Path(td) / "repo", workflow=True)
            manifests = [
                {"id": "A", "dependencies": ["src/pkg/a.py"],
                 "revision": base, "scope": "SOURCE"},
                {"id": "B", "dependencies": ["src/pkg/b.py"],
                 "revision": base, "scope": "SOURCE"},
                {"id": "C", "dependencies": ["docs/independent.md"],
                 "revision": base, "scope": "SOURCE"},
            ]
            r = evaluate_contextual(repo, base, head, contract=self.profile,
                                    witnesses=manifests)
            self.assertEqual(r["schema"], "cora-contextual-devops/1")
            self.assertEqual(r["continuous_gate"]["base_commit"], base)
            self.assertEqual(r["head_commit"], head)
            self.assertIn("src/pkg/b.py", r["candidate_affected_paths"])
            self.assertEqual(r["candidate_affected_paths"],
                             sorted(r["candidate_affected_paths"]))
            owned = next(x for x in r["owner_candidates"] if x["path"] == "src/pkg/a.py")
            self.assertEqual(owned["declared_products"], ["demo"])
            self.assertEqual([x["state"] for x in r["invalidation"]["witnesses"]],
                             ["INVALIDATED_BY_CHANGED_SOURCE",
                              "INVALIDATED_BY_CHANGED_SOURCE",
                              "NOT_INVALIDATED_REQUIRES_REVALIDATION"])
            self.assertTrue(r["workflow_effects"])
            self.assertIn("DECLARED_WRITE_CAPABILITY",
                          r["workflow_effects"][0]["potential_effects"])
            self.assertEqual(r["workflow_effects"][0]["actual_effect"], "NOT_OBSERVED")
            self.assertEqual(r["canonical_lattice"]["complete_dod"], "BLOCKED_EXTERNAL")
            self.assertEqual(r["mutations"], "NOT_EXECUTED")
            self.assertTrue(verify_contextual_gate(repo, r, contract=self.profile,
                                                  witnesses=manifests))
            forged = copy.deepcopy(r)
            forged["invalidation"]["witnesses"][2]["state"] = "PASS"
            with self.assertRaises(ValueError):
                verify_contextual_gate(repo, forged, contract=self.profile,
                                       witnesses=manifests)

    def test_deleted_module_recovers_prechange_consumers(self):
        with tempfile.TemporaryDirectory() as td:
            repo, base, head = fixture(Path(td) / "delete-source")
            git(repo, "rm", "src/pkg/a.py")
            git(repo, "commit", "-qm", "remove imported source module")
            removed_head = git(repo, "rev-parse", "HEAD")
            report = evaluate_contextual(repo, head, removed_head,
                                         contract=self.profile, witnesses=[
                {"id": "consumer", "dependencies": ["src/pkg/b.py"],
                 "revision": head, "scope": "SOURCE"},
                {"id": "independent", "dependencies": ["docs/nothing.md"],
                 "revision": head, "scope": "SOURCE"},
            ])
            self.assertTrue(report["base_candidate_graph_required"])
            self.assertIsNotNone(report["base_candidate_graph_source"])
            self.assertIn("src/pkg/a.py", report["changed_paths"])
            self.assertIn("src/pkg/b.py", report["candidate_affected_paths"])
            self.assertEqual(report["invalidation"]["witnesses"][0]["state"],
                             "INVALIDATED_BY_CHANGED_SOURCE")
            self.assertEqual(report["invalidation"]["witnesses"][1]["state"],
                             "NOT_INVALIDATED_REQUIRES_REVALIDATION")
            self.assertEqual(report["authorization"], "NONE")
            self.assertTrue(verify_contextual_gate(repo, report, contract=self.profile,
                                                  witnesses=[
                {"id": "consumer", "dependencies": ["src/pkg/b.py"],
                 "revision": head, "scope": "SOURCE"},
                {"id": "independent", "dependencies": ["docs/nothing.md"],
                 "revision": head, "scope": "SOURCE"},
            ]))

    def test_owner_collision_and_missing_ontology_never_pass(self):
        with tempfile.TemporaryDirectory() as td:
            repo, base, head = fixture(Path(td) / "overlap", ambiguous=True)
            r = evaluate_contextual(repo, base, head, contract=self.profile)
            self.assertEqual(r["next_action"], "QUALIFY_CONFLICTING_PRODUCT_OWNERS")
            self.assertIn("AMBIGUOUS_DECLARED_OWNER",
                          [x["owner_status"] for x in r["owner_candidates"]])
            absent, before, after = fixture(Path(td) / "unknown", ontology=False)
            rr = evaluate_contextual(absent, before, after, contract=self.profile)
            self.assertEqual(rr["status"], "DEBT_BLOCKED")
            self.assertEqual(rr["next_action"], "SUPPLY_COMMITTED_ONTOLOGY_AND_REPRODUCE_GRAPH")
            self.assertIsNone(rr["candidate_graph_source"])

    def test_lifecycle_pre_postmerge_and_legacy_are_not_reclassified(self):
        with tempfile.TemporaryDirectory() as td:
            repo, base, head = fixture(Path(td) / "repo")
            source = evaluate_contextual(repo, base, head, contract=self.profile)
            post = evaluate_contextual(repo, base, head, phase="postmerge",
                                       contract=self.profile)
            self.assertEqual(source["phase"], "premerge")
            self.assertEqual(post["phase"], "postmerge")
            self.assertEqual(source["continuous_gate"]["phase"], "premerge")
            self.assertEqual(post["continuous_gate"]["phase"], "postmerge")
            self.assertEqual(post["external_approval"], "BLOCKED_EXTERNAL")
            self.assertNotEqual(source["digest"], post["digest"])
            self.assertTrue(verify_contextual_gate(repo, post, contract=self.profile))

    def test_intent_validation_and_base_head_digest_is_stable(self):
        with tempfile.TemporaryDirectory() as td:
            repo, base, head = fixture(Path(td) / "intent")
            intent = "Human requests a reversible behavior delta with a test oracle"
            first = evaluate_contextual(repo, base, head, contract=self.profile,
                                        intent=intent)
            second = evaluate_contextual(repo, base, head, contract=self.profile,
                                         intent=intent)
            self.assertEqual(first["intent_digest"], second["intent_digest"])
            self.assertEqual(first["intent_status"],
                             "CALLER_SUPPLIED_UNVERIFIED_BOUND_TO_BASE_HEAD")
            self.assertTrue(verify_contextual_gate(repo, first,
                                                   contract=self.profile, intent=intent))
            with self.assertRaises(ValueError):
                verify_contextual_gate(repo, first, contract=self.profile,
                                       intent="Different stated outcome, same source")
            with self.assertRaises(ValueError):
                evaluate_contextual(repo, base, head, contract=self.profile,
                                    intent="embedded" + chr(0) + "nul is illegal in intent")
            no_intent = evaluate_contextual(repo, base, head, contract=self.profile)
            self.assertEqual(no_intent["status"], "DEBT_BLOCKED")
            self.assertEqual(no_intent["intent_digest"], None)

    def test_preseeded_model_replay_and_falsified_generator(self):
        r = saturate_convergence(self.profile, sessions=1, cases_per_session=3000)
        self.assertEqual(r, saturate_convergence(self.profile, sessions=1, cases_per_session=3000))
        self.assertEqual(r["status"], "PARTIAL_NOT_10M")
        self.assertEqual(r["receipts"][0]["observed_singles"], 16)
        self.assertEqual(r["receipts"][0]["observed_pairs"], 120)
        self.assertEqual(r["receipts"][0]["normalized_signatures"], 2517)
        self.assertEqual(r["unsafe_promotions"], 0)
        self.assertEqual(r["source_mutants_executed"], 0)
        with patch("cora.gold_saturation.convergence_scenario", return_value=0):
            broken = saturate_convergence(self.profile, sessions=1, cases_per_session=3000)
        self.assertEqual(broken["status"], "REFUTED")
        with patch("cora.gold_saturation.convergence_model",
                   return_value=("MODEL_ELIGIBLE_UNATTESTED", "RELEASE_GO")):
            broken = saturate_convergence(self.profile, sessions=1, cases_per_session=3000)
        self.assertEqual(broken["status"], "REFUTED")

    def test_convergent_cli_with_replay_and_strict_nonpromotion(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out.json"
            self.assertEqual(main(["convergence-plan", "--contract", str(CONTRACT),
                                   "--output", str(out)]), 0)
            plan = json.loads(out.read_text())
            self.assertEqual(len(plan["source_locals"]), 10)
            self.assertEqual(len(plan["external_locals"]), 9)
            self.assertEqual(main(["stress-convergence", "--contract", str(CONTRACT),
                                   "--sessions", "1", "--cases-per-session", "3000",
                                   "--require-full", "--output", str(out)]), 2)
            self.assertEqual(json.loads(out.read_text())["source_mutants_executed"], 0)
            repo, base, head = fixture(Path(td) / "repo")
            self.assertEqual(main(["dev-premerge", str(repo), "--base", base, "--head", head,
                                   "--contextual", "--convergence-contract", str(CONTRACT),
                                   "--output", str(out)]), 0)
            report = json.loads(out.read_text())
            self.assertEqual(report["authorization"], "NONE")
            self.assertEqual(report["intent_status"], "BLOCKED_MISSING_PER_CHANGE_INTENT")
            self.assertEqual(report["status"], "DEBT_BLOCKED")
            self.assertEqual(main(["verify-contextual-gate", str(out), "--repo", str(repo),
                                   "--convergence-contract", str(CONTRACT)]), 0)
            intent = "Deliver answer=2 preserving independently testable behavior"
            self.assertEqual(main(["dev-premerge", str(repo), "--base", base, "--head", head,
                                   "--contextual", "--intent", intent,
                                   "--convergence-contract", str(CONTRACT),
                                   "--output", str(out)]), 0)
            intent_report = json.loads(out.read_text())
            self.assertEqual(intent_report["intent_status"],
                             "CALLER_SUPPLIED_UNVERIFIED_BOUND_TO_BASE_HEAD")
            self.assertIsNotNone(intent_report["intent_digest"])
            self.assertEqual(main(["verify-contextual-gate", str(out), "--repo", str(repo),
                                   "--intent", intent, "--convergence-contract", str(CONTRACT)]), 0)
            self.assertEqual(main(["verify-contextual-gate", str(out), "--repo", str(repo),
                                   "--intent", "Contradictory spoofed intent",
                                   "--convergence-contract", str(CONTRACT)]), 3)
            self.assertEqual(main(["dev-postmerge", str(repo), "--previous", base, "--head", head,
                                   "--contextual", "--convergence-contract", str(CONTRACT),
                                   "--strict", "--output", str(out)]), 2)
            self.assertEqual(json.loads(out.read_text())["external_approval"], "BLOCKED_EXTERNAL")




class ReticularScopeBoundaryTests(unittest.TestCase):
    """H2: unknown scopes and explicitly necessary orphan obligations fail closed.

    Optional partial cuts are preserved because a SOURCE goal may be a valid
    subset of a governed graph. No engine/model receipt can approve EXTERNAL.
    """

    def test_full_depth_reticulum_preserves_postorder_and_nonpromotion(self):
        from cora.reticulum import MAX_NODES, REFUTED, EXTERNAL, affected_cut
        nodes = [{"id": str(i), "depends_on": [str(i-1)] if i else [],
                  "scope": "GLOBAL" if i else "SOURCE"}
                 for i in range(MAX_NODES)]
        goal = str(MAX_NODES-1)
        expected = [str(i) for i in range(MAX_NODES)]
        self.assertEqual(ordered_cut(nodes, goal, require_all_nodes=True), expected)
        result = assess_cut(nodes, goal, {"0": REFUTED}, require_all_nodes=True)
        self.assertEqual(result["status"], REFUTED)
        self.assertEqual(result["next_unresolved"], "0")
        self.assertEqual(result["authorization"], "NONE")
        self.assertEqual(affected_cut(nodes, goal, [goal])["review_leaves"], ["0"])
        nodes[0]["scope"] = "EXTERNAL"
        result = assess_cut(nodes, goal, {"0": MODEL}, require_all_nodes=True)
        self.assertEqual(result["states"]["0"], EXTERNAL)
        self.assertNotEqual(result["status"], MODEL)
        nodes[0]["depends_on"] = [goal]
        with self.assertRaisesRegex(ValueError, "reticular dependency cycle"):
            ordered_cut(nodes, goal)
        nodes[0]["depends_on"] = ["missing"]
        with self.assertRaisesRegex(ValueError, "dangling reticular dependency"):
            ordered_cut(nodes, goal)

    def test_ordered_diamond_preserves_legacy_receipt_order(self):
        nodes = [{"id": "A", "depends_on": ["C", "B"]},
                 {"id": "B", "depends_on": ["D"]},
                 {"id": "C", "depends_on": ["D"]},
                 {"id": "D", "depends_on": []}]
        self.assertEqual(ordered_cut(nodes, "A"), ["D", "C", "B", "A"])
        self.assertEqual(ordered_cut(nodes, "A", require_all_nodes=True),
                         ["D", "C", "B", "A"])
        self.assertEqual(assess_cut(nodes, "A", {})["next_unresolved"], "D")

    def test_reticular_declared_bound_and_duplicate_prerequisites(self):
        # Hard contract, not self-derived from the mutable implementation limit.
        nodes = [{"id": str(i), "depends_on": []} for i in range(1025)]
        with self.assertRaisesRegex(ValueError, "bounded reticular nodes required"):
            ordered_cut(nodes, "0")
        duplicate = [{"id": "G", "depends_on": ["A", "A"]},
                     {"id": "A", "depends_on": []}]
        with self.assertRaisesRegex(ValueError, "duplicate/invalid prerequisite"):
            ordered_cut(duplicate, "G")

    def test_first_unresolved_is_not_last_unresolved(self):
        nodes = [{"id": "G", "depends_on": ["A", "B"]},
                 {"id": "A", "depends_on": []},
                 {"id": "B", "depends_on": []}]
        result = assess_cut(nodes, "G", {})
        self.assertEqual(result["blocked_leaves"], ["A", "B"])
        self.assertEqual(result["next_unresolved"], "A")
        self.assertEqual(assess_cut(nodes, "G", {"A": MODEL})["next_unresolved"], "B")

    def test_invalidation_rejects_unknown_witness_scope(self):
        row = {"id": "A", "dependencies": ["src/pkg/a.py"],
               "revision": "a" * 40, "scope": "FORGED"}
        with self.assertRaisesRegex(ValueError, "unsafe or duplicated witness dependency"):
            invalidated_witnesses([row], [], source_revision="b" * 40)
        row["scope"] = "SOURCE"
        self.assertEqual(invalidated_witnesses([row], [], source_revision="b" * 40)
                         ["witnesses"][0]["state"], "NOT_INVALIDATED_REQUIRES_REVALIDATION")

    def test_misspelled_external_scope_is_not_model_eligible(self):
        nodes = [
            {"id": "SOURCE_CHECK", "depends_on": [], "scope": "SOURCE"},
            {"id": "HUMAN_APPROVAL", "depends_on": [], "scope": "EXTERANL"},
            {"id": "PRODUCT_GOAL", "depends_on": ["SOURCE_CHECK", "HUMAN_APPROVAL"], "scope": "GLOBAL"},
        ]
        with self.assertRaisesRegex(ValueError, "unknown reticular scope"):
            ordered_cut(nodes, "PRODUCT_GOAL")
        with self.assertRaisesRegex(ValueError, "unknown reticular scope"):
            assess_cut(nodes, "PRODUCT_GOAL", {"SOURCE_CHECK": MODEL})

    def test_necessary_unreachable_external_obligation_is_refused(self):
        nodes = [
            {"id": "SOURCE_GOAL", "depends_on": [], "scope": "SOURCE"},
            {"id": "REVIEW_REQUIRED", "depends_on": [], "scope": "EXTERNAL"},
        ]
        self.assertEqual(ordered_cut(nodes, "SOURCE_GOAL"), ["SOURCE_GOAL"])
        with self.assertRaisesRegex(ValueError, "unreachable required reticular node"):
            ordered_cut(nodes, "SOURCE_GOAL", require_all_nodes=True)
        with self.assertRaisesRegex(ValueError, "unreachable required reticular node"):
            assess_cut(nodes, "SOURCE_GOAL", {"SOURCE_GOAL": MODEL}, require_all_nodes=True)

    def test_physical_scope_guard_lesion_is_killed(self):
        import os
        import shutil
        import sys
        original=(ROOT/'src/cora/reticulum.py').read_text('utf-8')
        anchor='or node["scope"] not in NODE_SCOPES'
        self.assertEqual(original.count(anchor),1)
        with tempfile.TemporaryDirectory() as folder:
            package=Path(folder)/'cora';package.mkdir()
            (package/'__init__.py').write_text('')
            for path in ('audit.py','evidence.py'):
                shutil.copy2(ROOT/'src/cora'/path,package/path)
            (package/'reticulum.py').write_text(original.replace(anchor,'or False',1))
            code=("from cora.reticulum import ordered_cut\n"
                  "nodes=[{'id':'HUMAN','depends_on':[],'scope':'EXTERANL'}]\n"
                  "try: ordered_cut(nodes,'HUMAN')\n"
                  "except ValueError: pass\n"
                  "else: raise AssertionError('physical scope mutant survived')\n")
            proc=subprocess.run([sys.executable,'-c',code],cwd=folder,
                                env={**os.environ,'PYTHONPATH':folder},
                                text=True,capture_output=True,timeout=8)
            self.assertNotEqual(proc.returncode,0)
            self.assertIn('physical scope mutant survived',proc.stderr)

    def test_existing_profile_scope_vocabulary_and_external_boundary(self):
        import json
        contract=json.loads((ROOT/'.cora/contracts/dod/post94-cli-behavior-dod.json').read_text())
        all_scopes=sorted({n.get('scope') for n in contract['nodes'] if n.get('scope')})
        for scope in all_scopes:
            with self.subTest(scope=scope):
                nodes=[{"id":"SOURCE", "depends_on":[], "scope":scope}]
                self.assertEqual(ordered_cut(nodes,"SOURCE"),["SOURCE"])
        result=assess_cut([{"id":"REVIEW", "depends_on":[], "scope":"EXTERNAL"}],
                          'REVIEW', {"REVIEW":MODEL})
        self.assertEqual(result['status'], 'BLOCKED_EXTERNAL')
        self.assertEqual(result['authorization'], 'NONE')

class ValueCutTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo, self.base, self.head = fixture(Path(self.tmp.name)/'repo')
        def node(key, scope, deps, paths=()):
            return dict(id=key, scope=scope, depends_on=deps, paths=list(paths),
                        outcome='Observe '+key, oracle='Accept '+key,
                        falsifier='Reject broken '+key, rollback='Revert '+key)
        self.c = dict(schema='cora-value-cut/1', revision=self.head,
                      intent='Get correct answer', actor='Novice', journey='Ask and observe answer',
                      exclusions='No deployment', goal='enterprise', poc='poc', nodes=[
                          node('enterprise','EXTERNAL',['review','poc']),
                          node('review','EXTERNAL',[]),
                          node('poc','TARGET_RUNTIME',['native','source']),
                          node('native','TARGET_RUNTIME',['source']),
                          node('source','SOURCE',[],['src/pkg/a.py']),
                          node('runtime-leaf','TARGET_RUNTIME',[])])
        self.c['nodes'][3]['depends_on'].append('runtime-leaf')

    def test_poc_first_no_authority_and_committed_blob(self):
        from cora.reticulum import value_cut
        p=value_cut(self.repo,self.c)
        self.assertEqual(p['route'],['source','runtime-leaf','native','poc','review','enterprise'])
        self.assertEqual(p['authorization'],'NONE')
        self.assertEqual(p['status'],'NOT_RUN')
        self.assertEqual(p['goal_status'],'BLOCKED_EXTERNAL')
        self.assertEqual(p['poc_status'],'NOT_RUN')
        self.assertEqual(p['next_unresolved'],'source')
        self.assertEqual(len(p['obligations'][0]['owner_evidence']['src/pkg/a.py']),64)
        self.assertEqual(p['obligations'][4]['status'],'BLOCKED_EXTERNAL')
        self.assertEqual(p['obligations'][0]['owner_blobs']['src/pkg/a.py'],git(self.repo,'rev-parse',self.head+':src/pkg/a.py'))
        (self.repo/'src/pkg/a.py').write_text('dirty')
        self.assertEqual(p,value_cut(self.repo,self.c))

    def test_negative_contracts(self):
        from cora.reticulum import value_cut
        for mutation in (
            lambda c:c.update(revision='HEAD'),
            lambda c:c.update(goal=[]),
            lambda c:c['nodes'][0].update(scope='SOURCE'),
            lambda c:c['nodes'][4].update(paths=[[]]),
            lambda c:c['nodes'][4].update(outcome='x'+' '*2000),
            lambda c:c['nodes'][2]['depends_on'].append('review'),
            lambda c:c['nodes'][4].update(paths=['missing.py']),
            lambda c:c['nodes'][4].update(paths=[]),
            lambda c:c['nodes'][4].update(falsifier=c['nodes'][4]['oracle']),
            lambda c:c['nodes'][4].update(status='PASS'),
            lambda c:c['nodes'][4]['depends_on'].append('enterprise'),
            lambda c:c['nodes'][0]['depends_on'].remove('review'),
        ):
            c=copy.deepcopy(self.c); mutation(c)
            with self.subTest(c=c), self.assertRaises((ValueError,OSError)):
                value_cut(self.repo,c)

    def test_unresolved_owner_and_replacement(self):
        from cora.reticulum import value_cut
        (self.repo/'link.py').symlink_to('src/pkg/a.py')
        (self.repo/'pointer.py').write_text('version https://git-lfs.github.com/spec/v1\noid sha256:'+'0'*64+'\nsize 10\n')
        git(self.repo,'add','link.py','pointer.py')
        git(self.repo,'commit','-qm','unresolved objects')
        self.c['revision']=git(self.repo,'rev-parse','HEAD')
        for path in ('link.py','pointer.py','src/pkg'):
            self.c['nodes'][4]['paths']=[path]
            with self.subTest(path=path), self.assertRaisesRegex(ValueError,'observed regular'):
                value_cut(self.repo,self.c)
        self.c['nodes'][4]['paths']=['src/pkg/a.py']
        git(self.repo,'replace',self.head,self.base)
        with self.assertRaisesRegex(ValueError,'replacement'):
            value_cut(self.repo,self.c)

    def test_cli_replay_and_tamper(self):
        # The existing 77-observation oracle freezes ordinary help output;
        # the opt-in flags must still work when used as documented below.
        import contextlib
        import io
        help_text = io.StringIO()
        with contextlib.redirect_stdout(help_text), self.assertRaises(SystemExit) as exited:
            main(['convergence-plan', '--help'])
        self.assertEqual(exited.exception.code, 0)
        for flag in ('--value-contract', '--repo', '--verify-value-plan'):
            self.assertNotIn(flag, help_text.getvalue())
        inp=Path(self.tmp.name)/'contract.json'; out=Path(self.tmp.name)/'plan.json'
        inp.write_text(json.dumps(self.c))
        args=['convergence-plan','--repo',str(self.repo),'--value-contract',str(inp)]
        self.assertEqual(main(args+['--output',str(out)]),0)
        self.assertEqual(main(args+['--verify-value-plan',str(out)]),0)
        p=json.loads(out.read_text()); p['authorization']='GRANTED'
        out.write_text(json.dumps(p))
        self.assertNotEqual(main(args+['--verify-value-plan',str(out)]),0)

    def test_deep_cut_no_recursion_failure(self):
        nodes=[{'id':str(i),'depends_on':[str(i-1)] if i else []} for i in range(1024)]
        self.assertEqual(ordered_cut(nodes,'1023',require_all_nodes=True),[str(i) for i in range(1024)])


class ForensicValueRouteTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo, _, self.head = fixture(Path(self.tmp.name)/'repo')
        (self.repo/'src/pkg/c.py').write_text('def answer(): return 2\n')
        self.commit('independent candidate')
        def n(key, scope, deps, paths=()):
            return dict(id=key, scope=scope, depends_on=deps, paths=list(paths),
                        outcome='Observe '+key, oracle='Accept '+key,
                        falsifier='Reject broken '+key, rollback='Revert '+key)
        self.c = dict(schema='cora-value-cut/2', requirements=[dict(id='local',question='Must documents stay local?',state='REQUIRED')],
                      priority='REVIEW_SURFACE_FIRST', value=dict(schema='cora-value-cut/1',
                      revision=self.head, intent='Get correct private answer', actor='Novice',
                      journey='Ask and observe answer', exclusions='No deployment or real external data',
                      goal='enterprise', poc='poc', nodes=[
                          n('enterprise','EXTERNAL',['poc','review']), n('review','EXTERNAL',[]),
                          n('poc','TARGET_RUNTIME',['native','source']), n('native','TARGET_RUNTIME',[]),
                          n('source','SOURCE',[],['src/pkg/b.py'])]), alternatives=[
                          dict(id='A', approach='Extend A', effort=1, effort_basis='One estimated edit', change_paths=['src/pkg/a.py'],claims={'local':'SATISFIES'},external=[]),
                          dict(id='C', approach='Extend C', effort=1, effort_basis='One estimated edit', change_paths=['src/pkg/c.py'],claims={'local':'SATISFIES'},external=[])])

    def commit(self, msg):
        git(self.repo,'add','.')
        git(self.repo,'commit','-qm',msg)
        self.head=git(self.repo,'rev-parse','HEAD')

    def plan(self):
        from cora.reticulum import value_cut
        return value_cut(self.repo,self.c)

    def test_versioned_retain_and_one_run(self):
        from cora.one_run import run_one, verify_one
        from cora.graph import consumer_hypergraph, graph_from_commit
        self._one_run_contract()
        legacy=self.plan()
        c=copy.deepcopy(self.c);c.update(schema='cora-value-cut/3',graph_version=2)
        for a in c['alternatives']:a['mode']='CHANGE'
        c['alternatives'][1].update(mode='RETAIN',change_paths=[],claims={'local':'UNKNOWN'})
        from cora.reticulum import value_cut
        v=value_cut(self.repo,c)
        self.assertEqual(legacy,self.plan())
        self.assertIsNone(v['preferred_for_investigation'])
        self.assertEqual(v['next_choice'],'INVESTIGATE_UNKNOWN_REQUIREMENTS')
        retain=v['alternatives'][1]
        self.assertEqual(retain['changed_paths'],[])
        self.assertEqual(retain['review_seeds'],['src/pkg/b.py'])
        self.assertTrue(retain['review_paths'])
        self.assertEqual(v['source_graph_digest'],graph_from_commit(self.repo,self.head,version=2)['graph_digest'])
        self.assertEqual(v['consumer_graph_digest'],consumer_hypergraph(self.repo,self.head,version=2)['digest'])
        c['alternatives'][1]['claims']['local']='SATISFIES'
        v=value_cut(self.repo,c)
        retain=v['alternatives'][1]
        self.assertIn('FORENSIC_REVIEW',retain['plan']['poc_cut'])
        self.assertEqual(retain['plan']['goal_status'],'BLOCKED_EXTERNAL')
        self.assertEqual(retain['plan']['poc_status'],'NOT_RUN')
        report=run_one(self.repo,self.head,process='source',value_contract=c)
        self.assertEqual(report['value_route']['plan'],v)
        self.assertTrue(verify_one(self.repo,report,value_contract=c))
        self.assertEqual(report['value_route']['authorization'],'NONE')
        bad=copy.deepcopy(c);bad['alternatives'][1]['mode']='CHANGE'
        with self.assertRaises(ValueError):value_cut(self.repo,bad)
        bad=copy.deepcopy(c);bad['graph_version']=True
        with self.assertRaises(ValueError):value_cut(self.repo,bad)

    def test_committed_consumer_changes_preference_and_actual_cut(self):
        before=self.plan()
        self.assertEqual(before['preferred_for_investigation'],'C')
        self.assertEqual(before['alternatives'][0]['consumer_candidates'],['src/pkg/b.py'])
        self.assertEqual(before['alternatives'][0]['score'],[2,1])
        self.assertTrue(before['alternatives'][0]['declared_membership'])
        for name, content in [('d','import pkg.c\n'),('e','import pkg.d\n')]:
            (self.repo/f'src/pkg/{name}.py').write_text(content)
        self.assertEqual(before,self.plan())  # dirty tree cannot move the preference
        self.commit('new transitive consumer')
        self.assertEqual(before,self.plan())  # old pinned Git epoch still replays
        self.c['value']['revision']=self.head
        after=self.plan()
        self.assertEqual(after['preferred_for_investigation'],'A')
        losing=after['alternatives'][1]
        self.assertEqual(losing['consumer_candidates'],['src/pkg/d.py','src/pkg/e.py'])
        self.assertEqual(losing['score'],[3,1])
        self.assertEqual(losing['plan']['poc_cut'][0],'FORENSIC_REVIEW')
        obligation=losing['plan']['obligations'][0]
        self.assertEqual(set(obligation['owner_blobs']),set(losing['review_paths']))
        self.assertEqual(obligation['status'],'NOT_RUN')
        self.assertEqual(after['authorization'],'NONE')
        self.assertEqual(after['goal_status'],'BLOCKED_EXTERNAL')
        self.assertEqual(after['runtime_and_external_completeness'],'UNKNOWN')

    def test_requirements_noncompensatory_and_external_is_separate(self):
        c=self.c['alternatives'][1]
        c['claims']['local']='CONTRADICTS'
        self.assertEqual(self.plan()['preferred_for_investigation'],'A')
        c['claims']['local']='UNKNOWN'
        self.assertIsNone(self.plan()['preferred_for_investigation'])
        self.assertEqual(self.plan()['next_choice'],'INVESTIGATE_UNKNOWN_REQUIREMENTS')
        self.c['requirements'][0]['state']='OPTIONAL'
        c['external']=[dict(when='ENTERPRISE',outcome='Independent provider review',oracle='Owner approves scoped service',falsifier='Unapproved external data flow',rollback='Disable provider')]
        result=self.plan(); self.assertEqual(result['preferred_for_investigation'],'C')
        p=result['alternatives'][1]['plan']
        self.assertIn('FORENSIC_EXTERNAL_0',p['route'])
        self.assertNotIn('FORENSIC_EXTERNAL_0',p['poc_cut'])
        c['external'][0]['when']='POC'
        result=self.plan(); self.assertEqual(result['preferred_for_investigation'],'A')
        self.assertIsNone(result['alternatives'][1]['plan'])
        self.c['requirements'][0]['state']='UNDECIDED'
        p=self.plan()
        self.assertIsNone(p['preferred_for_investigation'])
        self.assertEqual(p['next_choice'],'CONFIRM_USER_REQUIREMENT')
        self.assertEqual(p['next_question'],'Must documents stay local?')

    def test_missing_ontology_tie_and_priority(self):
        self.c['alternatives'][0]['effort']=1
        self.c['alternatives'][1]['effort']=2
        self.c['priority']='DECLARED_EFFORT_FIRST'
        self.assertEqual(self.plan()['preferred_for_investigation'],'A')
        self.c['priority']='REVIEW_SURFACE_FIRST'
        self.assertEqual(self.plan()['preferred_for_investigation'],'C')
        self.c['alternatives'][1]['effort']=1
        self.c['alternatives'][1]['change_paths']=['src/pkg/b.py']
        p=self.plan(); self.assertIsNone(p['preferred_for_investigation'])
        self.assertEqual(p['tied_candidates'],['A','C'])
        self.assertEqual(p['alternatives'][1]['prerequisite_candidates'],['src/pkg/a.py'])
        (self.repo/'cora.ontology.json').unlink(); self.commit('missing ontology')
        self.c['value']['revision']=self.head
        p=self.plan(); self.assertIsNone(p['preferred_for_investigation'])
        self.assertEqual(p['next_choice'],'MISSING_SOURCE_ANALYZER')

    def test_unknowns_and_cli_replay(self):
        (self.repo/'src/pkg/c.py').write_text('import importlib\nimportlib.import_module("unknown")\n')
        self.commit('unresolved dynamic consumer'); self.c['value']['revision']=self.head
        p=self.plan()
        self.assertTrue(any(u['kind']=='GRAPH_DYNAMIC_IMPORT_UNKNOWN' for u in p['unknowns']))
        self.assertTrue(any(u['kind']=='GRAPH_DYNAMIC_IMPORT_UNKNOWN' for u in p['alternatives'][1]['related_unknowns']))
        inp=Path(self.tmp.name)/'in.json'; out=Path(self.tmp.name)/'out.json'
        inp.write_text(json.dumps(self.c))
        args=['convergence-plan','--repo',str(self.repo),'--value-contract',str(inp)]
        self.assertEqual(main(args+['--output',str(out)]),0)
        self.assertEqual(main(args+['--verify-value-plan',str(out)]),0)
        p=json.loads(out.read_text()); p['preferred_for_investigation']='A'; out.write_text(json.dumps(p))
        self.assertNotEqual(main(args+['--verify-value-plan',str(out)]),0)

    def test_workflow_consumer_changes_review_and_retains_source_kind(self):
        wf=self.repo/'.github/workflows'; wf.mkdir(parents=True)
        (wf/'shared.yml').write_text('name: shared\non: workflow_call\njobs:\n  a:\n    runs-on: ubuntu-latest\n    steps:\n      - run: echo ok\n')
        (wf/'caller.yml').write_text('name: caller\non: push\njobs:\n  a:\n    uses: ./.github/workflows/shared.yml\n')
        self.commit('actual workflow source consumer'); self.c['value']['revision']=self.head
        self.c['alternatives'][0]['change_paths']=['.github/workflows/shared.yml']
        p=self.plan(); row=p['alternatives'][0]
        self.assertIn('.github/workflows/caller.yml',row['consumer_candidates'])
        self.assertTrue(any(e['kind']=='REUSABLE_WORKFLOW_CALL_CANDIDATE' and
                            e['claim']=='STATIC_CANDIDATE_NOT_RUNTIME_DEPENDENCY' for e in row['candidate_edges']))
        self.assertIn('.github/workflows/caller.yml',row['plan']['obligations'][0]['owner_blobs'])
        self.assertEqual(p['preferred_for_investigation'],'C')

    def test_incomplete_workflow_scan_never_prefers(self):
        (self.repo/'large.md').write_text('x'*(512*1024+1))
        self.commit('source scan omission'); self.c['value']['revision']=self.head
        p=self.plan()
        self.assertIsNone(p['preferred_for_investigation'])
        self.assertEqual(p['next_choice'],'INCOMPLETE_WORKFLOW_SCAN')
        self.assertTrue(any(u['kind']=='WORKFLOW_CONSUMER_SCAN_INCOMPLETE' for u in p['unknowns']))

    def test_multiple_hard_requirements_and_no_plan_for_rejected(self):
        self.c['requirements'].append(dict(id='restart',question='Must data survive restart?',state='REQUIRED'))
        self.c['alternatives'][0]['claims']['restart']='CONTRADICTS'
        self.c['alternatives'][1]['claims']['restart']='SATISFIES'
        p=self.plan(); self.assertEqual(p['preferred_for_investigation'],'C')
        self.assertIsNone(p['alternatives'][0]['plan'])
        self.c['alternatives'][1]['claims']['local']='CONTRADICTS'
        p=self.plan(); self.assertIsNone(p['preferred_for_investigation'])
        self.assertEqual(p['next_choice'],'NO_COMPATIBLE_DECLARED_ALTERNATIVE')
        self.assertTrue(all(r['plan'] is None for r in p['alternatives']))

    def _one_run_contract(self):
        roles = {'schema':'cora-artifact-roles/1', 'rules':[
            {'pattern':'src/pkg/*.py','roles':['SOFTWARE_SOURCE'],'rationale':'Local target source'}]}
        (self.repo/'cora.artifact-roles.json').write_text(json.dumps(roles))
        self.commit('declare target-owned role manifest')
        self.c['value']['revision'] = self.head

    def test_value_route_one_run_causal_next_and_replay(self):
        from cora.one_run import run_one, verify_one, render_one_html
        from cora.evidence import domain_hash
        self._one_run_contract()
        report = run_one(self.repo, self.head, process='source', value_contract=self.c)
        route = report['value_route']
        self.assertEqual(route['plan'], self.plan())
        self.assertEqual(route['next']['choice'], 'REVIEW_PREFERRED_CANDIDATE_BEFORE_IMPLEMENTATION')
        self.assertEqual(route['next']['obligation'], 'FORENSIC_REVIEW')
        self.assertEqual(route['next']['oracle']['oracle'], 'Freeze target-owned checks before the change and execute them on the candidate')
        self.assertEqual(route['plan']['preferred_for_investigation'], 'C')
        self.assertEqual(route['authorization'], 'NONE')
        self.assertEqual(report['runtime_status'], 'NOT_RUN')
        self.assertEqual(report['global_status'], 'BLOCKED_EXTERNAL')
        page = render_one_html(report)
        self.assertIn('End-user value route', page)
        self.assertTrue(verify_one(self.repo, report, html_page=page, value_contract=self.c))
        # The public Python API must apply the same external-contract boundary as CLI.
        with self.assertRaisesRegex(ValueError, 'original value contract required'):
            verify_one(self.repo, report)
        changed = copy.deepcopy(self.c)
        changed['value']['intent'] = 'A different but internally consistent intent'
        rewritten = run_one(self.repo, self.head, process='source', value_contract=changed)
        self.assertTrue(verify_one(self.repo, rewritten, value_contract=changed))
        with self.assertRaisesRegex(ValueError, 'original value contract mismatch'):
            verify_one(self.repo, rewritten, value_contract=self.c)
        with self.assertRaisesRegex(ValueError, 'original value contract required'):
            verify_one(self.repo, rewritten)
        for mutate in (
            lambda r:r.pop('value_route'),
            lambda r:r['value_route']['plan'].update(preferred_for_investigation='A'),
            lambda r:r['value_route']['next'].update(choice='IMPLEMENT_NOW'),
            lambda r:r['value_route']['next'].update(oracle=None),
            lambda r:r['value_route'].update(authorization='GRANTED'),
            lambda r:r['value_route']['contract']['value'].update(intent='Different intent'),
        ):
            bad=copy.deepcopy(report); mutate(bad)
            bad['receipt_digest']=domain_hash('CORA:one-run:1', {k:v for k,v in bad.items() if k!='receipt_digest'})
            with self.subTest(mutation=mutate), self.assertRaises(ValueError):
                verify_one(self.repo,bad,value_contract=self.c)
        other=copy.deepcopy(self.c); other['value']['intent']='Other intent'
        with self.assertRaisesRegex(ValueError, 'original value contract mismatch'):
            verify_one(self.repo,report,value_contract=other)
        # Same route changes in response to committed source, not a dirty tree.
        for name, content in [('d','import pkg.c\n'),('e','import pkg.d\n')]:
            (self.repo/f'src/pkg/{name}.py').write_text(content)
        self.assertTrue(verify_one(self.repo,report,value_contract=self.c))
        self.commit('add consumers'); old_contract=copy.deepcopy(self.c)
        self.c['value']['revision']=self.head
        after=run_one(self.repo,self.head,process='source',value_contract=self.c)
        self.assertEqual(after['value_route']['plan']['preferred_for_investigation'],'A')
        self.assertTrue(verify_one(self.repo,report,value_contract=old_contract))
        with self.assertRaisesRegex(ValueError,'revision differ'):
            run_one(self.repo,self.head,process='source',value_contract=old_contract)

    def test_value_route_one_run_question_and_source_debt(self):
        from cora.one_run import run_one, verify_one, render_one_html
        # No role manifest yet: actual blocked source method, never an implementation instruction.
        blocked=run_one(self.repo,self.head,process='source',value_contract=self.c)
        self.assertEqual(blocked['source_status'],'DEBT_BLOCKED')
        self.assertEqual(blocked['value_route']['next']['choice'],'INVESTIGATE_SOURCE_DEBT_BEFORE_IMPLEMENTATION')
        self.assertIsNone(blocked['value_route']['next']['obligation'])
        self.assertIsNone(blocked['value_route']['next']['oracle'])
        self.assertTrue(verify_one(self.repo,blocked,value_contract=self.c))
        self.c['requirements'][0].update(state='UNDECIDED',question='<script>Must data stay local?</script>')
        ask=run_one(self.repo,self.head,process='source',value_contract=self.c)
        self.assertEqual(ask['value_route']['next']['choice'],'CONFIRM_USER_REQUIREMENT')
        self.assertEqual(ask['value_route']['next']['question'],self.c['requirements'][0]['question'])
        page=render_one_html(ask)
        self.assertIn('&lt;script&gt;Must data stay local?&lt;/script&gt;',page)
        self.assertNotIn('<script>Must data stay local?</script>',page)
        self.assertTrue(verify_one(self.repo,ask,value_contract=self.c))

    def test_value_route_cli_exact_original_required(self):
        self._one_run_contract()
        root=Path(self.tmp.name)
        inp=root/'value.json'; receipt=root/'run.json'; page=root/'run.html'
        inp.write_text(json.dumps(self.c))
        args=['process-run',str(self.repo),'--process','source','--one-run','--value-contract',str(inp),
              '--atlas-html',str(page),'--output',str(receipt)]
        self.assertEqual(main(args),0)
        replay=['verify-process',str(receipt),'--repo',str(self.repo),'--one-run','--atlas-html',str(page)]
        self.assertNotEqual(main(replay),0)
        self.assertEqual(main(replay+['--value-contract',str(inp)]),0)
        other=copy.deepcopy(self.c); other['value']['intent']='Other intent'; inp.write_text(json.dumps(other))
        self.assertNotEqual(main(replay+['--value-contract',str(inp)]),0)
        self.assertNotEqual(main(['process-run',str(self.repo),'--process','source','--value-contract',str(inp)]),0)

    def test_malformed_alternatives_and_unknown_paths(self):
        original=copy.deepcopy(self.c)
        for mutate in (
            lambda c:c['requirements'][0].update(state='guess'),
            lambda c:c['alternatives'][0].update(claims={}),
            lambda c:c['alternatives'][0].update(claims={'local':'PASS'}),
            lambda c:c.update(priority='guess'),
            lambda c:c['alternatives'][0].update(effort=True),
            lambda c:c['alternatives'][0].update(change_paths=['missing.py']),
            lambda c:c['alternatives'][0].update(change_paths=['../a.py']),
            lambda c:c['alternatives'][0].update(id='C'),
            lambda c:c['alternatives'][0].update(change_paths=['src/pkg/c.py'],approach='Extend C'),
            lambda c:c['alternatives'][0].update(status='PASS'),
        ):
            self.c=copy.deepcopy(original); mutate(self.c)
            with self.subTest(c=self.c), self.assertRaises((ValueError,OSError)):
                self.plan()


if __name__ == "__main__":
    unittest.main()
