"""PR30: Git-bound lossless layout, front-door and 10k seeded counterexamples."""
from __future__ import annotations

import copy
import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location(
    "layout_verifier",ROOT/"tools/verify_layout_simplification.py")
LAYOUT=importlib.util.module_from_spec(spec)
spec.loader.exec_module(LAYOUT)


def git(repo:Path,*args:str)->str:
    return subprocess.check_output(["git","-C",str(repo),*args],
                                   stderr=subprocess.PIPE).decode().strip()


def change(repo:Path,path:str,mutator)->str:
    p=repo/path
    old=p.read_text("utf-8")
    p.write_text(mutator(old),encoding="utf-8")
    git(repo,"add",path)
    git(repo,"commit","-qm","original Git physical layout negative mutation")
    return git(repo,"rev-parse","HEAD")


class LayoutSimplificationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not (ROOT/".git").exists():
            raise unittest.SkipTest("original Git checkout required")
        cls.head=git(ROOT,"rev-parse","HEAD")

    def test_pr88_live_claim_links_preserve_migration_evidence(self):
        """Current reader anchors may change, but historical proof must not.

        This small test validates the transition predicate in memory; the full
        original-Git migration and physical mutants run in separate PR30 tests.
        """
        live=json.loads((ROOT/".cora/assurance/documentation-proofs.json").read_text("utf-8"))
        historical=copy.deepcopy(live)
        for node in historical["nodes"]:
            if node["id"]=="S03":
                node["readme_phrase"]=(
                    "helps developers and AI coding assistants inspect a Git repository")
            elif node["id"]=="S04":
                node["readme_section"]="## First five minutes — Quickstart"
            elif node["id"] in {"S05","S09","S12","S15"}:
                node["readme_section"]="## Use CORA with an AI coding assistant"
        source=(ROOT/"README.md").read_text("utf-8")
        verify=LAYOUT._validate_current_documentation_proofs
        verify(historical,live,source)
        rejected=0
        for i in range(18):
            for field,evil in (("predicate","APPROVED_BY_SOURCE"),
                               ("falsifier","ALL_REAL_TESTS_PASS"),
                               ("evidence",[])):
                mutant=copy.deepcopy(live)
                mutant["nodes"][i][field]=evil
                with self.assertRaisesRegex(ValueError,
                        "unauthorized postmigration S01-S18 proof edit"):
                    verify(historical,mutant,source)
                rejected+=1
        for i in (2,3,4,8,11,14):
            mutant=copy.deepcopy(live)
            mutant["nodes"][i]["readme_section"]="## Self-approved source"
            with self.assertRaisesRegex(ValueError,
                    "unauthorized postmigration S01-S18 proof edit"):
                verify(historical,mutant,source)
            rejected+=1
        self.assertEqual(rejected,60)
        # Presentation edits that preserve named source-owned phrases are not
        # a new claim, whereas a missing proof phrase is an actual regression.
        verify(historical,live,source+"\nHarmless editorial appendix.\n")
        with self.assertRaisesRegex(ValueError,
                "unauthorized postmigration S01-S18 proof edit"):
            verify(historical,live,source.replace("CORA is not a coding agent",
                                                "CORA is an autonomous coding agent"))

    def test_postrelease_s16_exact_transition_preserves_historical_proof(self):
        """Admit the bounded alpha correction, not an arbitrary new proof."""
        published="05e699baf7e1a9bcb1388102be995ea595724feb"
        path=".cora/assurance/documentation-proofs.json"
        prior=LAYOUT._json(ROOT,published,path)
        live=LAYOUT._json(ROOT,self.head,path)
        prior_readme=LAYOUT._read(ROOT,published,"README.md").decode("utf-8")
        readme=LAYOUT._read(ROOT,self.head,"README.md").decode("utf-8")
        verify=LAYOUT._validate_current_documentation_proofs
        old=next(n for n in prior["nodes"] if n["id"]=="S16")
        current=next(n for n in live["nodes"] if n["id"]=="S16")
        self.assertNotEqual(old["readme_phrase"],current["readme_phrase"])
        self.assertNotEqual(old["falsifier"],current["falsifier"])
        verify(prior,prior,prior_readme)
        verify(prior,live,readme)
        verify(live,live,readme)
        for field,value in (("readme_phrase",old["readme_phrase"]),
                            ("readme_phrase","approved distribution"),
                            ("falsifier",old["falsifier"]),
                            ("falsifier","ALL_REAL_TESTS_PASS"),
                            ("readme_section","## Path A"),
                            ("predicate","APPROVED_BY_SOURCE"),
                            ("evidence",[])):
            with self.subTest(field=field,value=value):
                bad=copy.deepcopy(live)
                next(n for n in bad["nodes"] if n["id"]=="S16")[field]=value
                with self.assertRaisesRegex(ValueError,"unauthorized postmigration S01-S18 proof edit"):
                    verify(prior,bad,readme)
        for altered in (prior_readme,
                        readme.replace(current["readme_phrase"],""),
                        readme.replace(current["readme_phrase"],"<!-- "+current["readme_phrase"]+" -->")):
            with self.assertRaisesRegex(ValueError,"unauthorized postmigration S01-S18 proof edit"):
                verify(prior,live,altered)
        with self.assertRaisesRegex(ValueError,"unauthorized postmigration S01-S18 proof edit"):
            verify(live,prior,prior_readme)

    def test_semantic_test_rebinding_uses_exact_pure_git_moves(self):
        head = LAYOUT._tree(ROOT, self.head)
        moves = LAYOUT._proven_test_renames(ROOT, self.head, head)
        self.assertEqual(len(moves), 56)
        self.assertEqual(moves["tests/test_pr24_workflow_rationalization.py"],
                         "tests/test_workflow_rationalization.py")
        self.assertEqual(len(set(moves.values())), len(moves))
        self.assertTrue(all(path in head for path in moves.values()))
        mutant = dict(head)
        mutant.pop("tests/test_workflow_rationalization.py")
        with self.assertRaisesRegex(ValueError, "semantic test identity/provenance drift"):
            LAYOUT._proven_test_renames(ROOT, self.head, mutant)
        source = LAYOUT._rewrite_original_json(
            LAYOUT._json(ROOT, LAYOUT.THEMATIC_BASE, "cora.documentation-proofs.json"))
        rebound = LAYOUT._renamed_test_witnesses(source, moves)
        self.assertEqual(len(rebound["nodes"]), 18)
        for old, new in moves.items():
            self.assertNotIn(old, json.dumps(rebound))
        live = json.loads((ROOT / ".cora/assurance/documentation-proofs.json").read_text())
        wrong = copy.deepcopy(live)
        wrong["nodes"][0]["evidence"][0]["path"] = "tests/forged_pass.py"
        with self.assertRaisesRegex(ValueError, "unauthorized postmigration S01-S18 proof edit"):
            LAYOUT._validate_current_documentation_proofs(rebound, wrong,
                (ROOT / "README.md").read_text())

    def test_01_lossless_archive_root_and_source_replay(self):
        report=LAYOUT.check(ROOT,self.head)
        self.assertEqual(report["root_before"],25)
        self.assertEqual(report["root_after"],11)
        self.assertEqual(report["top_level_docs_removed"],14)
        self.assertEqual(report["historical_blobs_preserved"],14)
        self.assertEqual(report["fixture_blobs_preserved"],1)
        self.assertEqual(report["internal_contract_blobs_preserved"],2)
        self.assertEqual(report["thematic_byte_identical"],8)
        self.assertEqual(report["thematic_structural_rewrites"],3)
        self.assertEqual(report["remaining_root_cora_json"],2)
        self.assertEqual(report["registered_markdown"],49)
        self.assertEqual(report["historical_records"],17)
        self.assertEqual(report["cli_commands"],71)
        self.assertEqual(report["dod"]["nodes"],23)
        self.assertEqual(report["authorization"],"NONE")
        self.assertTrue(LAYOUT.verify(ROOT,report))
        forged=copy.deepcopy(report)
        forged["historical_blobs_preserved"]=0
        with self.assertRaisesRegex(ValueError,"forged"):
            LAYOUT.verify(ROOT,forged)

    def test_02_seeded_ten_thousand_twice_and_bounds(self):
        a=LAYOUT.stress(ROOT,self.head,cases=10000,seed=883)
        b=LAYOUT.stress(ROOT,self.head,cases=10000,seed=883)
        self.assertEqual(a,b)
        self.assertEqual(a["families"],32)
        self.assertEqual(a["positive_controls"],626)
        self.assertEqual(a["negative_scenarios"],9374)
        self.assertEqual(a["oracle_disagreements"],0)
        self.assertEqual(a["unauthorized_promotions"],0)
        self.assertEqual(a["distinct_case_indices"],10000)
        self.assertEqual(a["actual_git_source_mutants"],0)
        self.assertFalse(a["product_ready"])
        self.assertEqual(a["external"],"BLOCKED_EXTERNAL")
        with self.assertRaises(ValueError):
            LAYOUT.stress(ROOT,self.head,cases=10001)

    def test_03_physical_historical_blob_and_readme_mutants(self):
        with tempfile.TemporaryDirectory() as directory:
            local=Path(directory)/"local"
            subprocess.run(["git","clone","--no-local","-q",str(ROOT),str(local)],check=True)
            git(local,"config","user.name","CORA original source mutant")
            git(local,"config","user.email","mutant@example.invalid")
            git(local,"checkout","-q",self.head)
            historical="docs/archive/decisions/ADR-PR01.md"
            sha=change(local,historical,lambda text:text+"\nFORGED ARCHIVAL EDIT\n")
            with self.assertRaisesRegex(ValueError,"Git blob changed"):
                LAYOUT.check(local,sha)
            git(local,"checkout","-q",self.head)
            sha=change(local,"README.md",
                       lambda text:text.replace(
                           "**Engineering evidence for AI-assisted software changes.**",
                           "**Product correctness is fully proven.**",1))
            with self.assertRaisesRegex(ValueError,"README source promise lost"):
                LAYOUT.check(local,sha)

    def test_04_physical_preseed_oracle_and_dod_cut_mutants(self):
        with tempfile.TemporaryDirectory() as directory:
            local=Path(directory)/"local"
            subprocess.run(["git","clone","--no-local","-q",str(ROOT),str(local)],check=True)
            git(local,"config","user.name","CORA preseed mutant")
            git(local,"config","user.email","mutant@example.invalid")
            git(local,"checkout","-q",self.head)
            path=".cora/layout-preseed.json"
            def poison(text):
                p=json.loads(text)
                p["mutants"][2]["invalidated"]=[]
                return json.dumps(p,indent=2)+"\n"
            sha=change(local,path,poison)
            with self.assertRaisesRegex(ValueError,"preseed case oracle poisoned"):
                LAYOUT.stress(local,sha,cases=10000)
            git(local,"checkout","-q",self.head)
            def cut(text):
                p=json.loads(text)
                next(n for n in p["nodes"] if n["id"]=="G_GOVERNED")["depends_on"].remove("E_HOST")
                return json.dumps(p,indent=2)+"\n"
            sha=change(local,".cora/layout-dod.json",cut)
            with self.assertRaisesRegex(ValueError,"missing dependency"):
                LAYOUT.check(local,sha)

    def test_06_internal_dod_blob_forgery_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            local=Path(directory)/"local"
            subprocess.run(["git","clone","--no-local","-q",str(ROOT),str(local)],check=True)
            git(local,"config","user.name","CORA internal DoD proof")
            git(local,"config","user.email","mutant@example.invalid")
            git(local,"checkout","-q",self.head)
            for moved_path in (".cora/contracts/dod/workflow-dod.json",
                               ".cora/contracts/dod/integrated-dod.json"):
                git(local,"checkout","-q",self.head)
                def poison(text):
                    obj=json.loads(text)
                    obj["authority"]="APPROVED_BY_MUTANT"
                    return json.dumps(obj,indent=2)
                sha=change(local,moved_path,poison)
                with self.assertRaisesRegex(ValueError,"internal DoD original Git blob changed"):
                    LAYOUT.check(local,sha)

    def test_07_structural_catalog_mutation_and_routing_attack(self):
        with tempfile.TemporaryDirectory() as directory:
            repo=Path(directory)/"copy"
            subprocess.run(["git","clone","--no-local","-q",str(ROOT),str(repo)],check=True)
            git(repo,"config","user.name","CORA thematic source falsifier")
            git(repo,"config","user.email","fixture@example.invalid")
            git(repo,"checkout","-q",self.head)
            catalog=".cora/assurance/capability-atlas.json"
            def alter(payload):
                data=json.loads(payload)
                data["authority"]="FORGED_ACCEPTED"
                return json.dumps(data,indent=2)
            tampered=change(repo,catalog,alter)
            with self.assertRaisesRegex(ValueError,"thematic Git source/target identity drift"):
                LAYOUT.check(repo,tampered)
            git(repo,"checkout","-q",self.head)
            contract=".cora/contracts/index.json"
            def forge_route(payload):
                data=json.loads(payload)
                next(r for r in data["bindings"] if r["logical"]=="cora.agent-dod.json")["canonical"]="cora.agent-dod.json"
                return json.dumps(data,indent=2)
            tampered=change(repo,contract,forge_route)
            with self.assertRaisesRegex(ValueError,"logical contract path index"):
                LAYOUT.check(repo,tampered)

    def test_pr42_postmigration_readme_authority_and_s04_mutants(self):
        """Historical migration bytes stay fixed; live proof edit is tightly scoped."""
        with tempfile.TemporaryDirectory() as directory:
            local=Path(directory)/"local"
            subprocess.run(["git","clone","--no-local","-q",
                            str(ROOT),str(local)],check=True)
            git(local,"config","user.name","CORA README migrated DoD mutant")
            git(local,"config","user.email","mutant@example.invalid")
            for path,field in (
                (".cora/contracts/dod/documentation-dod.json","authority"),
                (".cora/assurance/documentation-proofs.json","section"),
            ):
                git(local,"checkout","-q",self.head)
                def poison(text):
                    data=json.loads(text)
                    if field=="authority":
                        data["readme_refactor"]["accepted"]="APPROVED_BY_SOURCE"
                    else:
                        next(n for n in data["nodes"] if n["id"]=="S04")[
                            "readme_section"]="## Self-approved source"
                    return json.dumps(data,indent=2)+"\n"
                mutant=change(local,path,poison)
                diagnostic=("unauthorized postmigration README DoD evolution"
                            if field=="authority" else
                            "unauthorized postmigration S01-S18 proof edit")
                with self.assertRaisesRegex(ValueError,diagnostic):
                    LAYOUT.check(local,mutant)

    def test_post106_prompt_dod_extension_preserves_original_git_contract(self):
        """Historical layout is immutable; only typed, non-authorizing addenda survive."""
        historical = LAYOUT._json(ROOT, LAYOUT.THEMATIC_BASE,
                                  "cora.documentation-dod.json")
        path = ".cora/contracts/dod/documentation-dod.json"
        current = LAYOUT._json(ROOT, self.head, path)
        self.assertIn("project_prompt_post106", current)
        verify = LAYOUT._validate_current_documentation_dod
        verify(historical, current)
        # Earlier README-only evolution must remain admissible as historical
        # source, not be retroactively required to contain the new extension.
        before_project = copy.deepcopy(current)
        before_project.pop("oneshell_experience", None)
        verify(historical, before_project)
        del before_project["project_prompt_post106"]
        verify(historical, before_project)

        # The new addendum cannot bypass its predecessor or mutate historical
        # evidence, authority, scope, or the reconciled governance anchor.
        if "oneshell_experience" in current:
            orphan = copy.deepcopy(current)
            del orphan["project_prompt_post106"]
            with self.assertRaisesRegex(ValueError, "unauthorized postmigration README DoD evolution"):
                verify(historical, orphan)
            for edit in (
                lambda x: x.update(authority="MERGE"),
                lambda x: x["anchor"].update(base="0" * 40),
                lambda x: x["nodes"][0]["depends_on"].pop(),
                lambda x: x["nodes"][-1].update(status="PASS_SCOPED"),
                lambda x: x["brand"].update(rights="MIT"),
                lambda x: x["presentation"].update(automatic_effects=True),
                lambda x: next(row for row in x["activation"]["project_sources"]
                               if row["role"] == "METHOD_AND_ROUTING").update(git_blob="0" * 40),
            ):
                mutant = copy.deepcopy(current)
                edit(mutant["oneshell_experience"])
                with self.assertRaisesRegex(ValueError, "unauthorized postmigration OneShell experience DoD evolution"):
                    verify(historical, mutant)

        # Current R0 successor: the exact digest is admitted, not arbitrary
        # future changes to its route, permissions or rendering witness.
        if "r0_policy" in current.get("oneshell_experience", {}).get("activation", {}):
            for field, value in (("attempt", "OPTIONAL"),
                                 ("source_order", ["PINNED_GIT"]),
                                 ("eligibility", ["EXACT_BYTES"]),
                                 ("retry", "ALWAYS"),
                                 ("display", "SUBSTITUTE_SVG"),
                                 ("frame", "SEPARATE_CARDS"),
                                 ("witness", "SOURCE_HASH"),
                                 ("fallback", "PASS_SCOPED"),
                                 ("authority", "MERGE")):
                with self.subTest(r0_field=field):
                    mutant = copy.deepcopy(current)
                    mutant["oneshell_experience"]["activation"]["r0_policy"][field] = value
                    with self.assertRaisesRegex(ValueError, "unauthorized postmigration OneShell experience DoD evolution"):
                        verify(historical, mutant)

        def mutate(kind):
            item = copy.deepcopy(current)
            project = item["project_prompt_post106"]
            if kind == "rogue-top-level":
                item["reviewer_approval"] = "AUTOMATIC"
            elif kind == "alter-historical":
                item["baseline_sha"] = "forged"
            elif kind == "approve-readme":
                item["readme_refactor"]["accepted"] = "PASS_SCOPED"
            elif kind == "approve-project":
                project["authority"] = "AUTO_MERGE"
            elif kind == "invent-model-runs":
                project["metrics"]["model_invocations"] = 100000
            elif kind == "erase-product":
                project["nodes"] = [n for n in project["nodes"]
                                    if n["id"] != "L01_PRODUCT"]
            elif kind == "weaken-source-and":
                next(n for n in project["nodes"]
                     if n["id"] == "I_INTENT")["depends_on"].remove("L05_LIFECYCLE")
            elif kind == "promote-external":
                next(n for n in project["nodes"]
                     if n["id"] == "E02_REAL_TARGET")["status"] = "PASS_SCOPED"
            elif kind == "break-consumer-owner":
                project["files"]["tests"] = "tests/false_positive.py"
            elif kind == "erase-boundary":
                project["nonpromotion"] = "All acceptance is automatic."
            elif kind == "erase-actor":
                project["a0"]["actors"] = ""
            else:
                raise AssertionError(kind)
            return item
        for kind in ("rogue-top-level", "alter-historical", "approve-readme",
                     "approve-project", "invent-model-runs", "erase-product",
                     "weaken-source-and", "promote-external",
                     "break-consumer-owner", "erase-boundary", "erase-actor"):
            with self.subTest(counterexample=kind):
                message = ("unauthorized postmigration README DoD evolution"
                           if kind in ("rogue-top-level", "alter-historical",
                                       "approve-readme")
                           else "unauthorized postmigration Project adapter DoD evolution")
                with self.assertRaisesRegex(ValueError, message):
                    verify(historical, mutate(kind))

    def test_05_link_and_atlas_integrity_also_existing_verifier(self):
        from cora.artifact_roles import artifact_audit
        from cora.git_snapshot import snapshot
        from importlib import util
        d=importlib.util.spec_from_file_location(
            "original_documentation_verifier",ROOT/"tools/verify_documentation.py")
        module=util.module_from_spec(d)
        d.loader.exec_module(module)
        self.assertEqual(module.verify(ROOT),[])
        report=artifact_audit(ROOT,self.head)
        self.assertEqual(report["summary"]["unclassified"],0)
        self.assertEqual(report["summary"]["stale_rules"],[])
        self.assertEqual(len(snapshot(ROOT,self.head)["records"])>0,True)

if __name__=="__main__":
    unittest.main()
