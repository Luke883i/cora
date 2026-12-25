"""Physical Git and reticular falsifiers for the complete CORA capability source atlas."""
from __future__ import annotations
import copy
import importlib.util
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("capability_verifier", ROOT/"tools/verify_capability_atlas.py")
CAP = importlib.util.module_from_spec(spec)
spec.loader.exec_module(CAP)


def g(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args],
                                   stderr=subprocess.PIPE).decode("utf-8").strip()


def fork(root):
    source = root/"repo"
    # Preserve original Git objects without hardlink-based local clone races.
    # Do not retry: retain a bounded diagnostic on any failure.
    env = {key: value for key, value in os.environ.items()
           if not key.startswith("GIT_CONFIG_") and key not in (
               "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES",
               "GIT_INDEX_FILE")}
    try:
        observed = subprocess.run(
            ["git", "-C", str(ROOT), "clone", "--no-local", "-q",
             "--", str(ROOT), str(source)],
            capture_output=True, text=True, check=False, timeout=60, env=env)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise RuntimeError("PR26 physical Git fixture transport failed: "
                           + type(exc).__name__) from exc
    if observed.returncode:
        raise RuntimeError("PR26 physical Git fixture clone failed "
                           f"(exit {observed.returncode}): "
                           + (observed.stderr or "NO_GIT_DIAGNOSTIC")[:1000])
    if not (source / ".git").exists():
        raise RuntimeError("PR26 clone returned success without original Git")
    g(source, "checkout", "-q", g(ROOT, "rev-parse", "HEAD"))
    g(source, "config", "user.name", "source proof fixture")
    g(source, "config", "user.email", "source@example.invalid")
    return source


def commit_json(repo, name, mutate):
    path = repo/name
    doc = json.loads(path.read_text("utf-8"))
    mutate(doc)
    path.write_text(json.dumps(doc, indent=2)+"\n", encoding="utf-8")
    g(repo, "add", name)
    g(repo, "commit", "-qm", "physically committed adversarial change")
    return g(repo, "rev-parse", "HEAD")


class CapabilityAtlasTests(unittest.TestCase):
    def test_01_source_census_and_exact_replay(self):
        r = CAP.check(ROOT)
        self.assertEqual(r["command_count"], 71)
        self.assertEqual(r["family_count"], 8)
        self.assertGreaterEqual(r["surfaces"]["modules"], 48)
        # Preserve the 15 original PR38 tools; future canonical tool growth
        # must reconcile with exact Git instead of a stale fixed-count oracle.
        sha = g(ROOT, "rev-parse", "HEAD")
        base = "324bc2d44d291f2256f354d2f2837e2ff2e62b52"
        tools_now = {p for p in g(ROOT, "ls-tree", "-r", "--name-only",
                                  sha, "--", "tools").splitlines()
                     if p.startswith("tools/") and p.count("/") == 1 and p.endswith(".py")}
        tools_base = {p for p in g(ROOT, "ls-tree", "-r", "--name-only",
                                   base, "--", "tools").splitlines()
                      if p.startswith("tools/") and p.count("/") == 1 and p.endswith(".py")}
        self.assertEqual(len(tools_base), 15)
        self.assertTrue(tools_base.issubset(tools_now))
        self.assertEqual(r["surfaces"]["operational_tools"], len(tools_now))
        # The PR26 baseline had twelve workflows; later valid additions remain
        # mandatory inventory, not regressions or silently ignored consumers.
        sha = g(ROOT, "rev-parse", "HEAD")
        current = [p for p in g(ROOT, "ls-tree", "-r", "--name-only", sha,
                               "--", ".github/workflows").splitlines()
                   if p.endswith((".yml", ".yaml"))]
        baseline = [p for p in g(ROOT, "ls-tree", "-r", "--name-only",
                                "cfca7f5e6ab777d4aacf2c0989812925eb31b459",
                                "--", ".github/workflows").splitlines()
                    if p.endswith((".yml", ".yaml"))]
        self.assertEqual(len(baseline), 12)
        self.assertTrue(set(baseline).issubset(set(current)))
        self.assertEqual(r["surfaces"]["github_workflows"], len(current))
        self.assertEqual(r["surfaces"]["contracts"], 2)
        self.assertGreaterEqual(r["surfaces"]["internal_dod"], 9)
        # Preserve the two original profiles, but reconcile the complete
        # current denominator against the exact committed Git tree. A new
        # optional profile is not a source-census regression.
        profiles_now = {p for p in g(ROOT, "ls-tree", "-r", "--name-only",
                                     sha, "--", ".cora/contracts/profiles").splitlines()
                        if p.startswith(".cora/contracts/profiles/") and
                        p.endswith(".json") and p.count("/") == 3}
        self.assertTrue({
            ".cora/contracts/profiles/method-atlas.json",
            ".cora/contracts/profiles/type-assurance-profile.json",
        }.issubset(profiles_now))
        self.assertEqual(r["surfaces"]["internal_profiles"], len(profiles_now))
        # The original two records are mandatory, but future registered
        # assurance contracts may grow. Exactness derives from original Git.
        assurance_now = {p for p in g(ROOT, "ls-tree", "-r", "--name-only",
                                    sha, "--", ".cora/assurance").splitlines()
                         if p.startswith(".cora/assurance/")
                         and p.count("/") == 2 and p.endswith(".json")}
        self.assertTrue({
            ".cora/assurance/capability-atlas.json",
            ".cora/assurance/documentation-proofs.json",
        }.issubset(assurance_now))
        self.assertEqual(r["surfaces"]["assurance_records"], len(assurance_now))
        self.assertEqual(r["surfaces"]["markdown"], 49)
        self.assertGreaterEqual(r["surfaces"]["test_modules"], 36)
        self.assertEqual(r["authorization"], "NONE")
        self.assertEqual(r["governed_status"], "BLOCKED_EXTERNAL")
        self.assertEqual(r["ci_final_head"], "NOT_ATTESTED_BY_SOURCE")
        self.assertTrue(all(x["test_execution"]=="NOT_ATTESTED_BY_SOURCE" for x in r["commands"]))
        self.assertTrue(CAP.replay(ROOT, r))

    def test_object_census_denominator_arcs_and_replay(self):
        from cora.evidence import domain_hash
        receipt = CAP.object_census(ROOT)
        tracked = set(g(ROOT, "ls-tree", "-r", "--name-only", "HEAD").splitlines())
        self.assertEqual({row["path"] for row in receipt["files"]}, tracked)
        self.assertEqual(len(receipt["files"]), len(tracked))
        self.assertEqual({row["path"] for row in receipt["documents"]},
                         {p for p in tracked if p.endswith((".md", ".markdown"))})
        ids = {n["id"] for n in receipt["nodes"]}
        self.assertEqual(len(ids), len(receipt["nodes"]))
        self.assertTrue(all(a["source"] in ids and a["target"] in ids for a in receipt["arcs"]))
        self.assertEqual(receipt["authority"], "NONE")
        self.assertTrue(all(not r["safe_to_delete"] for r in receipt["files"]))
        self.assertTrue(CAP.replay_object_census(ROOT, receipt))
        # Recomputed self-digests cannot turn an omitted object/arc or an
        # invented runtime/deletion decision into original Git evidence.
        from unittest.mock import patch
        for field, altered in (("files", receipt["files"][1:]),
                               ("arcs", receipt["arcs"][1:]),
                               ("documents", receipt["documents"][1:]),
                               ("runtime", "PASS"), ("authority", "APPROVED")):
            forged = dict(receipt, **{field: altered})
            forged["receipt_digest"] = domain_hash("CORA:object-census:1",
                {k:v for k,v in forged.items() if k != "receipt_digest"})
            # One full native negative replay; the other fault classes test
            # the same comparison against the already independently rebuilt receipt.
            if field == "files":
                with self.assertRaises(ValueError):
                    CAP.replay_object_census(ROOT, forged)
            else:
                with patch.object(CAP, "object_census", return_value=receipt), self.assertRaises(ValueError):
                    CAP.replay_object_census(ROOT, forged)

    def test_archived_local_receipts_are_original_bytes(self):
        base = "d3b8810e15e34c448061f4d9839f749f33ccb9ff"
        old = [p for p in g(ROOT, "ls-tree", "-r", "--name-only", base, "docs/verification").splitlines()
               if Path(p).name.startswith("PR") and p.endswith("_LOCAL_RESULT.json")]
        self.assertEqual(len(old), 11)
        current = set(g(ROOT, "ls-tree", "-r", "--name-only", "HEAD").splitlines())
        for path in old:
            dest = "docs/verification/retired/" + Path(path).name
            self.assertNotIn(path, current)
            self.assertIn(dest, current)
            self.assertEqual(g(ROOT, "rev-parse", base + ":" + path),
                             g(ROOT, "rev-parse", "HEAD:" + dest))
        self.assertIn("docs/verification/V1_EXPERIMENTAL_SATURATION.json", current)
        self.assertIn("docs/verification/SELECTION_1M.json", current)
        # Keep the qualified epoch witness ancestral, not a permanent ban on
        # future runtime or repository changes. The eleven archive checks above
        # always apply to current HEAD, independently of this historical slice.
        witness = "04b0bcf1cc8a9dd06fd031fb4ae207151fe939fb"
        g(ROOT, "merge-base", "--is-ancestor", witness, "HEAD")
        later = set(g(ROOT, "diff", "--name-only", witness, "HEAD").splitlines())
        epoch_head = "HEAD" if later <= CAP.EPOCH_EDITS else witness
        proof = CAP.epoch_contraction(ROOT, base, epoch_head)
        self.assertEqual((proof["retired"], proof["retired_bytes"], proof["active_before"],
                          proof["active_after"]), (11, 14675, 13, 2))
        self.assertEqual(proof["active_before_bytes"] - proof["active_after_bytes"], 14675)
        self.assertEqual(proof["authority"], "NONE")
        _, before = CAP.source_at(ROOT, base)
        _, after = CAP.source_at(ROOT, epoch_head)
        self.assertEqual(len(proof["objects"]), len(before))
        moves = CAP.contraction_map(before, after)
        old, new = next(iter(moves.items()))
        for forged in ({k:v for k,v in after.items() if k != new},
                       dict(after, **{new: before["README.md"]}),
                       dict(after, **{old: before[old]}),
                       dict(after, **{"src/cora/cli.py": before["README.md"]}),
                       dict(after, **{"docs/AGENT_ADOPTION.md": before["README.md"]})):
            with self.assertRaises(ValueError):
                CAP.contraction_map(before, forged)

    def test_02_forged_receipt_fails_and_dirty_tree_not_authoritative(self):
        original = CAP.check(ROOT)
        forged = copy.deepcopy(original)
        forged["commands"][0]["test_execution"] = "PASS"
        with self.assertRaises(ValueError):
            CAP.replay(ROOT, forged)
        with tempfile.TemporaryDirectory() as t:
            local=fork(Path(t))
            witnessed=CAP.check(local)
            (local/"README.md").write_text("fake source\n", encoding="utf-8")
            self.assertEqual(CAP.check(local), witnessed)
            self.assertTrue(CAP.replay(local,witnessed))

    def test_03_physical_target_effect_reclassification(self):
        with tempfile.TemporaryDirectory() as t:
            local=fork(Path(t))
            def change(doc):
                row=next(x for x in doc["commands"] if x["command"]=="apply-rename-doc")
                row["interaction"]="SOURCE_ANALYSIS_OR_PROPOSAL"
            sha=commit_json(local,".cora/assurance/capability-atlas.json",change)
            with self.assertRaisesRegex(ValueError,"effectful command"):
                CAP.check(local,sha)

    def test_04_physical_disconnect_cli_from_source_and_test(self):
        with tempfile.TemporaryDirectory() as t:
            local=fork(Path(t))
            def change(doc):
                row=next(x for x in doc["commands"] if x["command"]=="audit")
                row["method_source"]="src/cora/debt.py"
            sha=commit_json(local,".cora/assurance/capability-atlas.json",change)
            with self.assertRaisesRegex(ValueError,"implementation detached"):
                CAP.check(local,sha)
            def change2(doc):
                row=next(x for x in doc["commands"] if x["command"]=="audit")
                row["method_source"]="src/cora/audit.py"
                row["test_source"]="tests/nonexistent.py"
            sha=commit_json(local,".cora/assurance/capability-atlas.json",change2)
            with self.assertRaises(ValueError):
                CAP.check(local,sha)

    def test_05_physical_dod_edge_and_chronology_mutants(self):
        with tempfile.TemporaryDirectory() as t:
            local=fork(Path(t))
            def change(doc):
                next(x for x in doc["nodes"] if x["id"]=="G_CAP_SOURCE")["depends_on"].pop()
            sha=commit_json(local,".cora/contracts/dod/capability-dod.json",change)
            with self.assertRaisesRegex(ValueError,"DoD edge"):
                CAP.check(local,sha)
            # Restore the failed reticular mutation before the independent
            # documentation falsifier; otherwise a stale DoD could mask it.
            contract=local/".cora/contracts/dod/capability-dod.json"
            contract.write_bytes((ROOT/".cora/contracts/dod/capability-dod.json").read_bytes())
            g(local,"add",".cora/contracts/dod/capability-dod.json")
            g(local,"commit","-qm","restore DoD before chronology test")
            self.assertEqual(CAP.check(local)["source_status"],"PASS_SCOPED_SOURCE")
            path=local/"docs/ARCHITECTURE.md"
            text=path.read_text("utf-8").replace("## Current documentation ownership","## Unverified product ownership")
            path.write_text(text,encoding="utf-8")
            g(local,"add","docs/ARCHITECTURE.md")
            g(local,"commit","-qm","historical claim promoted to current")
            with self.assertRaisesRegex(ValueError,"current documentation ownership"):
                CAP.check(local)

    def test_06_physical_removed_workflow_and_reader_claim(self):
        with tempfile.TemporaryDirectory() as t:
            local=fork(Path(t))
            (local/".github/workflows/ci-selection.yml").unlink()
            g(local,"add","-A")
            g(local,"commit","-qm","unexpected workflow retirement")
            with self.assertRaisesRegex(ValueError,"repository inventory drift"):
                CAP.check(local)
            # No implied permission to retire it from mere source absence.
            self.assertEqual(CAP.check(ROOT)["authorization"],"NONE")

    def test_07_thousand_finite_noncompensatory_mutants(self):
        original=json.loads((ROOT/".cora/contracts/dod/capability-dod.json").read_text("utf-8"))
        seen=set()
        for family in range(10):
            for i in range(100):
                mutated=copy.deepcopy(original)
                mutated["nodes"][0]["description"] += " variant %03d" % i
                if family==0: mutated["authority"]="APPROVED"
                elif family==1: mutated["external_status"]="PASS"
                elif family==2: mutated["ci_status"]="PASSED_IN_SOURCE"
                elif family==3: next(x for x in mutated["nodes"] if x["id"]=="G_CAP_SOURCE")["depends_on"].pop()
                elif family==4: next(x for x in mutated["nodes"] if x["id"]=="G_CAP_ACCEPTED")["depends_on"].pop()
                elif family==5: next(x for x in mutated["nodes"] if x["id"]=="I_IDENTITY")["depends_on"].pop()
                elif family==6: next(x for x in mutated["nodes"] if x["id"]=="E01")["scope"]="SOURCE"
                elif family==7: next(x for x in mutated["nodes"] if x["id"]=="E02")["scope"]="SOURCE"
                elif family==8: mutated["nodes"][0]["id"]="C02"
                else: mutated["nodes"][0]["depends_on"]=["MISSING"]
                string=json.dumps(mutated,sort_keys=True)
                self.assertNotIn(string,seen)
                seen.add(string)
                with self.assertRaises(ValueError):
                    CAP.verify_dod(mutated)
        self.assertEqual(len(seen),1000)



if __name__=="__main__":
    unittest.main()
