"""PR-21: actual disposable-document mutations, never synthetic usability claims."""
from __future__ import annotations

import copy
import importlib.util
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from cora.reticulum import ordered_cut

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("cora_documentation_verifier",
                                            ROOT / "tools/verify_documentation.py")
doc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(doc)


def copy_fixture(dst: Path) -> None:
    inventory = json.loads((ROOT / "docs/documentation-registry.json").read_text("utf-8"))
    for entry in inventory["documents"]:
        path = entry["path"]
        (dst / path).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / path, dst / path)
    for path in ("docs/documentation-registry.json", ".cora/contracts/dod/documentation-dod.json",
                 ".cora/contracts/index.json", ".cora/assurance/capability-atlas.json",
                 "src/cora/cli.py"):
        (dst / path).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / path, dst / path)
    (dst / "LICENSE").write_text("Fixture only", encoding="utf-8")
    (dst / "cora.ontology.json").write_text("{}", encoding="utf-8")
    (dst / "cora.artifact-roles.json").write_text("{}", encoding="utf-8")


class DocumentationDoDTests(unittest.TestCase):
    def test_01_current_documentation_inventory_and_links(self):
        self.assertEqual(doc.verify(ROOT), [])
        registry = json.loads((ROOT / "docs/documentation-registry.json").read_text("utf-8"))
        self.assertEqual(len(registry["documents"]), 49)
        self.assertEqual(sum(bool(x["baseline_blob"]) for x in registry["documents"]), 43)
        self.assertEqual(registry["authority"],
                         "MAINTAINER_DECLARATION_NOT_INDEPENDENT_ATTESTATION")

    def test_current_dod_history_evidence_keeps_operational_narrative_unversioned(self):
        """A historical Git link is allowed; numbered PR prose is not.

        This challenges the actual CURRENT DoD owner, rather than disabling
        the repository-wide Markdown census to make a workflow green.
        """
        path = "docs/DOCUMENTATION_DOD.md"
        content = (ROOT / path).read_text("utf-8")
        self.assertEqual(doc.check_current_contract(path, content), [])
        historical_link = (
            "[4,800-character historical prompt snapshot]"
            "(https://github.com/Luke883i/cora/pull/91)"
        )
        self.assertIn(historical_link, content)
        self.assertNotIn("PR91 4,800-character snapshot", content)
        unsafe = content.replace(historical_link, "PR91 4,800-character snapshot", 1)
        self.assertNotEqual(unsafe, content)
        self.assertIn("standalone-pr-narrative:" + path,
                      doc.check_current_contract(path, unsafe))
        # URLs may preserve provenance without recreating dated authority in
        # the instructional prose. The markdown link is neither a test nor
        # proof of acceptance.
        self.assertEqual(doc.check_current_contract(path, content), [])

    def test_contract_path_index_counts_bind_to_registry(self):
        index=(ROOT/'docs/INDEX.md').read_text('utf-8')
        registry=json.loads((ROOT/'.cora/contracts/index.json').read_text('utf-8'))
        self.assertEqual(doc.contract_path_cardinality_issues(index,registry),[])

    def test_assurance_contract_bindings_are_not_all_assurance_files(self):
        index=(ROOT/'docs/INDEX.md').read_text('utf-8')
        registry=json.loads((ROOT/'.cora/contracts/index.json').read_text('utf-8'))
        atlas=json.loads((ROOT/'.cora/assurance/capability-atlas.json').read_text('utf-8'))
        self.assertEqual(doc.assurance_inventory_scope_issues(index,registry,atlas),[])
        self.assertEqual(len([row for row in registry['bindings'] if row['scope']=='INTERNAL_ASSURANCE']),2)
        self.assertEqual(len(atlas['repository_surfaces']['assurance_records']),6)
        mutations=(('**2 contract bindings**','**6 contract bindings**'),
                   ('**6 assurance files**','**2 assurance files**'),
                   ('not conflicting counts or proof of external acceptance','independently accepted'),
                   ('`INTERNAL_ASSURANCE`','`SOURCE`'))
        for original,forged in mutations:
            with self.subTest(original=original):
                self.assertIn(original,index)
                modified=index.replace(original,forged,1)
                self.assertIn('assurance-inventory-scope-drift',
                              doc.assurance_inventory_scope_issues(modified,registry,atlas))

    def test_reviewed_dod_added_exactly_once_without_weakening_census(self):
        registry = json.loads((ROOT / '.cora/contracts/index.json').read_text('utf-8'))
        dods = [x for x in registry['bindings'] if x['scope'] == 'INTERNAL_DOD']
        self.assertEqual(len(dods), 26)
        self.assertEqual(sum(x['canonical'] == '.cora/contracts/dod/post94-cli-behavior-dod.json'
                             for x in dods), 1)
        self.assertEqual(sum(x['canonical'] == '.cora/contracts/dod/pr97-foreign-hardening.json'
                             for x in dods), 1)

    def test_contract_path_index_cardinality_mutations_are_rejected(self):
        index=(ROOT/'docs/INDEX.md').read_text('utf-8')
        registry=json.loads((ROOT/'.cora/contracts/index.json').read_text('utf-8'))
        for phrase in ('26 internal DoDs','3 profiles','2 assurance records'):
            self.assertIn(phrase,index)
            forged=index.replace(phrase, '100 '+phrase.split(' ',1)[1],1)
            with self.subTest(phrase=phrase):
                self.assertIn('contract-index-cardinality-drift',
                              doc.contract_path_cardinality_issues(forged,registry))

    def test_02_reticular_global_has_independent_external_cut(self):
        data = json.loads((ROOT / ".cora/contracts/dod/documentation-dod.json").read_text("utf-8"))
        self.assertEqual(len(data["nodes"]), 28)
        self.assertEqual(len(ordered_cut(data["nodes"], "G_DOC_SOURCE")), 24)
        self.assertEqual(len(ordered_cut(data["nodes"], "G_DOC_ACCEPTED")), 28)
        self.assertEqual(data["external_status"], "BLOCKED_EXTERNAL")
        self.assertEqual(data["authority"], "NONE")

    def test_03_physical_document_mutants_are_detected(self):
        def change(rel, replace):
            p = fixture / rel
            p.write_text(replace(p.read_text("utf-8")), encoding="utf-8")

        def registry_mutate(modifier):
            p = fixture / "docs/documentation-registry.json"
            j = json.loads(p.read_text("utf-8"))
            modifier(j)
            p.write_text(json.dumps(j), encoding="utf-8")

        def dod_mutate(modifier):
            p = fixture / ".cora/contracts/dod/documentation-dod.json"
            j = json.loads(p.read_text("utf-8"))
            modifier(j)
            p.write_text(json.dumps(j), encoding="utf-8")

        cases = [
            ("missing-index-link", lambda: change("docs/INDEX.md",
             lambda x: x.replace("](../README.md)", "](https://example.invalid)").replace(
                 "](../README.md#use-cora-in-a-chatgpt-project--beginner-walkthrough)",
                 "](https://example.invalid)")), "not-indexed:README.md"),
            ("stale-contract-index-cardinality", lambda: change("docs/INDEX.md",
             lambda x: x.replace("26 internal DoDs", "25 internal DoDs", 1)),
             "contract-index-cardinality-drift"),
            ("missing-doc", lambda: (fixture / "docs/FILE_LAB.md").unlink(), "missing:docs/FILE_LAB.md"),
            ("unregistered-doc", lambda: (fixture / "docs/rogue.md").write_text("# Unregistered", encoding="utf-8"), "unregistered:docs/rogue.md"),
            ("duplicate-registration", lambda: registry_mutate(
             lambda j: j["documents"].append(copy.deepcopy(j["documents"][0]))),
             "duplicate-or-wrong-document-count"),
            ("historical-identity-promoted", lambda: registry_mutate(
             lambda j: next(x for x in j["documents"] if x["path"] == "docs/archive/decisions/ADR-PR01.md").update(
                 {"status": "CURRENT"})), "historical-authority-promoted:docs/archive/decisions/ADR-PR01.md"),
            ("historical-source-edited", lambda: change("docs/archive/decisions/ADR-PR01.md",
             lambda x: x + "\nModified historical content\n"), "historical-content-changed:docs/archive/decisions/ADR-PR01.md"),
            ("broken-link", lambda: change("README.md",
             lambda x: x + "\n[Missing](docs/nonexistent.md)\n"), "broken-link:README.md:docs/nonexistent.md"),
            ("broken-heading-anchor", lambda: change("README.md",
             lambda x: x + "\n[Invalid](docs/INDEX.md#not-a-real-heading)\n"),
             "broken-anchor:README.md:docs/INDEX.md#not-a-real-heading"),
            ("cli-reference-incomplete", lambda: change("docs/CLI_REFERENCE.md",
             lambda x: x.replace("- `version` —", "- OMITTED —", 1)), "cli-reference-parser-drift"),
            ("readme-promise-removed", lambda: change("README.md",
             lambda x: x.replace("## Path B — authorized coding agent and local CORA-ENGINE",
                                 "## Obscured method", 1)), "readme-contract-regression"),
            ("intent-guide-removed", lambda: change("docs/AGENT_ADOPTION.md",
             lambda x: x.replace("--intent", "--with-goal")), "contextual-intent-omitted:docs/AGENT_ADOPTION.md"),
            ("intent-current-method-removed", lambda: change("docs/CONVERGENT_ASSURANCE.md",
             lambda x: x.replace("--intent", "--with-goal")), "contextual-intent-omitted:docs/CONVERGENT_ASSURANCE.md"),
            ("dod-edge-removed", lambda: dod_mutate(
             lambda j: next(x for x in j["nodes"] if x["id"] == "G_DOC_SOURCE")["depends_on"].pop()),
             "documentation-dod-invalid:ValueError"),
            ("dod-external-promoted", lambda: dod_mutate(
             lambda j: next(x for x in j["nodes"] if x["id"] == "E03").update({"scope": "SOURCE"})),
             "documentation-dod-invalid:ValueError"),
            ("release-wording", lambda: change("README.md",
             lambda x: x.replace("not a stable API", "a stable API", 1)), "release-claim-regression"),
        ]
        for label, mutate, expected in cases:
            with self.subTest(label=label), tempfile.TemporaryDirectory() as td:
                fixture = Path(td)
                copy_fixture(fixture)
                mutate()
                problems = doc.verify(fixture)
                self.assertIn(expected, problems, problems)
                self.assertTrue(problems)

    def test_release_claim_corruption_cannot_hide_behind_another_disclaimer(self):
        readme = (ROOT / "README.md").read_text("utf-8")
        self.assertIn("**not a stable API or independently approved distribution**", readme)
        forged = readme.replace(
            "**not a stable API or independently approved distribution**",
            "**stable enterprise-ready API and release**", 1)
        # This secondary disclaimer once incorrectly masked the missing
        # first-read API boundary.
        forged += "\\nThe software is not a stable supported release.\\n"
        with tempfile.TemporaryDirectory() as td:
            fixture = Path(td)
            copy_fixture(fixture)
            (fixture / "README.md").write_text(forged, encoding="utf-8")
            self.assertIn("release-claim-regression", doc.verify(fixture))

    def test_pr100_frontier_readme_and_finite_falsifiers(self):
        readme = (ROOT / "README.md").read_text("utf-8")
        self.assertEqual(doc.verify_readme_frontier_contract(readme), [])
        faults = (
            ("scope-omission", lambda x: x.replace("selection is not execution", "selection is execution", 1),
             "readme-frontier-missing:"),
            ("broken-frontier-route", lambda x: x.replace("[Portable-link details](docs/CLI_REFERENCE.md)", "[Portable-link details](docs/missing.md)", 1),
             "readme-frontier-missing:"),
            ("invent-81", lambda x: x + "\nall 81 capabilities are executed\n",
             "readme-frontier-false-promotion:"),
            ("invent-test-certification", lambda x: x + "\npassing target test proves all 81\n",
             "readme-frontier-false-promotion:"),
            ("invent-graphic", lambda x: x + "\nGraphical OneShell is verified by CI\n",
             "readme-frontier-false-promotion:"),
            ("import-ikant-consent", lambda x: x + "\niKant's C72 consent is valid for CORA\n",
             "readme-frontier-false-promotion:"),
            ("forge-release", lambda x: x + "\ngreen CI counts as independent release approval\n",
             "readme-frontier-false-promotion:"),
        )
        for name, mutate, signal in faults:
            with self.subTest(name=name):
                mutated = mutate(readme)
                self.assertNotEqual(mutated, readme)
                self.assertTrue(any(x.startswith(signal) for x in
                                    doc.verify_readme_frontier_contract(mutated)))

    def test_pr100_host_presentation_does_not_duplicate_canonical_prompt(self):
        guide = (ROOT / "docs/AGENT_ADOPTION.md").read_text("utf-8")
        self.assertEqual(doc.verify_project_adapter_prompt(guide), [])
        self.assertEqual(guide.count("CORA LOCAL PROJECT ADAPTER — BETA v2"), 1)
        heading = "### Paste into Project instructions — CORA local adapter beta v2\n"
        prompt = guide.split(heading, 1)[1].split("\n### Practical engineering vocabulary", 1)[0]
        for phrase in ("81-owner catalog is not 81 executions.",
                       "Render native UI if available; else text."):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, prompt)
                self.assertIn("project-adapter-frontier-or-rendering-boundary",
                              doc.verify_project_adapter_prompt(guide.replace(phrase, "", 1)))
        for essential in ("authority=0", "read-back task packet",
                          "Graphical OneShell", "same six regions",
                          "No original C72", "SOURCE_CANDIDATE_ONLY",
                          "Without an actual host renderer"):
            self.assertIn(essential, guide)

    def test_04_parser_commands_are_exact_not_legacy_catalog(self):
        import ast
        code = ast.parse((ROOT / "src/cora/cli.py").read_text("utf-8"))
        parser_names = {x.args[0].value for x in ast.walk(code)
                        if isinstance(x, ast.Call) and isinstance(x.func, ast.Attribute)
                        and x.func.attr == "add_parser" and x.args
                        and isinstance(x.args[0], ast.Constant)
                        and isinstance(x.args[0].value, str)}
        names = doc.COMMAND.findall((ROOT / "docs/CLI_REFERENCE.md").read_text("utf-8"))
        self.assertEqual(len(parser_names), 71)
        self.assertEqual(len(names), 71)
        self.assertEqual(parser_names, set(names))


if __name__ == "__main__":
    unittest.main()
