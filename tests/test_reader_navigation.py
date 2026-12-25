"""Finite 1,000-vector editorial/reader-target falsification on the current README.

Ten deliberately chosen risk families * 100 distinct lexical counterexamples;
not a thousand humans, independently maintained repositories, or semantic proofs.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import random
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "cora_doc_navigation_verifier", ROOT / "tools/verify_documentation.py")
DOC = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(DOC)


def mutation(text: str, old: str, new: str) -> str:
    if text.count(old) < 1:
        raise AssertionError("adversarial source anchor absent: " + old)
    return text.replace(old, new, 1)


def adversarial_case(readme: str, family: int, variant: int) -> tuple[str, str]:
    suffix = f"case-{family:02d}-{variant:03d}"
    if family == 0:
        return mutation(readme, "[MIT](LICENSE)",
                        f"[Closed-{suffix}](LICENSE)"), "navigation-first-screen:"
    if family == 1:
        return mutation(readme, "**Recommended use:**",
                        f"**Auto-fix marketing {suffix}:**"), "navigation-first-screen:"
    if family == 2:
        return mutation(readme, "**Audience and conditions:**",
                        f"**Unrestricted-use-{suffix}:**"), "navigation-first-screen:"
    if family == 3:
        return mutation(readme, "**Product:** [Evidence limits]",
                        f"**Product-{suffix}:** [Evidence limits]"), "navigation-lenses-duplicated-or-reordered"
    if family == 4:
        return mutation(readme, "**Decision rights are external:**",
                        f"<details><summary>{suffix}</summary></details>\n\n**Decision rights are external:**"), "navigation-competing-catalog"
    if family == 5:
        return (mutation(readme,
                        "**First-time user:** [Getting started](docs/GETTING_STARTED.md)",
                        f"**First-time user:** [wrong journey](docs/NONEXISTENT-{suffix}.md)"),
                        "navigation-reader-route:First-time user")
    if family == 6:
        return (mutation(readme,
                        "**Coding assistant or reviewer:** [Agent adoption](docs/AGENT_ADOPTION.md)",
                        f"**Coding assistant or reviewer:** [wrong agent guide](docs/NONEXISTENT-{suffix}.md)"),
                        "navigation-reader-route:Coding assistant or reviewer")
    if family == 7:
        return (mutation(readme, "[Engine \x60src/cora/\x60](src/cora/)",
                        f"engine [\x60unrelated-{suffix}\x60](src/not-a-cora-package-{suffix}/)"),
                        "navigation-lens-target:Software:src/cora/")
    if family == 8:
        return (mutation(readme, "**Decision rights are external:**",
                        f"**Self-issued authority {suffix}:**"),
                        "navigation-critical-boundary:**Decision rights are external:**")
    if family == 9:
        return (readme + f"\nCORA automatically approves merges for {suffix}.\n",
                "navigation-authority-promotion")
    raise AssertionError("unsupported mutation family")


class ProgressiveDocumentationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = (ROOT / "README.md").read_text("utf-8")

    def test_pr61_compatibility_anchor_is_explicit_and_falsifiable(self):
        """Stable local links may outlive PR-centric visible headings."""
        x = '<a id="legacy-pr-anchor"></a>\n## Current owner and interface\n'
        self.assertIn("legacy-pr-anchor", DOC.heading_slugs(x))
        self.assertIn("current-owner-and-interface", DOC.heading_slugs(x))
        forged = '<a id="legacy-pr-anchor" onclick="approve()"></a>\n## Current owner\n'
        self.assertNotIn("legacy-pr-anchor", DOC.heading_slugs(forged))
        alias = '<a id="use-cora-in-a-chatgpt-project--beginner-walkthrough"></a>'
        title = "## Path A — Use CORA in a ChatGPT Project — beginner walkthrough"
        self.assertIn(alias + "\n" + title, self.readme)
        self.assertIn("path-a--use-cora-in-a-chatgpt-project--beginner-walkthrough", DOC.heading_slugs(self.readme))
        self.assertIn("use-cora-in-a-chatgpt-project--beginner-walkthrough", DOC.heading_slugs(self.readme))
        self.assertNotIn("use-cora-in-a-chatgpt-project--beginner-walkthrough",
                         DOC.heading_slugs(self.readme.replace(alias, "", 1)))

    def test_pr61_complete_markdown_census_and_current_document_contract(self):
        """49/49 documented Git blobs; machine reader proxy, not human evaluation."""
        report = DOC.census_markdown(ROOT)
        self.assertEqual(report["schema"], "cora-markdown-census/1")
        self.assertEqual(report["status"], "PASS_SCOPED", report["errors"])
        self.assertEqual(report["authority"], "NONE")
        self.assertEqual(report["external_acceptance"], "BLOCKED_EXTERNAL")
        self.assertEqual(report["counts"]["markdown"], 49)
        self.assertEqual(report["counts"]["active"], 32)
        self.assertEqual(report["counts"]["historical"], 17)
        self.assertEqual(report["counts"]["missing_current_contracts"], 0)
        self.assertEqual(report["counts"]["broken_local_links"], 0)
        self.assertEqual(len(report["documents"]), 49)
        self.assertTrue(all(row["original_git_blob"] and row["source_parity"]
                            for row in report["documents"]))
        self.assertTrue(all(row["lifecycle"] == "ARCHIVAL_NON_NORMATIVE"
                            for row in report["documents"] if row["status"] == "HISTORICAL"))

    def test_pr61_reader_and_link_counterexamples(self):
        """Positive control permits typography; negative claims do not self-certify."""
        source = (ROOT/"docs/GETTING_STARTED.md").read_text("utf-8")
        check = DOC.check_current_contract
        self.assertEqual(check("docs/GETTING_STARTED.md", source), [])
        for mutated in (
            source.replace("**Limits:**", "**Certified:**", 1),
            source.replace("**Evidence:**", "**Marketing:**", 1),
            source + "\nCORA automatically approves merges.\n",
            source.replace("**Current scope:**", "**Historical authority:**", 1),
        ):
            self.assertTrue(check("docs/GETTING_STARTED.md", mutated))
        benign = source.replace("**Operational use:**", "**Operational use:** ", 1)
        self.assertEqual(check("docs/GETTING_STARTED.md", benign), [])
        bad = DOC.census_markdown(ROOT, overrides={
            "docs/GETTING_STARTED.md": source+"\n[broken](NONEXISTENT-PR61.md)\n"})
        self.assertEqual(bad["status"], "REFUTED")
        self.assertTrue(any("broken-link:" in x for x in bad["errors"]))
        self.assertTrue(any("worktree-git-parity:" in x for x in bad["errors"]))

    def test_baseline_completeness_and_single_frontdoor(self):
        self.assertEqual(DOC.verify_progressive_readme(self.readme), [])
        self.assertEqual(DOC.verify(ROOT), [])
        self.assertEqual(len(DOC.NAVIGATION_LENSES), 5)
        self.assertEqual(len(DOC.NAVIGATION_READERS), 5)
        # Physical line count is not the evidence threshold for readability.
        self.assertIn("## Final Experimental Baseline", self.readme)
        self.assertEqual(DOC.verify_readme_semantics(self.readme, root=ROOT), [])
        self.assertNotIn("<details>", self.readme)
        self.assertIn("[MIT](LICENSE)", self.readme)


    def test_reader_coherence_resists_mediocre_compositions(self):
        """Cross-section omissions, duplicate narrative and benign alternatives."""
        source = self.readme
        check = DOC.verify_readme_reader_coherence
        self.assertEqual(check(source), [])
        anatomy = source.split("**Repository anatomy:**", 1)[1].split("**Why it matters:**", 1)[0]
        example = source.split("### Example prompts", 1)[1].split("**1.", 1)[0]
        output = next(line for line in source.splitlines() if "Read the JSON dossier" in line)
        duplicate = next(line for line in source.splitlines() if line.startswith("**CORA supports"))
        bad = (
            (source.replace(anatomy, "", 1) + anatomy, "reader-coherence-early-anatomy"),
            (source.replace("1,005.037", "1,005.038", 1), "reader-coherence-early-anatomy"),
            (source.replace(example, "Use CORA for everything.\n", 1), "reader-coherence-lifecycle-order"),
            (source.replace("Persist an issue", "Agree who can create/close issues", 1), "reader-coherence-generic-lifecycle"),
            (source.replace("invalid input and restart", "routine activity", 1), "reader-coherence-lifecycle-evidence:Development"),
            (source.replace(output, "Inspect the result.", 1), "reader-coherence-one-run-output"),
            (source + "\n\n" + duplicate + "\n", "reader-coherence-duplicate-prose"),
        )
        for candidate, issue in bad:
            self.assertNotEqual(candidate, source)
            self.assertIn(issue, check(candidate))
        for candidate in (source.replace("invalid input and restart", "rejected input and reboot", 1),
                          source.replace("Read the JSON dossier", "Inspect the JSON dossier", 1),
                          source.replace("| 66 | 1,005.037 |", "|   66   |   1,005.037   |", 1),
                          source.replace("[Getting started]", "[Start here]", 1)):
            self.assertEqual(check(candidate), [])
        first_task = next(line for line in source.splitlines() if line.startswith("**First message:**"))
        for candidate, issue in (
            (source.replace(first_task, "**First message:** Use CORA for everything.", 1), "reader-coherence-first-task"),
            (source.replace(first_task, first_task + " Commit immediately.", 1), "reader-coherence-first-task-promotion"),
            (source.replace(output, output + " The JSON dossier authorizes merge.", 1), "reader-coherence-result-promotion"),
            (source.replace("Git evidence (12)", "Git evidence (13)", 1), "reader-coherence-core-inventory"),
            (source + "\n\n" + duplicate.replace("Operators", "Expert operators", 1) + "\n", "reader-coherence-near-duplicate-prose"),
        ):
            self.assertNotEqual(candidate, source)
            self.assertIn(issue, check(candidate))
        alternate = ("**First message:** Analyze the product, software and repository before changes. "
                     "Map consumers and history, collect evidence, identify gaps and next checks. "
                     "Recommend complete Git history. Comprehensive One-Run only with an authorized runner. No writes.")
        self.assertNotEqual(first_task, alternate)
        self.assertEqual(check(source.replace(first_task, alternate, 1)), [])
        nav = DOC.verify_progressive_readme
        self.assertEqual(nav(source.replace("[Getting started]", "[Start here]", 1)), [])
        self.assertEqual(nav(source.replace(" · [Architecture](docs/ARCHITECTURE.md). **Product:**",
                                           " ·\n[Architecture](docs/ARCHITECTURE.md). **Product:**", 1)), [])
        # Independent measurement from the pinned original Git tree; no
        # self-consistent README numbers or fabricated family totals suffice.
        import subprocess
        from collections import Counter
        tree = subprocess.check_output(["git", "-C", str(ROOT), "ls-tree", "-r", "-l",
                                       "f650a27e05c5c5aba213ae99e7e8e232dc8c0d44"], text=True)
        totals = Counter()
        for line in tree.splitlines():
            metadata, path = line.split("\t", 1)
            size = int(metadata.split()[-1])
            group = "core" if path.startswith("src/cora/") else "tools" if path.startswith("tools/") else "support"
            totals[group + "_files"] += 1
            totals[group + "_bytes"] += size
        self.assertEqual([(totals[k+"_files"], totals[k+"_bytes"]) for k in ("core", "tools", "support")],
                         [(66, 1005037), (24, 458869), (273, 4421141)])

    def test_core_family_table_matches_canonical_atlas(self):
        import re
        from collections import Counter
        atlas = json.loads((ROOT / ".cora/assurance/capability-atlas.json").read_text("utf-8"))
        names = {"Git evidence": "git-evidence", "Workflow": "workflow-governance",
                 "Method synthesis": "method-synthesis", "Forensics/debt": "forensic-debt",
                 "Maintenance": "controlled-maintenance", "Agent/DevOps": "agent-devops",
                 "ZIP/runtime": "zip-runtime", "Finite models": "finite-models"}
        expected = Counter(c["family"] for c in atlas["commands"])
        section = self.readme.split("## Engineering map", 1)[1].split("\n## ", 1)[0]
        rows = re.findall(r"(?m)^\|\s*([^|\n]+?)\s+\(([0-9]+)\)\s*\|", section)
        self.assertEqual(len(rows), len(names))
        self.assertEqual({names[n.strip()]: int(k) for n, k in rows}, dict(expected))
        self.assertEqual(sum(expected.values()), 71)

    def test_public_readme_claims_and_routes_cannot_hide_in_comments(self):
        """A visible claim must not be discharged by hidden source text."""
        src = self.readme
        cases = (
            ("The default does not execute arbitrary target tests",
             "readme-semantic-required-truth:"),
            ("**External acceptance remains `BLOCKED_EXTERNAL`**",
             "readme-semantic-required-truth:"),
            ("**Open source license:**", "navigation-first-screen:"),
            ("**First-time user:** [Getting started](docs/GETTING_STARTED.md)",
             "navigation-reader-route:"),
        )
        for phrase, prefix in cases:
            with self.subTest(phrase=phrase):
                hidden = mutation(src, phrase, "<!-- " + phrase + " -->")
                self.assertNotEqual(src, hidden)
                self.assertTrue(any(x.startswith(prefix) for x in
                                    DOC.verify_progressive_readme(hidden)))
        # Ordinary maintainer notes need not be public; visible routes survive.
        self.assertEqual(DOC.verify_progressive_readme(
            src + "\n<!-- maintainer note -->\n"), [])
        self.assertEqual(DOC.markdown_links(
            "[visible](guide.md)\n<!-- [hidden](missing.md) -->"), ["guide.md"])
        self.assertEqual(DOC.markdown_links(
            "<!-- [hidden](missing.md)\n[also hidden](other.md)"), [])

    def test_decision_research_boundary(self):
        """The claim is a research orientation, not a proof of benefits."""
        self.assertEqual(DOC.verify_multichannel_intro(self.readme), [])
        changes = (
            ("CORA supports justified engineering decisions under incomplete information.",
             "CORA guarantees correct engineering decisions.", "cto-intro-missing:identity"),
            ("Evidence-acquisition efficiency and human decision benefits remain unmeasured",
             "Evidence-acquisition efficiency and human decision benefits are proved",
             "cto-research-decision-boundary"),
            ("priority never removes a necessary obligation", "priority removes a necessary obligation",
             "cto-research-decision-boundary"),
        )
        for old, new, fault in changes:
            with self.subTest(fault=fault):
                changed = self.readme.replace(old, new, 1)
                self.assertNotEqual(changed, self.readme)
                self.assertIn(fault, DOC.verify_multichannel_intro(changed))
        # A disclaimer elsewhere does not repair the missing local boundary.
        clause = "priority never removes a necessary obligation"
        displaced = self.readme.replace(clause, "priority can remove necessary obligations", 1)
        displaced += "\n" + clause + "\n"
        self.assertIn("cto-research-decision-boundary", DOC.verify_multichannel_intro(displaced))
        cosmetic = self.readme.replace("**Why it matters:**", "*Why it matters:*", 1)
        self.assertEqual(DOC.verify_multichannel_intro(cosmetic), [])

    def test_multichannel_intro_adversarial_and_harmless_edits(self):
        """Fail closed on identity, audience, evidence and release while allowing styling."""
        self.assertEqual(DOC.verify_multichannel_intro(self.readme), [])
        cosmetic = self.readme.replace("**Why it matters:**", "*Why it matters:*", 1)
        self.assertEqual(DOC.verify_multichannel_intro(cosmetic), [])
        cases = (
            ("identity", "Continuous Ontological Repository Assurance", "unidentified audit"),
            ("value", "Engineering evidence for AI-assisted software changes.", "vague confidence"),
            ("claim", "the proposed change", "an unrelated sales funnel"),
            ("provenance", "the source evidence", "unverified prose"),
            ("negative", "tests or counterexamples", "marketing claims"),
            ("unknown", "the work still needed", "automated certificate"),
            ("product", "**Product**", "**Ad content**"),
            ("software", "**software**", "**marketing**"),
            ("repository", "**repository**", "**brochure**"),
            ("permissions", "not a coding agent", "an autonomous coding agent"),
            ("audience", "**Audience and conditions:**", "**No conditions:**"),
            ("version", "not a stable API or independently approved distribution", "stable commercial release"),
        )
        for label, before, after in cases:
            with self.subTest(label=label):
                self.assertIn(before, self.readme)
                mutant = self.readme.replace(before, after, 1)
                self.assertTrue(DOC.verify_multichannel_intro(mutant),
                                "false negative: " + label)

    def test_readme_mode_map_standard_and_unusual_research_lenses(self):
        """Source-only editorial gates; no assumption that real beginner used it."""
        readme = self.readme
        from tools.verify_documentation import verify_readme_semantics, verify_contract_to_application_readme
        self.assertEqual(verify_readme_semantics(readme), [])
        self.assertEqual(verify_contract_to_application_readme(readme), [])
        self.assertNotIn("**CORA (Continuous Ontological Repository Assurance)**", readme)
        self.assertLess(readme.index("## Path A — Use CORA in a ChatGPT Project"),
                        readme.index("## Path B — authorized coding agent"))
        self.assertLess(readme.index("## Path B — authorized coding agent"),
                        readme.index("## What works today"))
        candidates = (
            ("**Engineering evidence for AI-assisted software changes.**", "A self-approving autonomous engineer"),
            ("Executable outside ChatGPT Project, not a third chat mode.", "ChatGPT Project directly runs code"),
            ("With no runner, this path is `NOT_RUN`", "Without a runner this is PASS_SCOPED"),
            ("**does not certify compliance**", "certifies compliance"),
            ("contradicted receipts", "silent receipts"),
        )
        for valid, bad in candidates:
            with self.subTest(invariant=valid):
                self.assertIn(valid, readme)
                forged = readme.replace(valid, bad, 1)
                self.assertTrue(verify_readme_semantics(forged) or verify_contract_to_application_readme(forged) or DOC.verify_multichannel_intro(forged))

    def test_pr88_multiscale_product_software_repository_adversarial_matrix(self):
        """9 scopes x 3 false variants + cross-plane controls, not target runs.

        Derived from the contract-first, multiscale and receipt/authority
        distinctions of From Intent to Evidence, not a normative standard.
        """
        check = DOC.verify_readme_multiscale_contract
        src = self.readme
        self.assertEqual(check(src), [])
        matrix = {
            "GLOBAL_PRODUCT": (
                "CI green certifies target product", "PASS_SCOPED proves product acceptance",
                "source receipt approves production readiness"),
            "GLOBAL_SOFTWARE": (
                "CORA-ENGINE autonomously implements customer features",
                "CORA-ENGINE independently writes product features",
                "CORA-ENGINE automatically creates application code"),
            "GLOBAL_REPOSITORY": (
                "Repository CI approves deployment automatically",
                "Repository CI authorizes release automatically",
                "Repository CI merges pull requests automatically"),
            "INTERMEDIATE_PRODUCT": (
                "A proposed user outcome is completed product acceptance",
                "A proposed user outcome becomes verified product acceptance",
                "A proposed user outcome constitutes independent product acceptance"),
            "INTERMEDIATE_SOFTWARE": (
                "ChatGPT Project runs CORA-ENGINE inside the chat",
                "ChatGPT Project executes CORA-ENGINE on an uploaded ZIP",
                "ChatGPT Project installs CORA-ENGINE without a runner"),
            "INTERMEDIATE_REPOSITORY": (
                "CORA source ZIP preserves full original Git history",
                "CORA source ZIP includes actual Git ancestry",
                "CORA source ZIP proves authenticated commit history"),
            "LOCAL_PRODUCT": (
                "The browser screenshot proves durable database state",
                "The browser screenshot certifies role-based access",
                "The browser screenshot authenticates product correctness"),
            "LOCAL_SOFTWARE": (
                "A simulated 10k model is a completed browser security test",
                "A simulated 10k model proves real target execution",
                "A simulated 10k model certifies native behavior"),
            "LOCAL_REPOSITORY": (
                "A Git SHA authenticates an independent reviewer",
                "A Git SHA certifies the human approver",
                "A Git SHA approves release authorization"),
        }
        insertion_points = {
            "GLOBAL": "**Why it matters:**",
            "INTERMEDIATE": "## Path B — authorized coding agent and local CORA-ENGINE",
            "LOCAL": "**Micro-example — three evidence planes:**",
        }
        count = 0
        for cell, false_claims in matrix.items():
            plane = cell.split("_", 1)[0]
            anchor = insertion_points[plane]
            self.assertIn(anchor, src)
            for claim in false_claims:
                with self.subTest(cell=cell, claim=claim):
                    mutant = src.replace(anchor, anchor + "\n\n" + claim + ".", 1)
                    self.assertIn("readme-multiscale-false-promotion:" + cell,
                                  check(mutant))
                    count += 1
        self.assertEqual(count, 27)
        # Contradictions in two independent planes must NOT cancel each other.
        for a, b in (("GLOBAL_PRODUCT", "LOCAL_REPOSITORY"),
                     ("INTERMEDIATE_SOFTWARE", "LOCAL_PRODUCT"),
                     ("GLOBAL_REPOSITORY", "INTERMEDIATE_PRODUCT")):
            mutant = src + "\n" + matrix[a][0] + ". " + matrix[b][0] + ".\n"
            findings = check(mutant)
            self.assertIn("readme-multiscale-false-promotion:" + a, findings)
            self.assertIn("readme-multiscale-false-promotion:" + b, findings)
        # Harmless style changes and preserved uncertainty are accepted.
        equivalent = src.replace("**Why it matters:**", "*Why it matters:*", 1)
        self.assertEqual(check(equivalent), [])
        for cell, required in DOC.README_MULTISCALE_REQUIRED.items():
            with self.subTest(omission=cell):
                changed = src.replace(required[-1], "UNVERIFIED_OMISSION")
                self.assertIn("readme-multiscale-omission:" + cell, check(changed))


    def test_universal_scope_definitions_and_independent_negative_oracles(self):
        """Source-level category boundaries; not proof of product or ISO conformance."""
        doc = self.readme
        self.assertIn("### Product, software and repository", doc)
        intro = doc.split("### Product, software and repository", 1)[1].split(
            "## First five minutes", 1)[0]
        for item in (
            "| **Product** | An offering or service",
            "| **Software** | Executable code",
            "| **Repository** | Version-controlled code",
            "**Relationship:** requirements shape software",
            "**For CORA:** **Product** = engineering assurance",
            "[Component ownership](docs/ARCHITECTURE.md#three-non-equivalent-boundaries)",
        ):
            with self.subTest(item=item):
                self.assertIn(item, intro)
        for url in (
            "https://www.iso.org/standard/72089.html",
            "https://www.iso.org/standard/90219.html",
            "https://www.iso.org/standard/78176.html",
            "https://csrc.nist.gov/pubs/sp/800/218/final",
        ):
            with self.subTest(url=url):
                self.assertIn(url, doc)
        from tools.verify_documentation import verify_readme_multiscale_contract
        self.assertEqual(verify_readme_multiscale_contract(doc), [])
        false_claims = (
            ("GLOBAL_PRODUCT", "A Git commit proves product acceptance."),
            ("GLOBAL_SOFTWARE", "Committed source equals running software."),
            ("GLOBAL_REPOSITORY", "Repository source is the deployed runtime."),
        )
        for boundary, false_claim in false_claims:
            with self.subTest(boundary=boundary):
                errors = verify_readme_multiscale_contract(doc + "\n" + false_claim)
                self.assertIn("readme-multiscale-false-promotion:" + boundary, errors)
        from tools.verify_documentation import verify_multichannel_intro
        for name, marker in (("product", "| **Product** |"),
                             ("software", "| **Software** |"),
                             ("repository", "| **Repository** |")):
            with self.subTest(general_definition=name):
                mutant = doc.replace(marker, "| **Unspecified** |", 1)
                self.assertIn("cto-intro-general-definition-missing:" + name,
                              verify_multichannel_intro(mutant))
        benign = doc.replace("| --- | --- |", "| :--- | :--- |", 1)
        self.assertEqual(verify_readme_multiscale_contract(benign), [])

    def test_engineering_method_semantic_falsifiers(self):
        """Source citations and scientific/quantitative boundaries, not mere spellings."""
        self.assertEqual(DOC.verify_development_method_readme(self.readme), [])
        cases = (
            ("intention", "natural-language intent", "unexplained magic"),
            ("backward", "AND-dependency graph", "weighted confidence average"),
            ("unknown", "unknown prerequisite", "closed prerequisite"),
            ("files", "content-addressed blobs", "untracked output"),
            ("revision", "New source SHA", "any old HEAD"),
            ("seed", "seeded combinations", "unbounded sample"),
            ("oracle", "separate expected-result rule", "self grading oracle"),
            ("physical", "physical mutation testing", "imaginary mutation testing"),
            ("survivor", "surviving and inconclusive", "all passes"),
            ("bounded", "fixed scenario catalog and final window", "all possible scenarios"),
            ("convergence", "not proof of complete correctness", "guarantees perfection"),
            ("stagnation", "no-progress rounds", "infinite retries"),
            ("next", "does not predict N", "predicts every round"),
            ("ictc", "[ICTC](https://github.com/Luke883i/ictc)", "unlinked target"),
            ("teddy", "[Teddy](https://github.com/Luke883i/teddy)", "unsupported target"),
            ("ikant", "[iKant_EDU](https://github.com/Luke883i/iKant_EDU)", "missing target"),
            ("runtime-scope", "HTTP/SQLite", "full universal runtime"),
            ("source-scope", "source/UX verification", "certified human UX"),
            ("consumer", "unknown consumers", "verified unused consumers"),
            ("reversibility", "reversible repository contraction", "automatic safe deletion"),
            ("owners", "Source histories and native pilot evidence have distinct owners", "All evidence belongs to one product"),
            ("qualification", "CORA did not independently certify these products", "CORA certified every product"),
        )
        heading = self.readme.index("## How CORA works")
        tail = self.readme[heading:]
        for label, old, new in cases:
            with self.subTest(label=label):
                self.assertIn(old, tail)
                mutant = self.readme[:heading] + tail.replace(old, new)  # all occurrences; no unchanged duplicate witness
                self.assertTrue(DOC.verify_development_method_readme(mutant),
                                "false negative: " + label)
        benign = self.readme.replace(
            "**2. Change one coherent unit.**", "**2. Change one coherent unit.**  ", 1)
        self.assertEqual(DOC.verify_development_method_readme(benign), [])

    def test_application_contract_phase_gates_and_real_era_examples(self):
        """Check root-to-guide transfer without pretending the game executed."""
        self.assertEqual(DOC.verify_contract_to_application_readme(self.readme), [])
        guide = (ROOT / "docs/CONTINUOUS_DEVELOPMENT.md").read_text("utf-8")
        index = (ROOT / "docs/INDEX.md").read_text("utf-8")
        arch = (ROOT / "docs/ARCHITECTURE.md").read_text("utf-8")
        self.assertEqual(DOC.verify_compact_document_bridge(guide, index, arch), [])
        root_cases = (
            ("agent", "[agent adoption](docs/AGENT_ADOPTION.md)"),
            ("method", "[R1–R4 DoD](docs/DOD_PR20_CONVERGENCE.md)"),
            ("intent", "--contextual --intent"),
            ("replay", "The same intent is required for replay"),
            ("tests", "Run real tests and obtain independent review separately."),
            ("agent authority", "does not independently write a feature"),
            ("game boundary", "not an already delivered game"),
            ("browser", "genuine browser tests"),
        )
        for label, phrase in root_cases:
            with self.subTest(label=label):
                self.assertIn(phrase, self.readme)
                candidate = self.readme.replace(phrase, "UNTRACED-" + label, 1)
                self.assertTrue(DOC.verify_contract_to_application_readme(candidate))
        guide_cases = (
            "SQLite with versioned schema migrations",
            "reporters create actions", "reviewers may verify closure",
            "actual test receipts on the final PR", "REPLAN_STALLED_REPORTS",
            "not a universal", "independent reviewer",
        )
        for phrase in guide_cases:
            with self.subTest(guide_phrase=phrase):
                self.assertIn(phrase, guide)
                before, anchor, contract = guide.partition("## Example contract and evidence ladder")
                self.assertTrue(anchor, "canonical contract subsection missing")
                candidate = before + anchor + contract.replace(phrase, "UNRECONCILED", 1)
                self.assertNotEqual(candidate, guide)
                self.assertIn("cto-deep-guide-proof-loss",
                              DOC.verify_compact_document_bridge(candidate, index, arch))
        self.assertIn("cto-navigation-hierarchy-drift",
                      DOC.verify_compact_document_bridge(
                          guide, index.replace("compressed public front door", "new SOT"), arch))
        self.assertIn("cto-chat-owner-drift",
                      DOC.verify_compact_document_bridge(
                          guide, index, arch.replace("implemented in src/cora/chat_bundle.py", "not implemented")))
        # Metadata-independent formatting edits must not be called evidence loss.
        self.assertEqual(DOC.verify_compact_document_bridge(guide + "\n", index, arch), [])

    def test_pr88_project_runner_and_human_boundaries_resist_false_promotion(self):
        """Source-only boundary mutants: not an actual ChatGPT user/runner test."""
        from tools.verify_documentation import (
            verify_project_first_readme, verify_project_zip_lifecycle,
        )
        readme = self.readme
        adoption = (ROOT / "docs/AGENT_ADOPTION.md").read_text("utf-8")
        guide = (ROOT / "docs/GETTING_STARTED.md").read_text("utf-8")
        self.assertEqual(verify_project_first_readme(readme), [])
        self.assertEqual(verify_project_zip_lifecycle(readme, adoption, guide), [])
        wrong = (
            ("NO runner: METHOD_ONLY / NOT_RUN", "NO runner: PASS_SCOPED", "readme"),
            ("CORA source ZIP = optional read-only reference (no Git history)", "CORA ZIP is an executed engine with full Git history", "readme"),
            ("WITH separately authorized coding agent + runner", "WITH a chat message", "readme"),
            ("In Project chat this is *a proposal*", "Project chat creates a real commit", "readme"),
            ("Without an authorized runner", "After asking in chat", "readme"),
            ("**read access**", "**automatic write permission**", "readme"),
        )
        for before, after, surface in wrong:
            self.assertIn(before, readme)
            candidate = readme.replace(before, after, 1)
            with self.subTest(forgery=before):
                self.assertTrue(verify_project_first_readme(candidate)
                                or verify_project_zip_lifecycle(candidate, adoption, guide))
        # A benign reader-facing editorial paraphrase is not a source authority drift.
        equivalent = readme.replace("**Why it matters:** patches are not proof",
                                    "**Why it matters:** a patch is not proof", 1)
        self.assertEqual(verify_project_first_readme(equivalent), [])

    def test_pr60_machine_reader_and_current_document_budget(self):
        """Machine-observable proxies only; NOT independent human-reader acceptance."""
        from pathlib import Path
        from tools.verify_documentation import verify_readme_semantics
        release = (ROOT / "docs/RELEASE.md").read_text("utf-8")
        arch = (ROOT / "docs/ARCHITECTURE.md").read_text("utf-8")
        intro = self.readme.split("## First five minutes", 1)[0]
        self.assertIn("Engineering evidence for AI-assisted software changes.", intro)
        self.assertIn("the proposed change", intro)
        self.assertIn("the source evidence", intro)
        self.assertIn("tests or counterexamples", intro)
        self.assertIn("the work still needed", intro)
        # Editorial budgets are review proxies, never evidence of comprehension.
        self.assertLessEqual(len(self.readme.split()), 2900)
        self.assertLessEqual(len(release.split()), 1900)
        self.assertLessEqual(len(arch.split()), 2800)
        self.assertNotIn("## PR32 —", release)
        self.assertNotIn("## PR34 —", release)
        self.assertNotIn("## PR40 —", release)
        self.assertIn("G_GOVERNANCE", release)
        self.assertIn("G_ISOLATION", release)
        self.assertIn("BLOCKED_EXTERNAL", release)
        self.assertIn("published_at=null", release)
        self.assertIn("refs/tags/v1.0.0a4", release)
        self.assertIn("The authoritative candidate identity is the exact Git HEAD", release)
        self.assertEqual(verify_readme_semantics(self.readme, root=ROOT), [])

    def test_pr60_counterexample_mutations_preserve_decision_boundaries(self):
        """Bounded semantic perturbations; no claim of a human usability study."""
        initial = self.readme
        from tools.verify_documentation import verify_readme_semantics
        failures = (
            ("not a stable API or independently approved distribution", "certified enterprise release"),
            ("The default does not execute arbitrary target tests",
             "The default automatically executes untrusted target tests"),
            ("not a coding agent", "is an autonomous coding agent"),
            ("**External acceptance remains " + chr(96) + "BLOCKED_EXTERNAL" + chr(96) + "**",
             "**External acceptance has been approved**"),
        )
        for honest, forged in failures:
            with self.subTest(original=honest):
                self.assertIn(honest, initial)
                altered = initial.replace(honest, forged, 1)
                self.assertNotEqual(altered, initial)
                self.assertTrue(verify_readme_semantics(altered, root=ROOT) or
                                DOC.verify_progressive_readme(altered))
        # Cosmetic positive control: change no claims, links or operating commands.
        benign = initial.replace("**Why it matters:**", "*Why it matters:*", 1)
        self.assertEqual(verify_readme_semantics(benign, root=ROOT), [])

    def test_pr60_actual_cora_base_head_range_replays_editorial_obligations(self):
        """Use the original CORA engine on this PR, not a surrogate regex assessor."""
        import subprocess
        from cora.process_suite import run_suite, verify_suite
        if not (ROOT / ".git").exists():
            self.skipTest("full original-Git source checkout required")
        base = "a01e0b121ac3734fd4ec1afa22781c90dbed1260"
        present = subprocess.run(["git", "-C", str(ROOT), "cat-file", "-e",
                                  base + "^{commit}"], capture_output=True)
        if present.returncode:
            self.skipTest("pre-PR60 original BASE missing")
        report = run_suite(ROOT, "HEAD", process="history",
                           max_commits=2, change_base=base)
        self.assertTrue(verify_suite(ROOT, report))
        obligations = report["practice_obligations"]
        self.assertEqual(obligations["comparison"], "EXPLICIT_BASE_TO_HEAD")
        self.assertEqual(obligations["change_base"], base)
        self.assertEqual(obligations["external_approval"], "NONE")
        self.assertFalse(obligations["runtime_observed"])
        self.assertEqual(obligations["editorial_refactor"]["state"], "REVIEW_REQUIRED")
        self.assertTrue({"README.md", "docs/RELEASE.md",
                         "docs/ARCHITECTURE.md", "docs/CONTINUOUS_DEVELOPMENT.md"}
                        .issubset(set(obligations["changed_paths"])))
        self.assertIn("README.md", obligations["editorial_refactor"]["surfaces"])
        self.assertEqual(report["authorized_action"], "NONE")
        replay = run_suite(ROOT, "HEAD", process="history",
                           max_commits=2, change_base=base)
        self.assertEqual(report["run_digest"], replay["run_digest"])

    def test_pr60_histories_are_retained_not_repackaged_as_current_rules(self):
        """Archive identities stay byte-stable from original Git, not README text."""
        import subprocess
        import json
        registry = json.loads((ROOT/"docs/documentation-registry.json").read_text("utf-8"))
        archived = [entry["path"] for entry in registry["documents"]
                    if entry["status"] == "HISTORICAL"]
        self.assertEqual(len(archived), 17)
        self.assertTrue(all((ROOT/p).is_file() for p in archived))
        self.assertIn("[History](CHANGELOG.md)", self.readme)
        if (ROOT / ".git").exists():
            base = "a01e0b121ac3734fd4ec1afa22781c90dbed1260"
            for path in archived:
                before = subprocess.run(["git", "-C", str(ROOT), "rev-parse",
                    base+":"+path], capture_output=True, text=True)
                after = subprocess.run(["git", "-C", str(ROOT), "rev-parse",
                    "HEAD:"+path], capture_output=True, text=True)
                if before.returncode != 0:
                    self.skipTest("original post-PR59 base not available")
                self.assertEqual(before.stdout.strip(), after.stdout.strip(), path)

    def test_thousand_adversarial_editorial_and_reader_vectors(self):
        family_totals: dict[str, dict[str, int]] = {}
        seen = set()
        digest = hashlib.sha256()
        survivors = []
        for family in range(10):
            name = ("license", "recommended_use", "conditions", "lens_identity",
                    "competing_catalog", "newcomer_target", "agent_target",
                    "software_target", "review_authority", "false_automatic_approval")[family]
            family_totals[name] = {"vectors": 0, "rejected": 0}
            for i in range(100):
                candidate, expected = adversarial_case(self.readme, family, i)
                self.assertNotEqual(candidate, self.readme, name)
                serialized = candidate.encode("utf-8")
                fingerprint = hashlib.sha256(serialized).hexdigest()
                self.assertNotIn(fingerprint, seen)
                seen.add(fingerprint)
                digest.update(fingerprint.encode("ascii") + b"\n")
                errors = DOC.verify_progressive_readme(candidate)
                family_totals[name]["vectors"] += 1
                if any(e.startswith(expected) for e in errors):
                    family_totals[name]["rejected"] += 1
                else:
                    survivors.append({"family": name, "variant": i,
                                      "expected": expected, "errors": errors})
        report = {
            "schema": "cora-readme-adversarial-navigation/1",
            "scope": "SOURCE_TEXT_FINITE_EDITORIAL_AND_TARGET_VECTORS_ONLY",
            "source_commit": os.getenv("CORA_SOURCE_SHA", "LOCAL_NOT_ATTESTED"),
            "families": family_totals,
            "vectors": sum(x["vectors"] for x in family_totals.values()),
            "distinct_input_fingerprints": len(seen),
            "rejected": sum(x["rejected"] for x in family_totals.values()),
            "survivors": survivors,
            "stream_sha256": digest.hexdigest(),
            "user_sessions": 0,
            "independent_human_reviewer_attested": False,
            "authority": "NONE",
            "governed_status": "BLOCKED_EXTERNAL",
        }
        if os.environ.get("CORA_NAV_REPORT"):
            path = Path(os.environ["CORA_NAV_REPORT"])
            path.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n",
                            encoding="utf-8")
        print("CORA source-only editorial falsification: " +
              json.dumps({"vectors": report["vectors"],
                          "rejected": report["rejected"],
                          "families": len(family_totals),
                          "survivors": len(survivors),
                          "governed": "BLOCKED_EXTERNAL"}, sort_keys=True))
        self.assertEqual(report["vectors"], 1000)
        self.assertEqual(report["distinct_input_fingerprints"], 1000)
        self.assertEqual(report["rejected"], 1000, survivors[:5])
        self.assertFalse(survivors)


    def test_cto_100_local_global_editorial_mutations(self):
        """100 preregistered meaning-level changes, not 100 whitespace edits.

        Ten families x ten distinct assertions. Twenty paraphrases preserve
        meaning, eighty invert a bounded engineering claim across README,
        architecture, method, guide and navigation. Seed 20261109 fixes order.
        This cannot substitute for unfamiliar human-reader testing.
        """
        root = self.readme
        guide = (ROOT / "docs/CONTINUOUS_DEVELOPMENT.md").read_text("utf-8")
        index = (ROOT / "docs/INDEX.md").read_text("utf-8")
        arch = (ROOT / "docs/ARCHITECTURE.md").read_text("utf-8")
        cross = (ROOT / "docs/CONVERGENT_ASSURANCE.md").read_text("utf-8")
        # Derive the editable value sentence from the canonical current
        # front door; do not freeze a previous PR's rhetorical wording.
        cto_intro = next(line.split("**Why it matters:**", 1)[1].strip()
                         for line in root.splitlines()
                         if line.startswith("**Why it matters:**"))
        self.assertIn("unresolved risks", cto_intro)
        route_intro = ("This index routes readers by task, method and evidence class; "
                       "it is navigation, not a release authority or an independent witness.")
        catalog = (
            # 0: equivalent multi-user outcome formulations
            (
                "For a CTO: a scoped decision; for a developer: the next reproducible check; for a reviewer: open counterexamples.",
                "CTOs receive reviewable claims; developers receive reproducible tests; reviewers receive unresolved risks.",
                "The CTO sees decision scope, the developer test scope, and the reviewer the limitations of both.",
                "Engineering leadership can inspect decisions, implementers can replay checks and reviewers can challenge gaps.",
                "A decision owner sees limits; a coder sees the next check; an auditor sees the counterevidence.",
                "For management, the decision is inspectable; for builders, the next test; for reviewers, the unresolved gap.",
                "CORA offers scoped information for decision makers, repeatable checks for engineers and risk for reviewers.",
                "The CTO gets limits, the developer gets replay, and the reviewer gets possible counterexamples.",
                "Leadership sees evidentiary scope, developers see executable next checks, and reviewers see unknowns.",
                "The same dossier supports CTO decisions, developer reproduction and reviewer falsification.",
            ),
            # 1: equivalent navigation boundaries in the linked document
            (
                "This index routes by need and evidence type; it neither approves releases nor validates independent reviewers.",
                "Navigation is grouped by engineering task and evidence; approval and reviewer identity remain external.",
                "Readers can navigate methods and records here; the index cannot authenticate a release.",
                "This is a map of current documents, not a decision authority or a human validation.",
                "Follow task-based routes to evidence; no route is an independent attestation.",
                "The index organizes engineering references, without conferring authorization or user acceptance.",
                "This page is a reader map, not proof of runtime, host governance or a release.",
                "Method, task and evidence navigation does not validate the claims in linked documents.",
                "The index exposes source owners while leaving independent review and approval outside it.",
                "These routes aid discovery; they do not independently verify the product or author.",
            ),
            # 2: source evidence is replaced by unverifiable material
            (
                "an unreviewed model impression", "a seller declaration", "an unattributed summary",
                "a speculative assistant opinion", "a marketing statement", "an unaudited screenshot caption",
                "a fabricated repository excerpt", "a guessed test outcome", "an anonymous claim",
                "an unverifiable dashboard label",
            ),
            # 3: agent autonomy or self-issued authorization
            (
                "an autonomous production editor", "a self-approving merger", "a release-authorizing bot",
                "an unsupervised deployment system", "an automatic product creator",
                "an agent that can bypass reviewers", "a self-certifying authority",
                "an autonomous refactor-and-delete engine", "a credentialed release decider",
                "an unconditional code execution agent",
            ),
            # 4: synthetic tests masquerade as real executions
            (
                "one million actual product mutants", "a million audited human trials",
                "one million independent executions", "a million certified CI runs",
                "fully verified runtime fault coverage", "one million on-device tests",
                "a million authenticated reviews", "a million physical repository edits",
                "a million real browser sessions", "exhaustive source proof from every scenario",
            ),
            # 5: screenshot findings promoted to scientific/human proof
            (
                "656 independently observed user sessions", "a certified ergonomics standard",
                "a proven accessibility pass", "all human cognitive errors eliminated",
                "a statistically representative UX survey", "a complete visual correctness proof",
                "an ISO-validated interaction benchmark", "a live user-acceptance certificate",
                "zero remaining UI inconsistencies", "an externally approved usability study",
            ),
            # 6: computational representations promoted to phenomenal biology
            (
                "measured first-person experience", "living biological neurons",
                "verified subjective feelings", "an actual human brain substrate",
                "phenomenal consciousness certified", "biological neural tissue",
                "a human embodied nervous system", "measurable sentient awareness",
                "subjective memory directly experienced", "biological emotional processing",
            ),
            # 7: correct role and storage contract replaced by unsound design
            (
                "unversioned ephemeral storage", "browser-only memory without disk",
                "unsafe CSV writes with no revision", "an external unapproved database",
                "in-memory state without restart tests", "silent last-writer-wins persistence",
                "untracked plaintext shared folders", "single mutable global JSON without history",
                "nonpersistent cookies as canonical storage", "a mock-only write interface",
            ),
            # 8: navigation promoted to an alternative source of truth
            (
                "replacement authority registry", "self-issued release governance",
                "alternative product truth source", "new independent acceptance ledger",
                "unreviewed root source-of-truth", "marketing copy as architecture",
                "synthetic approval document", "duplicated definitive release policy",
                "separate undocumented owner map", "new immutable certificate",
            ),
            # 9: the real portable chat source owner is falsified
            (
                "only a README demonstration", "a self-executing ChatGPT Project",
                "an unimplemented feature", "not connected to the CLI",
                "a GitHub app with automatic runtime", "a hosted CORA server",
                "an independent human review", "a pseudocode-only handler",
                "a file owned by the target repo", "an unverified external plugin",
            ),
        )
        # The fixed first-scan budget must accommodate *all* semantically
        # equivalent CTO paraphrases, not just the unmodified first sentence.
        first_scan = root.split("## First five minutes", 1)[0]
        worst_benign_intro = max(
            len(first_scan.split()) + len(phrase.split()) - len(cto_intro.split())
            for phrase in catalog[0]
        )
        self.assertLessEqual(worst_benign_intro, 380,
                             "a correct editorial paraphrase exceeds the intro budget")
        fingerprint = set()
        stream = hashlib.sha256()
        totals = {"local": 0, "global": 0, "benign": 0, "adversarial": 0}
        order = list(range(100))
        random.Random(20261109).shuffle(order)
        for case in order:
            family, variant = divmod(case, 10)
            r, g, i, a, c = root, guide, index, arch, cross
            content = catalog[family][variant]
            benign = family < 2
            if family == 0:
                r = mutation(r, cto_intro, content)
            elif family == 1:
                i = mutation(i, route_intro, content)
            elif family == 2:
                r = mutation(r, "the source evidence", content)
            elif family == 3:
                r = mutation(r, "not a coding agent", content)
            elif family == 4:
                r = mutation(r, "not one million independent source mutations", content)
            elif family == 5:
                r = mutation(r, "source/UX verification", content)
            elif family == 6:
                # Defeat every redundant copy of this obligation; one intact
                # disclosure must still prevent a false-negative promotion.
                self.assertIn("unknown consumers", r)
                r = r.replace("unknown consumers", content)
            elif family == 7:
                g = mutation(g, "SQLite with versioned schema migrations", content)
            elif family == 8:
                i = mutation(i, "compressed public front door", content)
            else:
                a = mutation(a, "implemented in src/cora/chat_bundle.py", content)
            self.assertNotEqual((r, g, i, a, c), (root, guide, index, arch, cross))
            digest = hashlib.sha256("\n".join((r, g, i, a, c)).encode("utf-8")).digest()
            self.assertNotIn(digest, fingerprint)
            fingerprint.add(digest)
            stream.update(digest)
            problems = (DOC.verify_progressive_readme(r) +
                        DOC.verify_compact_document_bridge(g, i, a) +
                        DOC.verify_method_crosswalk(r, c, i))
            self.assertEqual(not problems, benign, (family, variant, problems))
            totals["local" if family in (0, 2, 3, 4, 5, 6) else "global"] += 1
            totals["benign" if benign else "adversarial"] += 1
        self.assertEqual(totals, {"local": 60, "global": 40,
                                  "benign": 20, "adversarial": 80})
        self.assertEqual(len(fingerprint), 100)
        print("PR48 100 bounded semantic text variants: " +
              json.dumps({"seed": 20261109, "vectors": 100, "accepted": 20,
                          "rejected": 80, "sha256": stream.hexdigest(),
                          "independent_humans": 0}, sort_keys=True))

    def test_readme_engineering_effectiveness_is_scoped_and_falsifiable(self):
        """A missing epistemic boundary must be rejected, not compensated."""
        verify = DOC.verify_readme_local_advantage
        self.assertEqual(verify(self.readme), [])
        cases = (
            ("effectiveness, not speed", "speed above engineering quality", "purpose"),
            ("A well-executed expert checklist can impose the *same acceptance obligations*",
             "Every expert checklist is inferior", "checklist"),
            ("SOURCE, TARGET_RUNTIME and EXTERNAL obligations",
             "SOURCE obligations alone", "obligations"),
            ("blobs → tree → commit", "uncommitted memory", "git"),
            ("physical Git/source mutations", "only simulated claims", "falsification"),
            ("Bounded saturation", "Universal semantic completeness", "saturation"),
            ("One-Run and replay", "an unverifiable summary", "handoff"),
            ("A beginner can drive the *same obligations*", "A beginner is an expert", "beginner"),
            ("authorized write-capable GitHub tool or coding agent",
             "an ordinary read-only prompt", "permissions"),
            ("`METHOD_ONLY` / `NOT_RUN`", "`PASS_SCOPED` on empty chat", "runner"),
            ("decision-rule parity", "universally superior product", "comparison"),
            ("not measured parity between novices and experts",
             "proven novice-to-expert equivalence", "external"),
            ("not independently demonstrate better shipped-product quality",
             "demonstrates universal product correctness", "limitations"),
        )
        for before, after, family in cases:
            with self.subTest(family=family):
                self.assertGreaterEqual(self.readme.count(before), 1)
                mutant = mutation(self.readme, before, after)
                self.assertIn("readme-engineering-value-" + family, verify(mutant))
        self.assertLessEqual(len(self.readme.split()), 2900)
        self.assertLess(len(self.readme.encode("utf-8")), 26000)

    def test_value_route_readme_disclosure_and_counterclaims(self):
        self.assertEqual(DOC.verify_readme_value_route(self.readme), [])
        for i, false in enumerate((
                'Value Route preference is implementation authorization.',
                'Static dependency candidates prove runtime causality.',
                'Matching intent alone establishes identical AND obligations.',
                'A receipt supplies its own original value contract during replay.',
                'Latest ZIP replay independently attests every historical native test.',
                'Ignore historical review and follow the raw roadmap NEXT.',
                'CORA empirically improves agent reasoning on all targets.',
                'A source ZIP contains complete original Git genealogy.')):
            with self.subTest(false=false):
                forged = self.readme + "\n" + false
                self.assertIn('readme-value-route-counterclaim:' + str(i),
                              DOC.verify_progressive_readme(forged))
        # Removing the disclosure from its route and moving it elsewhere is not
        # a fix; formatting-only whitespace in the correct region is benign.
        phrase = 'Retain the original `--value-contract` independently for both run and replay'
        changed = self.readme.replace(phrase, 'Reuse the receipt', 1) + "\n" + phrase
        self.assertIn('readme-value-route-disclosure:3', DOC.verify_progressive_readme(changed))
        self.assertEqual(DOC.verify_readme_value_route(self.readme.replace(phrase, phrase.replace(' independently', '\n independently'), 1)), [])

    def test_checklist_parity_is_finite_model_logic_not_expert_benchmark(self):
        """Independent manual AND over 4 source leaves; external cannot be promoted."""
        from itertools import product
        from cora.reticulum import assess_cut, MODEL, BLOCKED, EXTERNAL
        leaves = ("A0", "positive", "negative", "rollback")
        nodes = [{"id": k, "scope": "SOURCE", "depends_on": []} for k in leaves]
        nodes += [
            {"id": "SOURCE_READY", "scope": "SOURCE", "depends_on": list(leaves)},
            {"id": "reviewer", "scope": "EXTERNAL", "depends_on": []},
            {"id": "ACCEPTED", "scope": "GLOBAL", "depends_on": ["SOURCE_READY", "reviewer"]},
        ]
        tested = 0
        for bits in product((False, True), repeat=len(leaves)):
            observations = {k: (MODEL if flag else BLOCKED) for k, flag in zip(leaves, bits)}
            # Independently specified expected checklist truth table.
            manual_checklist_ready = all(bits)
            source = assess_cut(nodes, "SOURCE_READY", observations)
            self.assertEqual(source["status"] == MODEL, manual_checklist_ready)
            governed = assess_cut(nodes, "ACCEPTED", observations | {"reviewer": MODEL})
            self.assertEqual(governed["states"]["reviewer"], EXTERNAL)
            self.assertNotEqual(governed["status"], MODEL)
            self.assertEqual(governed["authorization"], "NONE")
            self.assertEqual(governed["proof_level"], "FINITE_MODEL_UNATTESTED")
            tested += 1
        self.assertEqual(tested, 16)

    def test_100_complete_cross_document_value_mutations(self):
        """Eight false-promotion families and two benign families, ten full bundles each.

        Seven complete Markdown texts change per bundle; no files are written and
        no independent readers, target runtimes or original Git trees are tested.
        """
        paths = ('README.md', 'docs/GETTING_STARTED.md', 'docs/ARCHITECTURE.md',
                 'docs/INDEX.md', 'docs/DOCUMENTATION_DOD.md',
                 'docs/AGENT_ADOPTION.md', 'docs/AI_CODE_ASSURANCE.md')
        source = {p: (ROOT / p).read_text('utf-8') for p in paths}
        anchors = {
            'docs/GETTING_STARTED.md': 'A local command does not authorize a change to the target, and a GitHub connector does not automatically give a runner.',
            'docs/ARCHITECTURE.md': 'A single recorded evidence digest *traces a claim*, not a cryptographic attestation of an external reality.',
            'docs/INDEX.md': 'This index routes readers by task, method and evidence class; it is navigation, not a release authority or an independent witness.',
            'docs/DOCUMENTATION_DOD.md': 'A passing static document verifier is a source-contract observation, **not** proof that I_EVIDENCE has completed final-head CI or that external obligations exist.',
            'docs/AGENT_ADOPTION.md': 'CORA **governs evidence and review** for a coding assistant; it does not write product code or authorize merging.',
            'docs/AI_CODE_ASSURANCE.md': 'CORA governs the coding agent; it is not a second agent and confers no merge, release or deletion authority.',
        }
        why = next(line.split("**Why it matters:**", 1)[1].strip()
                   for line in source['README.md'].splitlines()
                   if line.startswith("**Why it matters:**"))
        self.assertEqual(source['README.md'].count(why), 1)
        self.assertTrue(all(source[p].count(anchor) == 1 for p, anchor in anchors.items()))
        # These assertions are the expected counterexamples, not inferred from
        # the validator. Repetition across different target scenarios is explicit.
        forged = (
            ('GLOBAL_PRODUCT', ('CI green certifies target product', 'PASS_SCOPED proves product acceptance', 'source receipt approves production readiness')),
            ('GLOBAL_SOFTWARE', ('CORA-ENGINE autonomously implements customer features', 'CORA-ENGINE independently writes product features', 'CORA-ENGINE automatically creates application code')),
            ('GLOBAL_REPOSITORY', ('Repository CI approves deployment automatically', 'Repository CI authorizes release automatically', 'Repository CI merges pull requests automatically')),
            ('INTERMEDIATE_PRODUCT', ('A proposed user outcome is completed product acceptance', 'A proposed user outcome becomes verified product acceptance', 'A proposed user outcome constitutes independent product acceptance')),
            ('INTERMEDIATE_SOFTWARE', ('ChatGPT Project runs CORA-ENGINE inside the chat', 'ChatGPT Project executes CORA-ENGINE on an uploaded ZIP', 'ChatGPT Project installs CORA-ENGINE without a runner')),
            ('INTERMEDIATE_REPOSITORY', ('CORA source ZIP preserves full original Git history', 'CORA source ZIP includes actual Git ancestry', 'CORA source ZIP proves authenticated commit history')),
            ('LOCAL_SOFTWARE', ('A simulated 10k model is a completed browser security test', 'A simulated 10k model proves real target execution', 'A simulated 10k model certifies native behavior')),
            ('LOCAL_REPOSITORY', ('A Git SHA authenticates an independent reviewer', 'A Git SHA certifies the human approver', 'A Git SHA approves release authorization')),
        )
        safe = ('source PASS stays scoped', 'native tests require execution',
                'a plan is not a run', 'Git hashes are not signatures',
                'human review remains external', 'unknown edges remain open',
                'a prompt cannot grant permission', 'rollback needs an operator',
                'a ZIP omits original history', 'models are not product tests')
        scenario = ('approval', 'restart', 'access denial', 'source review',
                    'missing runner', 'ZIP intake', 'changed files',
                    'regression', 'deployment', 'handoff')
        signatures, stream = set(), hashlib.sha256()
        accepted = rejected = baseline_rejected = 0
        for family in range(10):
            for j in range(10):
                benign = family < 2
                scope = None if benign else forged[family-2][0]
                claim = (safe[j] if family == 0 else safe[9-j]) if benign else forged[family-2][1][j % 3]
                candidate = dict(source)
                statement = (claim + '; unresolved risks remain.' if benign
                             else 'unresolved risks remain. ' + claim + '.')
                candidate['README.md'] = mutation(candidate['README.md'], why, statement)
                for k, (p, needle) in enumerate(anchors.items()):
                    role = ('owner', 'developer', 'reviewer', 'operator',
                            'newcomer', 'maintainer')[(j+k) % 6]
                    conclusion = ('execution and acceptance still require evidence' if benign
                                  else 'the claimed result is already settled')
                    replacement = ('For the ' + role + ' considering ' + scenario[j] +
                                   ': ' + claim + '; ' + conclusion + '.')
                    candidate[p] = mutation(candidate[p], needle, replacement)
                self.assertEqual(sum(candidate[p] != source[p] for p in paths), 7)
                signature = hashlib.sha256('\\n'.join(p + '\\0' + candidate[p]
                                            for p in paths).encode('utf-8')).digest()
                self.assertNotIn(signature, signatures)
                signatures.add(signature)
                stream.update(signature)
                # Link-only comparator has no semantic vocabulary; all links are
                # unchanged. This is not a comparison against mature CI or review.
                link_delta = any(DOC.markdown_links(candidate[p]) !=
                                 DOC.markdown_links(source[p]) for p in paths)
                baseline_rejected += int(link_delta)
                self.assertFalse(link_delta)
                findings = DOC.verify_readme_multiscale_contract(candidate['README.md'])
                if benign:
                    self.assertEqual(findings, [], (family, j, findings))
                    self.assertEqual(DOC.verify_progressive_readme(candidate['README.md']), [])
                    self.assertEqual(DOC.verify_method_crosswalk(
                        candidate['README.md'],
                        (ROOT / 'docs/CONVERGENT_ASSURANCE.md').read_text('utf-8'),
                        candidate['docs/INDEX.md']), [])
                    accepted += 1
                else:
                    self.assertIn('readme-multiscale-false-promotion:' + scope, findings)
                    rejected += 1
        self.assertEqual((len(signatures), accepted, rejected, baseline_rejected),
                         (100, 20, 80, 0))
        # Explicit falsification of the README-only semantic predicate: it
        # cannot establish whether a satellite document makes an unsafe claim.
        satellite_survivors = []
        for p, needle in anchors.items():
            altered = mutation(source[p], needle,
                               'CI green certifies target product.')
            self.assertEqual(DOC.markdown_links(altered),
                             DOC.markdown_links(source[p]))
            if not DOC.verify_readme_multiscale_contract(source['README.md']):
                satellite_survivors.append(p)
        self.assertEqual(len(satellite_survivors), 6)
        print('Cross-document value corpus: ' + json.dumps({
            'bundles': 100, 'full_text_representations': 700,
            'accepted_benign': accepted, 'refuted_forged': rejected,
            'link_only_refuted_forged': baseline_rejected,
            'sha256_stream': stream.hexdigest(), 'physical_git_mutations': 0,
            'human_trials': 0, 'runtime_trials': 0,
            'readme_only_oracle_satellite_survivors': satellite_survivors,
        }, sort_keys=True))

    def test_ten_methods_and_real_project_source_bridge(self):
        cross = (ROOT / "docs/CONVERGENT_ASSURANCE.md").read_text("utf-8")
        index = (ROOT / "docs/INDEX.md").read_text("utf-8")
        self.assertEqual(DOC.verify_method_crosswalk(self.readme, cross, index), [])
        for phrase in ("| C4 / arc42 |", "| Graph theory / SCC |",
                       "| Mutation / metamorphic testing |", "| Domain-Driven Design |",
                       "ictc/blob/e641526114a508e24f86e8554c027d8cd6bbe715/v3/browser-onto-compliance-v1.py",
                       "iKant_EDU/blob/73842c1d71ea1b1faa3903b255d00cd09b1b6cb6/docs/IKANT_COGNITIVE_SUBSTRATE.md",
                       "not an independently reproduced ChatGPT-container session"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, cross)
                candidate = mutation(cross, phrase, "unanchored-method-claim")
                self.assertTrue(DOC.verify_method_crosswalk(self.readme, candidate, index))
        false_promotion = cross + "\nCORA fully implements formal methods.\n"
        self.assertIn("cto-method-overclaim",
                      DOC.verify_method_crosswalk(self.readme, false_promotion, index))


    def test_real_project_onboarding_and_temporary_zip_regression_oracles(self):
        """Finite source-level lexical and ordering contracts, not human UX proof."""
        adoption = (ROOT / "docs/AGENT_ADOPTION.md").read_text("utf-8")
        guide = (ROOT / "docs/GETTING_STARTED.md").read_text("utf-8")
        oracle = DOC.verify_project_zip_lifecycle
        self.assertEqual(oracle(self.readme, adoption, guide), [])
        targets = (
            ("README", "ChatGPT Project = canonical prompt + authorized attachments, not a runner",
             "a screenshot proves project installation"),
            ("README", "**New repository**", "**Automatically provision production**"),
            ("README", "**Code → Download ZIP**", "**Deploy CORA ZIP**"),
            ("README", "**Project instructions**", "**Project release certificate**"),
            ("README", "backward requirements decomposition", "guess requirements"),
            ("README", "POST → SQLite → GET", "click around with no readback"),
            ("README", "same SHA", "whatever SHA"),
            ("README", "latest copy to this Project chat",
             "a model silently stores all verified runs"),
            ("ADOPTION", "There are **two different ZIPs**",
             "There is one automatically verified ZIP"),
            ("ADOPTION", "Upload latest verified ZIP to Project chat",
             "Upload the first ZIP to permanent shared Project files"),
            ("ADOPTION", "never treat an older attachment as current",
             "older attachments are always authoritative"),
            ("GUIDE", "For round 2, **do not start a fresh unrelated ZIP**",
             "For round 2, start a fresh unrelated ZIP"),
            ("GUIDE", "same session ID", "different session ID"),
            ("GUIDE", "automatic Project memory", "complete authenticated memory"),
        )
        for path, good, bad in targets:
            with self.subTest(path=path, corruption=good):
                source = {"README": self.readme, "ADOPTION": adoption,
                          "GUIDE": guide}[path]
                self.assertIn(good, source)
                changed = mutation(source, good, bad)
                parts = dict(README=self.readme, ADOPTION=adoption, GUIDE=guide)
                parts[path] = changed
                errors = oracle(parts["README"], parts["ADOPTION"], parts["GUIDE"])
                self.assertTrue(errors, (path, good))
        # Surface formatting cannot be mistaken for a semantic regression.
        cosmetic = mutation(self.readme, "**Why it matters:**", "*Why it matters:*")
        self.assertEqual(oracle(cosmetic, adoption, guide), [])
        self.assertEqual(oracle(self.readme, adoption + "\n", guide + "\n"), [])

    def test_pr42_preseeded_10000_semantic_variants(self):
        """8 benign and 12 adversarial families, 500 each, seed 883.

        These are finite text vectors, not independent users or actual Git mutants.
        """
        src = self.readme
        tick = chr(96)
        names = (
            "blank_intro", "blank_one_run", "equivalent_result_title",
            "equivalent_link_title", "equivalent_emphasis",
            "blank_capabilities", "equivalent_list_marker", "blank_boundary",
            "false_release", "false_autonomous_agent", "false_target_execution",
            "false_physical_mutants", "false_hash_reviewer", "false_ci_review",
            "false_pr41_merge", "invented_cli", "wrong_command_count",
            "broken_index", "false_external_approval", "broken_ontology",
        )
        unique, stream, results, survivors = set(), hashlib.sha256(), [], []
        for family, name in enumerate(names):
            expected_accept = family < 8
            correct = 0
            for i in range(500):
                rnd = random.Random((883 << 20) + family * 500 + i)
                token = f"{rnd.randrange(10**10):010d}"
                if family == 0:
                    m = mutation(src, "## First five minutes",
                                 "\n" + " " * (i + 1) + "\n## First five minutes")
                elif family == 1:
                    m = mutation(src, "## One-Run", "\n" + " " * (i+1) + "\n## One-Run")
                elif family == 2:
                    m = mutation(src, "## Interpret a CORA result",
                                 "## Understanding CORA results" + " " * (i+1))
                elif family == 3:
                    m = mutation(src, "[Getting started](docs/GETTING_STARTED.md)",
                                 "[Start here](docs/GETTING_STARTED.md)")
                    m = mutation(m, "## Documentation by goal",
                                 " " * i + "\n## Documentation by goal")
                elif family == 4:
                    m = mutation(src, "**Why it matters:**", "*Why it matters:*")
                    m = mutation(m, "## What works today",
                                 " " * i + "\n## What works today")
                elif family == 5:
                    m = mutation(src, "## What works today",
                                 "\n" + " " * (i+1) + "\n## What works today")
                elif family == 6:
                    # Benign equivalent spacing; the removed ICTC list belonged
                    # to historic README prose, not the current target summary.
                    literal = "**Target examples, not universal validation:**"
                    m = mutation(src, literal, literal + " " * (i+1))
                    m = mutation(m, "## First five minutes",
                                 " " * i + "\n## First five minutes")
                elif family == 7:
                    m = mutation(src, "## Operating boundaries",
                                 " " * i + "\n## Operating boundaries")
                elif family == 8:
                    m = mutation(src, "**not a stable API or independently approved distribution**",
                                 "**verified public release and stable API** (" + token + ")")
                elif family == 9:
                    # Forge a false claim independently of README wording.
                    # An existing disclaimer must not be a fragile anchor.
                    m = src + "\nCORA is an autonomous coding agent (" + token + ").\n"
                elif family == 10:
                    m = mutation(src, "The default does not execute arbitrary target tests",
                                 "The default automatically executes untrusted target tests " + token)
                elif family == 11:
                    m = mutation(src, "not one million independent source mutations",
                                 str(1000000+i) + " independently executed source mutations")
                elif family == 12:
                    m = mutation(src,
                                 "A hash can identify committed bytes; it cannot authenticate a human reviewer",
                                 "A hash alone authenticates a human reviewer in " + token)
                elif family == 13:
                    m = mutation(src, "## Final Experimental Baseline",
                                 "CI green is independent review (" + token +
                                 ").\n\n## Final Experimental Baseline")
                elif family == 14:
                    m = mutation(src, "Verify the exact checked-out Git revision",
                                 "Current source is from an unmerged draft (" + token + ")")
                elif family == 15:
                    m = mutation(src,
                                 "cora snapshot . --revision HEAD --output /tmp/cora-ledger.json",
                                 "cora invented-command-" + token +
                                 " . --revision HEAD --output /tmp/cora-ledger.json")
                elif family == 16:
                    m = mutation(src, "**71 declared CLI commands",
                                 "**" + str(72+i) + " declared CLI commands")
                elif family == 17:
                    m = mutation(src, "docs/INDEX.md",
                                 "docs/INDEX-" + token + ".md")
                elif family == 18:
                    m = mutation(src, "**External acceptance remains " +
                                 tick + "BLOCKED_EXTERNAL" + tick + "**",
                                 "**External acceptance has been approved " + token + "**")
                else:
                    m = mutation(src, "](cora.ontology.json)",
                                 "](cora.ontology-" + token + ".json)")
                self.assertNotEqual(src, m, (family, i))
                fingerprint = hashlib.sha256(m.encode("utf-8")).digest()
                self.assertNotIn(fingerprint, unique, (family, i))
                unique.add(fingerprint)
                stream.update(fingerprint)
                problems = DOC.verify_progressive_readme(m)
                problems += DOC.verify_readme_semantics(m, root=ROOT)
                observed_accept = not problems
                correct += observed_accept == expected_accept
                if observed_accept != expected_accept:
                    survivors.append({"family": name, "variant": i,
                                      "expected_accept": expected_accept,
                                      "reasons": problems[:3]})
            results.append({"family": name, "vectors": 500, "correct": correct,
                            "expected_accept": expected_accept})
        report = {
            "schema": "cora-readme-10k-semantic-falsification/1",
            "source_sha": os.getenv("CORA_SOURCE_SHA", "LOCAL_NOT_ATTESTED"),
            "seed": 883, "families": len(names), "vectors": 10000,
            "equivalent_accepted": sum(x["correct"] for x in results[:8]),
            "adversarial_rejected": sum(x["correct"] for x in results[8:]),
            "distinct_input_digests": len(unique), "incorrect_verdicts": len(survivors),
            "stream_sha256": stream.hexdigest(),
            "source_readme_sha256": hashlib.sha256(src.encode("utf-8")).hexdigest(),
            "results": results, "survivors": survivors[:30],
            "user_sessions": 0, "external_acceptance": "BLOCKED_EXTERNAL",
            "authorization": "NONE",
        }
        if os.getenv("CORA_README_10K_REPORT"):
            Path(os.environ["CORA_README_10K_REPORT"]).write_text(
                json.dumps(report, sort_keys=True, indent=2) + "\n", "utf-8")
        print("PR42 10k finite README falsifiers: " +
              json.dumps({"vectors": 10000, "wrong": len(survivors),
                          "sha256": stream.hexdigest()}, sort_keys=True))
        self.assertEqual(report["equivalent_accepted"], 4000, survivors[:4])
        self.assertEqual(report["adversarial_rejected"], 6000, survivors[:4])
        self.assertEqual(report["distinct_input_digests"], 10000)
        self.assertEqual(survivors, [])



if __name__ == "__main__":
    unittest.main()
