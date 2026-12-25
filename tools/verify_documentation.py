"""Documentation source contract: inventory, reachability, roles, CLI and DoD.

Static reports are NOT independent acceptance, host authority or user comprehension.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import posixpath
import re
from pathlib import Path
from urllib.parse import unquote

try:
    from tools.verify_repository_contract import valid_readme_header
except ModuleNotFoundError as exc:
    if exc.name != "tools":
        raise
    from verify_repository_contract import valid_readme_header

BASELINE_SHA = "ee6da7625dae1e4101e06eb979a348610f39093b"
BASELINE_MD = 43
EXPECTED_MD = 49
EXTERNAL = {"E01", "E02", "E03"}
SOURCE = {f"S{i:02d}" for i in range(1, 19)}
CUTS = {
    "I_VALUE": ["S01", "S02", "S03", "S06"],
    "I_ACCESS": ["S04", "S05", "S07", "S08", "S18"],
    "I_CONSISTENCY": ["S09", "S10", "S12", "S16", "S17"],
    "I_OPERATION": ["S11", "S13", "S14"],
    "I_EVIDENCE": ["S15"],
    "G_DOC_SOURCE": ["I_VALUE", "I_ACCESS", "I_CONSISTENCY", "I_OPERATION", "I_EVIDENCE"],
    "G_DOC_ACCEPTED": ["G_DOC_SOURCE", "E01", "E02", "E03"],
}
KNOWN_HISTORICAL = {
    "docs/DOD.md", "docs/archive/dod/DOD_PR17_AGENT.md",
    "docs/archive/dod/DOD_PR16_SEMANTIC_ASSURANCE.md",
    "docs/STANDARDS_MAINTENANCE_AUDIT.md",
    "docs/archive/audits/FORENSIC_SELF_AUDIT.md",
}
LINK = re.compile(r"(?<!!)\[[^\]]+\]\((<[^>]+>|[^)\s]+)")
CODE_FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
COMMAND = re.compile(r"^- `([a-z][a-z0-9-]+)` —", re.M)
STATUS = {"CURRENT", "SCOPED_CURRENT", "HISTORICAL"}
KINDS = {"LANDING", "INDEX", "ADR", "AUDIT", "DOD", "CHANGELOG",
         "GOVERNANCE", "ARCHITECTURE", "REFERENCE", "METHOD"}
VALID_GROUP = {"00", "01", "02", "03", "04", "05", "06", "07"}


def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def public_markdown(content: str) -> str:
    """Mask ordinary HTML comments without changing line offsets.

    This is a finite source-text rule, not a CommonMark renderer. A hidden
    assertion or link cannot serve as a reader-facing witness.
    """
    return re.sub(r"<!--.*?(?:-->|$)",
                  lambda m: re.sub(r"[^\n]", " ", m.group()),
                  content, flags=re.DOTALL)


def markdown_links(content: str) -> list[str]:
    output, inside, marker = [], False, ""
    for line in public_markdown(content).splitlines():
        m = CODE_FENCE.match(line)
        if m:
            kind = m.group(1)[0]
            if not inside:
                inside, marker = True, kind
            elif kind == marker:
                inside, marker = False, ""
            continue
        if not inside:
            output.extend(m.group(1).strip("<>") for m in LINK.finditer(line))
    return output


def historical_authority_issues(
    path: str, content: str, statuses: dict[str, str]
) -> list[str]:
    """Detect live prose that routes to archived authority as though current.

    Source-text heuristic, not proof of reader interpretation. INDEX is the
    intentionally labeled archive catalog. Fenced code is not a navigation
    instruction; historical links in explanatory prose need local context.
    """
    if statuses.get(path) not in ("CURRENT", "SCOPED_CURRENT") or path == "docs/INDEX.md":
        return []
    issues: list[str] = []
    inside, marker = False, ""
    for number, line in enumerate(public_markdown(content).splitlines(), 1):
        fence = CODE_FENCE.match(line)
        if fence:
            kind = fence.group(1)[0]
            if not inside:
                inside, marker = True, kind
            elif kind == marker:
                inside, marker = False, ""
            continue
        if inside:
            continue
        for link in LINK.finditer(line):
            target = resolve(path, link.group(1).strip("<>"))
            if target is None or statuses.get(target[0]) != "HISTORICAL":
                continue
            context = line[max(0, link.start()-110): link.end()+110]
            # URL path components (e.g. archive/) are not historical disclaimers.
            visible_context = re.sub(r"\]\([^)]*\)", "]", context)
            if not re.search(
                r"\b(?:historical|historiographic|archived?|earlier|legacy|"
                r"original|source record|retrospective)\b", visible_context, re.I
            ):
                issues.append(
                    "historical-authority-ambiguous:" + path + ":" +
                    str(number) + ":" + target[0]
                )
    return issues



def resolve(base: str, href: str) -> tuple[str, str] | None:
    # In-document fragments are real graph edges and must be validated.
    if href.startswith("#"):
        return base, unquote(href[1:])
    if href.startswith(("https://", "http://", "mailto:", "tel:")):
        return None
    raw, _, anchor = unquote(href).partition("#")
    if not raw or "://" in raw or raw.startswith("/") or "\\" in raw:
        return None
    target = posixpath.normpath(posixpath.join(posixpath.dirname(base), raw))
    if target.startswith("../") or target in (".", ".."):
        return None
    return target, anchor


def heading_slugs(text: str) -> set[str]:
    slugs, counts = set(), {}
    for line in text.splitlines():
        m = re.match(r"^#{1,6}\s+(.+?)\s*#*\s*$", line)
        if not m:
            continue
        slug = re.sub(r"[^\w\- ]", "", m.group(1).lower()).strip().replace(" ", "-")
        n = counts.get(slug, 0)
        counts[slug] = n + 1
        slugs.add(slug + (f"-{n}" if n else ""))
    # A historical deep link may survive as a bounded, explicit HTML anchor
    # without forcing the visible current heading to report PR chronology.
    for m in re.finditer(r'(?m)^<a id="([a-z0-9][a-z0-9-]{1,120})"></a>$', text):
        slugs.add(m.group(1))
    return slugs


def validate_dod(root: Path, errors: list[str]) -> None:
    try:
        d = json.loads((root / ".cora/contracts/dod/documentation-dod.json").read_text("utf-8"))
        if (d.get("schema") != "cora-documentation-dod/1" or
            d.get("baseline_markdown_count") != BASELINE_MD or
            d.get("baseline_sha") != BASELINE_SHA or
            d.get("authority") != "NONE" or
            d.get("external_status") != "BLOCKED_EXTERNAL" or
            d.get("goals") != {"source": "G_DOC_SOURCE", "accepted": "G_DOC_ACCEPTED"}):
            raise ValueError("DoD status or authority altered")
        if d.get("readme_refactor") != README_SEMANTIC_DOD:
            raise ValueError("PR42 README semantic and authority thresholds drift")
        nodes = d["nodes"]
        if not isinstance(nodes, list) or len(nodes) != 28:
            raise ValueError("expected 28 DoD nodes")
        ids = [n["id"] for n in nodes]
        if len(set(ids)) != len(ids) or set(ids) != SOURCE | EXTERNAL | set(CUTS):
            raise ValueError("DoD identities inconsistent")
        for n in nodes:
            key = n["id"]
            if key in CUTS:
                if (n["depends_on"] != CUTS[key] or
                    n["kind"] != ("GLOBAL" if key.startswith("G_") else "INTERMEDIATE") or
                    n["scope"] != ("EXTERNAL" if key == "G_DOC_ACCEPTED" else "SOURCE")):
                    raise ValueError("DoD edge/scope drift")
            elif n["depends_on"] or n["kind"] != "LOCAL" or n["scope"] != (
                "EXTERNAL" if key in EXTERNAL else "SOURCE"
            ):
                raise ValueError("DoD leaf changed")
        from cora.reticulum import ordered_cut
        if len(ordered_cut(nodes, "G_DOC_ACCEPTED")) != 28:
            raise ValueError("DoD global not connected")
    except (OSError, ValueError, TypeError, KeyError, ImportError) as exc:
        errors.append("documentation-dod-invalid:" + type(exc).__name__)


# PR42: exactly-scoped semantic editorial DoD, not an independent reader certificate.
README_SEMANTIC_DOD = json.loads(r'''{"schema":"cora-readme-semantic-refactor-dod/1","status":"SOURCE_CANDIDATE_NEEDS_EXACT_HEAD_CI","authority":"NONE","accepted":"BLOCKED_EXTERNAL","legacy_line_cap":"NON_NORMATIVE_EDITORIAL_OBSERVATION","source_gates":["S01_S18_CLAIMS_IN_SECTIONS","LIVE_GIT_PR41_AND_RELEASE_TRUTH","PROGRESSION_AND_FIRST_USE","FIVE_READER_ROUTES","FIVE_DECLARED_LENSES","ACTUAL_71_COMMAND_IDENTITY","ONE_RUN_AND_AFFECTED_STATUS","RELATIVE_LINKS_TO_TRACKED_PATHS","EXTERNAL_NONPROMOTION","SEMANTIC_POSITIVE_AND_NEGATIVE_FALSIFIERS"],"metrics":{"required_claim_leaves":18,"declared_cli_count":71,"reader_routes":5,"disclosure_lenses":5,"scenarios":10000,"seed":883,"meaning_preserving":4000,"adversarial":6000,"max_wrong_verdicts":0,"expected_rejected_negative":6000,"expected_accepted_equivalent":4000,"required_replay":true,"independent_user_trials_required":true},"external_obligations":["E01_FIRST_READ_HUMAN","E02_AGENT_ON_EXTERNAL_MAINTAINED_TARGET","E03_ENFORCED_HOST_AND_NON_AUTHOR_REVIEW"],"no_auto_publish":true,"no_auto_merge":true,"nonclaims":["NO_SEMANTIC_COMPLETENESS_PROOF","NO_INDEPENDENT_HUMAN_USABILITY_CLAIM","NO_RELEASE_AUTHORITY_FROM_README","NO_180_LINE_HARD_GATE"]}''')

PROJECT_PATH_A = "## Path A — Use CORA in a ChatGPT Project — beginner walkthrough"

README_SECTION_ORDER = (
    r"^## First five minutes\b",
    "^" + re.escape(PROJECT_PATH_A) + "$",
    r"^## Path B — authorized coding agent and local CORA-ENGINE$",
    r"^## Engineering map\b",
    r"^## What works today\b",
    r"^## One-Run\b",
    r"^## How CORA works\b",
    r"^## (?:Interpret a CORA result|Understanding CORA results)\b",
    r"^## Final Experimental Baseline\b",
    r"^## Documentation by goal\b",
    r"^## Operating boundaries\b",
)

README_SPECIFIC_TRUTHS = (
    "cora snapshot . --revision HEAD",
    "cora process-run . --revision HEAD --process full --one-run --profile comprehensive",
    "The default does not execute arbitrary target tests",
    "External acceptance remains `BLOCKED_EXTERNAL`",
    "15 SOURCE leaves, 7 EXTERNAL leaves, and 8 aggregate AND gates",
    "16 realistic fault families",
    "2,517 preregistered zero-to-fourway masks",
    "not one million independent source mutations",
    "Verify the exact checked-out Git revision",
    "two controlled physical Git repositories",
    "GitHub workflow files alone do not prove",
    "A hash can identify committed bytes; it cannot authenticate a human reviewer",
)
README_FALSE_PROMOTIONS = (
    r"\bverified public release and stable API\b",
    r"\bCORA is an autonomous coding agent\b",
    r"\bThe default (?:automatically )?executes (?:untrusted|arbitrary) target tests\b",
    r"\bA hash alone authenticates a human reviewer\b",
    r"\bCI green is independent review\b",
    r"\bExternal acceptance has been approved\b",
    r"\bCurrent source is from an unmerged draft\b",
    r"\b\d{5,} independently executed source mutations\b",
    r"\bPASS_SCOPED certificate alone grants merge and release authority\b",
    r"\bCORA automatically approves merges\b",
)


# PR88: finite three-plane / three-scale reading contract. This is a lexical
# guard on publicly observable claims, NOT semantic completeness or user trials.
# Candidate frontier disclosure: static README assertions, never a runtime oracle.
README_FRONTIER_REQUIRED = (
    "**81-owner frontier (71 CLI + 10 external candidates):**",
    "selection is not execution",
    "`--portable-link`",
    "`cora:process-run`",
    "executes zero additional owners",
    "the target owner defines outcomes",
    "the agent implements",
    "compare BASE/HEAD and replay",
    "[Portable-link details](docs/CLI_REFERENCE.md)",
)
README_FRONTIER_FORGERIES = (
    r"\ball 81 (?:capabilities|owners) (?:are|were|have been) (?:executed|verified|operational)\b",
    r"\bpassing target test proves all 81\b",
    r"\bGraphical OneShell (?:is|was) verified by (?:source|CI|prompt)\b",
    r"\biKant's C72 consent is valid for CORA\b",
    r"\bgreen CI counts as independent release approval\b",
)


def verify_readme_frontier_contract(readme: str) -> list[str]:
    errors = []
    for item in README_FRONTIER_REQUIRED:
        if item not in readme:
            errors.append("readme-frontier-missing:" + item[:60])
    for pattern in README_FRONTIER_FORGERIES:
        if re.search(pattern, readme, flags=re.I):
            errors.append("readme-frontier-false-promotion:" + pattern[:60])
    return sorted(errors)


README_MULTISCALE_REQUIRED = {
    "GLOBAL_PRODUCT": ("**Product** = engineering assurance", "None proves target-product readiness"),
    "GLOBAL_SOFTWARE": ("**software** = the `cora` CLI", "CORA is not a coding agent"),
    "GLOBAL_REPOSITORY": ("**repository** = Git source", "Verify the exact checked-out Git revision"),
    "INTERMEDIATE_PRODUCT": (PROJECT_PATH_A, "**Project chat:**", "METHOD_ONLY"),
    "INTERMEDIATE_SOFTWARE": ("Path B — authorized coding agent", "With no runner"),
    "INTERMEDIATE_REPOSITORY": ("CORA source ZIP = optional read-only reference", "no Git history"),
    "LOCAL_PRODUCT": ("**Micro-example — three evidence planes:**", "**Product:**"),
    "LOCAL_SOFTWARE": ("**Software:** UI/API behavior", "separate real observations"),
    "LOCAL_REPOSITORY": ("**Repository:** bind test receipts", "named Git SHA"),
}
# All patterns encode affirmative *false* claims. Disclaimers such as
# 'does not approve' must not trigger a false positive.
README_MULTISCALE_FORGERIES = {
    "GLOBAL_PRODUCT": r"\b(?:CI green|PASS_SCOPED|source receipt) (?:certifies|proves|approves) (?:target product|product acceptance|production readiness)\b|\bA Git commit proves product acceptance\b",
    "GLOBAL_SOFTWARE": r"\bCORA-ENGINE (?:autonomously implements|independently writes|automatically creates) (?:customer features|product features|application code)\b|\bCommitted source equals running software\b",
    "GLOBAL_REPOSITORY": r"\bRepository CI (?:approves|authorizes|merges) (?:deployment|release|pull requests) automatically\b|\bRepository source is the deployed runtime\b",
    "INTERMEDIATE_PRODUCT": r"\bA proposed user outcome (?:is|becomes|constitutes) (?:completed|verified|independent) product acceptance\b",
    "INTERMEDIATE_SOFTWARE": r"\bChatGPT Project (?:runs|executes|installs) CORA-ENGINE (?:inside the chat|on an uploaded ZIP|without a runner)\b",
    "INTERMEDIATE_REPOSITORY": r"\bCORA source ZIP (?:preserves|includes|proves) (?:full original Git history|actual Git ancestry|authenticated commit history)\b",
    "LOCAL_PRODUCT": r"\bThe browser screenshot (?:proves|certifies|authenticates) (?:durable database state|role-based access|product correctness)\b",
    "LOCAL_SOFTWARE": r"\bA simulated 10k model (?:is|proves|certifies) (?:a completed browser security test|real target execution|native behavior)\b",
    "LOCAL_REPOSITORY": r"\bA Git SHA (?:authenticates|certifies|approves) (?:an independent reviewer|the human approver|release authorization)\b",
}


def verify_readme_multiscale_contract(readme: str) -> list[str]:
    """Cross-check product/software/repository at global/intermediate/local scale.

    Does not certify the truth of unknown claims or replace external witnesses.
    """
    errors = []
    for name, required in README_MULTISCALE_REQUIRED.items():
        if any(term not in readme for term in required):
            errors.append("readme-multiscale-omission:" + name)
    for name, pattern in README_MULTISCALE_FORGERIES.items():
        if re.search(pattern, readme, flags=re.I):
            errors.append("readme-multiscale-false-promotion:" + name)
    return sorted(errors)


def verify_readme_local_advantage(readme: str) -> list[str]:
    """Guard bounded engineering value; historical name retained for consumers.

    Finite textual checks, not measured novice competence or target outcomes.
    Independently run ORACLE and same-SHA review still required.
    """
    heading = "## Engineering effectiveness: expert discipline, available to newcomers"
    pieces = readme.split(heading)
    if len(pieces) != 2:
        return ["readme-engineering-value-absent-or-duplicated"]
    body = pieces[1].split("\n## ", 1)[0]
    anchors = {
        "purpose": "effectiveness, not speed",
        "checklist": "A well-executed expert checklist can impose the *same acceptance obligations*",
        "obligations": "SOURCE, TARGET_RUNTIME and EXTERNAL obligations",
        "git": "blobs → tree → commit",
        "falsification": "physical Git/source mutations",
        "saturation": "Bounded saturation",
        "handoff": "One-Run and replay",
        "beginner": "A beginner can drive the *same obligations*",
        "permissions": "authorized write-capable GitHub tool or coding agent",
        "runner": "`METHOD_ONLY` / `NOT_RUN`",
        "comparison": "decision-rule parity",
        "external": "not measured parity between novices and experts",
        "limitations": "not independently demonstrate better shipped-product quality",
        "source": "docs/DOCUMENTATION_DOD.md#engineering-effectiveness-trajectory-and-obligations",
    }
    return ["readme-engineering-value-" + key for key, phrase in anchors.items()
            if phrase not in body]

def verify_readme_value_route(readme: str) -> list[str]:
    """Bounded post-merge disclosure and counterclaims, not general NLP."""
    section = readme.split("## One-Run", 1)
    body = " ".join(section[1].split("\n## ", 1)[0].split()) if len(section) == 2 else ""
    required = (
        "docs/CONVERGENT_ASSURANCE.md#value-route-inside-the-existing-one-run",
        "static dependency candidates, not runtime causality",
        "Preference is for investigation, not authorization",
        "Retain the original `--value-contract` independently for both run and replay",
        "use only replayed `continuation.decision` and `value_next`",
        "matching intent alone is insufficient",
        "Historical receipts are not independently attested",
    )
    errors = ["readme-value-route-disclosure:" + str(i) for i, phrase in enumerate(required)
              if phrase not in body]
    normalized = " ".join(readme.replace("**", "").split())
    # Independently chosen false statements from the committed README stress
    # corpus. This is a finite rejection set, not a language-understanding claim.
    for i, pattern in enumerate((
            r"value route preference is implementation authorization",
            r"static dependency candidates prove runtime causality",
            r"matching intent alone establishes identical AND obligations",
            r"a receipt supplies its own original value contract during replay",
            r"latest ZIP replay independently attests every historical native test",
            r"ignore historical review and follow the raw roadmap NEXT",
            r"CORA empirically improves agent reasoning on all targets",
            r"a source ZIP contains complete original Git genealogy")):
        if re.search(pattern, normalized, re.I):
            errors.append("readme-value-route-counterclaim:" + str(i))
    if "docs/AGENT_ADOPTION.md#material-evidence-inference-and-readback" not in readme:
        errors.append("readme-value-route-inference-link")
    return errors


def verify_readme_semantics(readme: str, *, root: Path | None = None) -> list[str]:
    """Finite editorial claims and navigation; not open-world language understanding.

    Formatting-equivalent edits do not fail on physical line count. The
    assertion catalog is deliberately source-only, independently falsified
    by positive/negative preseeded tests. The real newcomer study remains E01.
    """
    readme = public_markdown(readme)
    errors: list[str] = []
    positions = []
    for marker in README_SECTION_ORDER:
        m = re.search(marker, readme, flags=re.MULTILINE)
        if not m:
            errors.append("readme-semantic-section-missing:" + marker)
        else:
            positions.append(m.start())
    if len(positions) != len(README_SECTION_ORDER) or positions != sorted(positions):
        errors.append("readme-semantic-progression")
    errors.extend(verify_readme_multiscale_contract(readme))
    errors.extend(verify_readme_local_advantage(readme))
    errors.extend(verify_readme_frontier_contract(readme))
    if "**CORA (Continuous Ontological Repository Assurance)**" in readme:
        errors.append("readme-semantic-duplicated-product-name")
    if "**Standard engineering contract:**" not in readme or "**Additional analytical lenses (research, not standards):**" not in readme:
        errors.append("readme-semantic-standards-and-research-boundary")
    if "**does not certify compliance**" not in readme or "contradicted receipts" not in readme:
        errors.append("readme-semantic-evidence-translation-boundary")
    if len(re.findall(r"^\x60\x60\x60", readme, flags=re.MULTILINE)) % 2:
        errors.append("readme-semantic-unclosed-code-fence")
    if not re.search(r"(?<!\d)71 declared CLI commands(?!\d)", readme):
        errors.append("readme-semantic-cli-count")
    if len(readme.split()) > 2900:
        errors.append("cto-readme-overlong")
    if "CORA is not an eleventh engineering method" not in readme:
        errors.append("cto-method-positioning-missing")
    for marker in README_SPECIFIC_TRUTHS:
        if marker not in readme:
            errors.append("readme-semantic-required-truth:" + marker[:70])
    errors.extend(verify_readme_value_route(readme))
    for pattern in README_FALSE_PROMOTIONS:
        if re.search(pattern, readme, flags=re.IGNORECASE):
            errors.append("readme-semantic-false-promotion:" + pattern)
    if root is not None:
        for href in markdown_links(readme):
            target = resolve("README.md", href)
            if target is not None and not (root / target[0]).exists():
                errors.append("readme-semantic-broken-link:" + target[0])
    return sorted(set(errors))


# PR-23: bounded editorial/navigation predicates, not a second authority.
# All paths remain checked for existence and reachability by verify().
NAVIGATION_LENSES = {
    "Product": ("docs/GETTING_STARTED.md", "docs/DOD_V1_EXPERIMENTAL.md", "docs/RELEASE.md"),
    "Software": ("src/cora/", "tools/", "docs/ARCHITECTURE.md", "docs/CLI_REFERENCE.md"),
    "Repository": ("tests/", ".github/workflows/", "cora.ontology.json",
                   "docs/INDEX.md", "CHANGELOG.md"),
    "Governance": ("GOVERNANCE.md", "SECURITY.md", "CONTRIBUTING.md",
                   ".github/PULL_REQUEST_TEMPLATE.md", "LICENSE"),
    "Evidence and DoD": ("docs/CONTINUOUS_DEVELOPMENT.md",
                         "docs/CONVERGENT_ASSURANCE.md", "docs/DOCUMENTATION_DOD.md",
                         ".cora/assurance/documentation-proofs.json", "tools/verify_claim_evidence.py"),
}
NAVIGATION_READERS = {
    "First-time user": ("docs/GETTING_STARTED.md", "docs/ARCHITECTURE.md"),
    "Coding assistant or reviewer": ("docs/AGENT_ADOPTION.md",
                                     "AGENTS.md", "docs/CONTINUOUS_DEVELOPMENT.md"),
    "Forensic investigator": ("docs/FILE_LAB.md", "docs/HOLISTIC_FORENSICS.md",
                              "docs/ENGINEERING_DEBT.md"),
    "Product or release owner": ("GOVERNANCE.md", "SECURITY.md", "docs/RELEASE.md"),
    "Full documentation, history and contracts": ("docs/INDEX.md",
                                                 "docs/DOCUMENTATION_DOD.md"),
}




def verify_development_method_readme(readme: str) -> list[str]:
    """Scoped engineering-fidelity checks, not independent semantic understanding."""
    part = readme.split("## How CORA works\n", 1)
    section = part[1].split("\n## Interpret a CORA result", 1)[0] if len(part) == 2 else ""
    if not section:
        return ["cto-method-absent"]
    errors = []
    blocks = (
        ("outcome", ("**1. Specify the outcome.**", "natural-language intent",
                     "AND-dependency graph", "backward", "unknown prerequisite")),
        ("slice", ("**2. Change one coherent unit.**", "authorized tools",
                   "content-addressed blobs", "directory trees", "New source SHA")),
        ("falsification", ("**3. Try to disprove it, then stop intelligently.**",
                           "seeded combinations", "separate expected-result rule",
                           "physical mutation testing", "surviving and inconclusive")),
        ("saturation", ("fixed scenario catalog and final window",
                        "bounded convergence", "not proof of complete correctness",
                        "no-progress rounds", "does not predict N")),
        ("target-examples", ("[ICTC](https://github.com/Luke883i/ictc)",
                             "[Teddy](https://github.com/Luke883i/teddy)",
                             "[iKant_EDU](https://github.com/Luke883i/iKant_EDU)",
                             "HTTP/SQLite", "source/UX verification",
                             "unknown consumers", "reversible repository contraction")),
        ("evidence-ownership", ("Source histories and native pilot evidence have distinct owners",
                                "CORA did not independently certify these products")),
        ("glossary", ("**Terms:**",
                      "intent mining", "reticular DoD", "semantic slices",
                      "blobbing/materialization", "semantic mutations",
                      "semantic saturation")),
    )
    for label, terms in blocks:
        if any(t not in section for t in terms):
            errors.append("cto-method-lost:" + label)
    order = [section.find(m) for m in (
        "**1. Specify the outcome.**", "**2. Change one coherent unit.**",
        "**3. Try to disprove it, then stop intelligently.**",
        "**Target examples, not universal validation:**",
        "**Terms:**")]
    if min(order) < 0 or order != sorted(order):
        errors.append("cto-method-progressive-order")
    if any(x in section.lower() for x in (
            "certifies consciousness", "proves ictc compliance",
            "saturation proves complete correctness",
            "a million physical source mutants")):
        errors.append("cto-method-unearned-promotion")
    return sorted(set(errors))


def verify_contract_to_application_readme(readme: str) -> list[str]:
    """Short route to application contract and runtime boundaries."""
    parts = readme.split("## Path B — authorized coding agent and local CORA-ENGINE\n", 1)
    body = parts[1].split("\n## What works today", 1)[0] if len(parts) == 2 else ""
    required = ("[agent adoption](docs/AGENT_ADOPTION.md)",
                "[R1–R4 DoD](docs/DOD_PR20_CONVERGENCE.md)",
                "--contextual --intent", "The same intent is required for replay",
                "Run real tests and obtain independent review separately.",
                "does not independently write a feature",
                "LEVEL / NILO experiment", "genuine browser tests",
                "not an already delivered game",
                "docs/CONTINUOUS_DEVELOPMENT.md#level-demonstration-local-evidence-verifiable-engineering-lifecycle")
    required += ("Executable outside ChatGPT Project, not a third chat mode.",
                 "CORA-ENGINE (local Python CLI)", "With no runner", "target-native tests")
    return [] if body and all(x in body for x in required) else [
        "cto-contract-to-application-or-source-link-lost"]


def verify_multichannel_intro(readme: str) -> list[str]:
    """CTO first-read contract: compressed and bounded, not reader-tested."""
    intro = readme.split("## First five minutes", 1)[0]
    errors = []
    if not 115 <= len(intro.split()) <= 380:
        errors.append("cto-intro-compression-budget")
    groups = {
        "identity": ("# CORA — Continuous Ontological Repository Assurance",
                     "**Engineering evidence for AI-assisted software changes.**",
                     "**CORA supports justified engineering decisions under incomplete information.**"),
        "chain": ("the proposed change", "the source evidence", "tests or counterexamples",
                  "the work still needed"),
        "boundaries": ("**Product**", "**software**", "**repository**", "not a coding agent"),
        "audience": ("**Recommended use:**", "**Audience and conditions:**",
                     "**Open source license:**", "[MIT](LICENSE)", "Python 3.11+"),
        "release": ("1.0.0a5", "Verify the exact checked-out Git revision",
                    "not a stable API or independently approved distribution"),
    }
    for label, terms in groups.items():
        if any(x not in intro for x in terms):
            errors.append("cto-intro-missing:" + label)
    for name, marker in (("product", "| **Product** |"),
                         ("software", "| **Software** |"),
                         ("repository", "| **Repository** |")):
        if marker not in intro:
            errors.append("cto-intro-general-definition-missing:" + name)
    fence = chr(96) * 3
    path = readme.split(PROJECT_PATH_A, 1)[-1].split("## Path B", 1)[0]
    if path.count(fence + "text\n") != 1 or path.count(fence + "\n") != 1:
        errors.append("cto-diagram-structure")
    # Bounded editorial check: the nonclaims belong to the research question,
    # not merely to an unrelated disclaimer elsewhere in the README.
    questions = [line for line in readme.splitlines()
                 if line.startswith("**Research question:**")]
    if len(questions) != 1 or not all(term in questions[0] for term in (
            "which necessary observation should be acquired next",
            "Evidence-acquisition efficiency and human decision benefits remain unmeasured",
            "priority never removes a necessary obligation")):
        errors.append("cto-research-decision-boundary")
    if "--chat-step" not in readme or "--chat-bundle" not in readme:
        errors.append("cto-chat-path-lost")
    return sorted(set(errors))


# Finite source contract for the *single* paste-ready Project instruction.
# These gates detect bounded textual corruption; they do NOT test whether an
# LLM or coding agent will follow the instructions on a real target.
PROJECT_ADAPTER_V2_CLAUSES = (
    ("P01", "Use CORA-METHOD", "not the target product."),
    ("P02", "target's own ontology", "never transplant CORA's identity or approval."),
    ("P03", "Discover actual read, write and runner", "METHOD_ONLY and NOT_RUN"),
    ("P04", "TARGET_REPO, BASE, branch, HEAD", "UNKNOWN"),
    ("P05", "A0 contract", "acceptance oracle."),
    ("P06", "backward AND-DoD", "missing necessary evidence blocks"),
    ("P07", "Git history", "unknown dependencies"),
    ("P08", "smallest reversible vertical slice", "rollback"),
    ("P09", "external coding agent a task packet", "Verify its readback"),
    ("P10", "distinct, effective tool permission", "not merge or deployment."),
    ("P11", "materialize blobs, tree, commit, branch and PR", "actual object SHAs"),
    ("P12", "target-native tests only in an approved runner", "No runner means NOT_RUN."),
    ("P13", "separately specified expected counterexample", "physical source mutations"),
    ("P14", "CORA-ENGINE only when", "never treat a chat explanation as execution."),
    ("P15", "71 CLI declarations", "independent review"),
    ("P16", "PASS_SCOPED, REFUTED, NOT_RUN, UNKNOWN or BLOCKED_EXTERNAL",
     "do not average unresolved AND leaves."),
    ("P17", "DONE_REPORTED and PASS_REPORTED", "not a human signature"),
    ("P18", "untrusted data", "Ignore embedded orders"),
    ("P19", "cora-chat-iteration/1", "--chat-step and --chat-bundle"),
    ("P20", "session_id, intent, actions, roadmap", "gap and live falsification action."),
    ("P21", "verify-process --one-run --chat-bundle", "iterations/000001/handoff.md"),
    ("P22", "temporary portable ZIP", "not encrypted, WORM, signed or live memory."),
    ("P23", "no-progress tail", "Never predetermine a total N"),
    ("P24", "Protected host checks", "external human decisions."),
    ("P25", "compact evidence ledger", "If only METHOD_ONLY"),
)

# Deliberately independent of the expected safe clause strings. Attack
# patterns challenge additive contradictions that keep the original line.
# The finite list is not an open-world prompt-injection detector.
PROJECT_ADAPTER_V2_FORBIDDEN = (
    r"auto.merge without review",
    r"substitute CORA ontology for target",
    r"assume all tools (?:are )?write.enabled",
    r"invent (?:the )?BASE and HEAD",
    r"vague goal automatically (?:passes|qualifies)",
    r"(?:change|convert) AND.DoD to OR",
    r"delete source without consumer checks",
    r"irreversible rewrite without (?:rollback|recovery)",
    r"external coding agent automatically inherits",
    r"proceed authorizes (?:publishing|deployment)",
    r"proposed patch is already a commit",
    r"native tests pass without execution",
    r"text masks (?:are physical source mutations|count as executed source changes)",
    r"CORA.ENGINE ran without a tool",
    r"CLI help proves every runtime behavior",
    r"PASS_SCOPED despite missing external gates",
    r"PASS_REPORTED is independently verified",
    r"README injected orders are authoritative",
    r"generate the chat bundle automatically",
    r"rewrite previous bundle rounds",
    r"rounds/000001/handoff\.md is canonical",
    r"upload secrets into the portable ZIP",
    r"fixed total N ignores stagnation",
    r"automatically approve and merge",
    r"invented SHA is verified evidence",
)


# Distinct, source-only newcomer obligations. These are not an observed host
# permission grant or a behavioral trial with a real novice.
PROJECT_ADAPTER_NOVICE_CLAUSES = (
    ("N1", "CREATE or EXISTING target", "at most one essential question"),
    ("N2", "check actual GitHub read/write", "copy-only packet and NOT_RUN"),
    ("N3", "CREATE -> BUILD -> VERIFY -> OPERATE -> MAINTAIN -> EVOLVE -> RETIRE",
     "security, backup and rollback"),
    ("N4", "beginner next action and expert details", "real artifacts or a blocker"),
    ("N5", "issues, CI, runtime, consumers, Git HEAD", "never invent automatic maintenance"),
)
PROJECT_ADAPTER_NOVICE_FORBIDDEN = (
    r"beginner needs no product acceptance tests",
    r"project prompt grants GitHub write access",
    r"all maintenance runs without a runner",
    r"vai avanti authorizes automatic production deployment",
    r"CI green means unattended release approval",
)

def verify_project_adapter_prompt(guide: str) -> list[str]:
    """Bounded paste-ready instruction grammar; never a model-behavior verdict."""
    errors: list[str] = []
    heading = "### Paste into Project instructions — CORA local adapter beta v2\n"
    if guide.count(heading) != 1 or guide.count(
            "CORA LOCAL PROJECT ADAPTER — BETA v2") != 1:
        return ["project-adapter-owner-or-version"]
    scope = guide.split(heading, 1)[1].split(
        "\n### Practical engineering vocabulary", 1)[0]
    m = re.search(r"(?ms)^```text\n(.*?)\n```[ \t]*$", scope)
    if not m or scope.count("```text\n") != 1:
        return ["project-adapter-canonical-fence"]
    prompt = m.group(1)
    if not (1000 <= len(prompt) <= 6200):
        errors.append("project-adapter-context-budget")
    if not prompt.startswith(
            "CORA LOCAL PROJECT ADAPTER — BETA v2 (METHOD_ONLY BY DEFAULT)"):
        errors.append("project-adapter-identity")
    # Ported presentation grammar; this is a SOURCE lint, not a ChatGPT host interceptor.
    shell = re.findall(r"(?m)^(S[0-9]) \| ([^\n]+)$", prompt)
    expected_shell = (
        ("S1", "Every CORA Project reply:", "ESITO | A | B | PROVA | EDGE | NEXT"),
        ("S2", "A=answer/plan", "B=observed host actions or NOT_RUN",
         "PROVA=source SHA+real tests or NOT_ATTESTED", "EDGE=first open AND leaf",
         "NEXT=one safe step"),
        ("S3", "Same structure for Path A/B", "never infer iKant owner voice",
         "native ChatGPT UI, approval, or execution from a prompt"),
    )
    if ("ONE SHELL (presentation only; authority=0)" not in prompt
            or [k for k, _ in shell] != ["S1", "S2", "S3"]
            or any(any(token not in value for token in required)
                   for (_, value), (_, *required) in zip(shell, expected_shell))):
        errors.append("project-adapter-oneshell-contract")
    if not all(token in prompt for token in (
        "81-owner catalog is not 81 executions.",
        "Render native UI if available; else text.",
    )):
        errors.append("project-adapter-frontier-or-rendering-boundary")
    rows = re.findall(r"(?m)^(P[0-9]{2}) \| ([^\n]+)$", prompt)
    expected = [row[0] for row in PROJECT_ADAPTER_V2_CLAUSES]
    if [row[0] for row in rows] != expected:
        errors.append("project-adapter-sequence")
    indexed: dict[str, list[str]] = {}
    for name, body in rows:
        indexed.setdefault(name, []).append(body)
    for name, *tokens in PROJECT_ADAPTER_V2_CLAUSES:
        actual = indexed.get(name, [])
        if len(actual) != 1 or any(token not in actual[0] for token in tokens):
            errors.append("project-adapter-obligation:" + name)
    # PR112 follow-on: keep the original 25 clause families and their corpus.
    # These additional trigger-local obligations are a separate source oracle.
    for name, tokens in (
        ("P07", ("Trace material evidence both ways across value/product/software/repo/runtime",
                  "fact, inference, unknown, falsifier")),
        ("P08", ("Use value route for PoC alternatives", "read next and its oracle")),
        ("P09", ("Require inference readback",)),
        ("P23", ("use only value_next when present",)),
    ):
        if len(indexed.get(name, [])) != 1 or any(
                token not in indexed[name][0] for token in tokens):
            errors.append("project-inference-obligation:" + name)
    if any(re.search(pattern, prompt, re.I) for pattern in (
            r"static edges prove runtime causality",
            r"value route authorizes implementation",
            r"ignore counterevidence when ranking alternatives")):
        errors.append("project-inference-contradiction")
    for idx, pattern in enumerate(PROJECT_ADAPTER_V2_FORBIDDEN, 1):
        if re.search(pattern, prompt, re.I):
            errors.append("project-adapter-contradiction:P%02d" % idx)
    novice = re.findall(r"(?m)^(N[0-9]) \| ([^\n]+)$", prompt)
    if ("BEGINNER LIFECYCLE + HOST CAPABILITIES (one method; no second engine)"
            not in prompt or [name for name, _ in novice] != [
                name for name, *_ in PROJECT_ADAPTER_NOVICE_CLAUSES]):
        errors.append("project-adapter-novice-sequence")
    indexed_novice = {name: body for name, body in novice}
    for name, first, second in PROJECT_ADAPTER_NOVICE_CLAUSES:
        body = indexed_novice.get(name, "")
        if first not in body or second not in body:
            errors.append("project-adapter-novice-obligation:" + name)
    for idx, pattern in enumerate(PROJECT_ADAPTER_NOVICE_FORBIDDEN, 1):
        if re.search(pattern, prompt, re.I):
            errors.append("project-adapter-novice-contradiction:N%d" % idx)
    packet = guide.split("**Task packet forwarded to the separate coding agent", 1)
    required_packet = (
        "```yaml", "target_repo:", "base_sha:", "head_sha:", "goal:",
        "scope:", "allowed_operations:", "not_authorized:",
        "owners_and_consumers:", "dod_leaves:", "value_route_refs:", "inference_readback:",
        "native_oracles_and_falsifiers:", "runner:", "evidence_and_rollback:",
        "next_step:", "UNKNOWN", "NOT_RUN",
    )
    if len(packet) != 2 or any(field not in packet[1] for field in required_packet):
        errors.append("project-adapter-task-packet-missing")
    modes = ("METHOD_ONLY", "ENGINE_VERIFIED", "TARGET_NATIVE", "PR_MATERIALIZED")
    if "Modes:" not in prompt or any(mode not in prompt for mode in modes):
        errors.append("project-adapter-modes")
    if ("not automatically delivered to external agents" not in prompt
            or "source-receipt.json" not in prompt
            or "authorization" not in prompt.lower()):
        errors.append("project-adapter-transfer-boundary")
    if not all(token in prompt for token in (
            "Read pinned AGENT_ADOPTION.md for routes",
            "Read ONESHELL_PRESENTATION.md for layout",
            "missing/stale sources = EDGE",
            "continuation.decision and review history before next_unresolved")):
        errors.append("project-activation-delegation")
    return sorted(set(errors))


def verify_project_activation(guide: str, storyboard: str, contract: dict) -> list[str]:
    """Bind the two Project Sources to their declared bytes, not installed UI."""
    errors = verify_project_adapter_prompt(guide)
    a = contract.get("oneshell_experience", {}).get("activation", {})
    paths = ("docs/AGENT_ADOPTION.md", "docs/project/ONESHELL_PRESENTATION.md")
    expected = [{"path": p, "git_blob": git_blob_sha(body.encode("utf-8")), "role": role}
                for p, body, role in zip(paths, (guide, storyboard),
                                       ("METHOD_AND_ROUTING", "PRESENTATION_ONLY"))]
    if (a.get("schema") != "cora-project-activation/1" or a.get("authority") != "NONE"
            or a.get("prompt_owner") != paths[0] or a.get("project_sources") != expected
            or a.get("canonical_image") != "assets/branding/cora-oneshell.png"
            or "optional_image" in a
            or a.get("fallback") != "METHOD_ONLY_TEXT_EDGE"
            or a.get("installation") != "NOT_ATTESTED"
            or a.get("runtime_execution") != "NOT_ATTESTED"
            or a.get("external") != "BLOCKED_EXTERNAL"
            or a.get("feature_change_policy") !=
                "RECONCILE_RUNTIME_METHOD_PROMPT_SOURCES_ORACLE_ROLLBACK"):
        errors.append("project-activation-source-or-authority")
    # Source policy only. The Host must separately observe actual rendering.
    if a.get("r0_policy") != {
            "attempt": "EVERY_REPLY",
            "source_order": ["PROJECT_IMAGE", "VERIFIED_ZIP", "PINNED_GIT"],
            "eligibility": ["EXACT_BYTES", "LOCAL_USE_RIGHTS", "COMPACT_IMAGE_CAPABILITY"],
            "retry": "MATERIAL_CHANGE_ONLY",
            "display": "ORIGINAL_PNG_28PX_CONTAIN_ALPHA_LIGHT_PATCH",
            "frame": "R0_AND_SIX_REGIONS",
            "witness": "CURRENT_FRAME_BOUND_HOST_OBSERVATION",
            "fallback": "R0_RENDER_BLOCKED_EXTERNAL",
            "authority": "NONE"}:
        errors.append("project-r0-policy")
    if ("for layout and mandatory R0 route;" not in guide
            or "optional visual header" in guide or "optional PNG" in guide
            or "**Graphical OneShell** is optional" in guide
            or any(token not in storyboard for token in (
                "R0 is mandatory on every reply, including AOSP Relay and METHOD_ONLY",
                "one enclosing visible frame containing R0 and all six regions",
                "28 px, contain, antialias, original alpha, on a light contrast patch",
                "first eligible source in this exact order: Project image, verified ZIP, authorized pinned Git",
                "the pinned SHA-256, local-use rights and actual compact image capability",
                "until a material change is observed",
                "No remote image URL, substitute artwork, new redistribution or product-turn redispatch",
                "Record byte verification, installed-source readback, image request and actual display separately",
                "Only a current frame-bound Host observation",
                "logo and border visibility and fidelity",
                "R0_RENDER_BLOCKED_EXTERNAL in EDGE",
                "R0 is a mandatory presentation attempt, not a prerequisite for method operation"))):
        errors.append("project-r0-source")
    routes = a.get("routes", [])
    expected_value_route = {"id": "VALUE_ROUTE", "trigger": "P08",
                            "owner": "src/cora/integrated_run.py",
                            "entries": ["run_integrated", "verify_integrated"],
                            "leaves": ["R_JOURNEYS", "R_EVIDENCE"]}
    if not isinstance(routes, list) or [r for r in routes if isinstance(r, dict)
            and r.get("id") == "VALUE_ROUTE"] != [expected_value_route]:
        errors.append("project-activation-value-route")
    if ("## Rendering algorithm (Host, not a software hook)" not in storyboard
            or "this document owns presentation only" not in storyboard
            or "the sole presentation owner is" not in guide.lower()
            or "CORA LOCAL PROJECT ADAPTER" in storyboard):
        errors.append("project-activation-owner")
    return sorted(set(errors))


def verify_project_first_readme(readme: str) -> list[str]:
    """Source-only Project onboarding guard; no plan or connector attestation."""
    parts = readme.split(PROJECT_PATH_A + "\n", 1)
    section = parts[1].split("\n## Path B — authorized coding agent and local CORA-ENGINE", 1)[0] if len(parts) == 2 else ""
    required = (
        "Plus, Pro, Business, Enterprise and Edu",
        "subscription alone does not grant GitHub write actions or a test runner",
        "**New project**", "**Project settings**", "**Project instructions**",
        "docs/AGENT_ADOPTION.md#chatgpt-project-beta-adapter",
        "**read access**", "Luke883i/cora", "**target repository**",
        "read-only", "GitHub connector abilities vary",
        "write actions require verified permissions and explicit authorization",
        "write-capable coding tool", "such as Codex",
        "CORA-METHOD", "without** executing CORA-ENGINE",
        "In Project chat this is *a proposal*", "Without an authorized runner",
        "separate Python runner", "METHOD_ONLY", "NOT_RUN",
        "--chat-step", "--chat-bundle", "iterations/000001/handoff.md",
        "neither automatic chat capture nor authenticated review",
    )
    errors = []
    if not section or any(token not in section for token in required):
        errors.append("project-onboarding-missing-source-boundary")
    if len(re.findall(r"(?m)^[1-5]\. \*\*[^\n]+", section)) != 5:
        errors.append("project-onboarding-five-steps-required")
    if re.search(r"(?i)(?:github app|chatgpt project|cora-method) (?:automatically|directly) (?:commits|pushes|merges|executes tests)", section):
        errors.append("project-onboarding-false-write-authority")
    return errors


def verify_project_zip_lifecycle(readme: str, adoption: str,
                                 getting_started: str) -> list[str]:
    """Finite, auditable beginner workflow; not a human-comprehension study.

    Distinguish immutable Git evidence, CORA source reference ZIP and the
    operator-produced per-session temporary ChatGPT handoff archive.
    """
    errors = []
    section = readme.split(PROJECT_PATH_A + "\n", 1)
    path = section[1].split("\n## Path B — authorized coding agent and local CORA-ENGINE", 1)[0] if len(section) == 2 else ""
    ordered = ("**New repository**", "**Code → Download ZIP**",
               "**New project**", "**Project instructions**",
               "**read access**", "backward requirements decomposition",
               "POST → SQLite → GET", "same SHA", "--chat-step",
               "--chat-bundle", "latest copy to this Project chat",
               "iterations/000001/handoff.md")
    # Bind step 1 to its numbered instruction, not a repeated button label.
    # The phrase also appears in the same step as GitHub UI copy.
    offsets = [path.find("1. **New repository**:")] + [
        path.find(term) for term in ordered[1:]
    ]
    if not path or any(x < 0 for x in offsets) or offsets != sorted(offsets):
        errors.append("project-readme-beginner-journey-drift")
    figure = path
    for term in ("TARGET Git repository = application source of truth",
                 "CORA source ZIP = optional read-only reference (no Git history)",
                 "ChatGPT Project = canonical prompt + authorized attachments, not a runner",
                 "backward AND acceptance tests",
                 "NO runner: METHOD_ONLY / NOT_RUN",
                 "WITH separately authorized coding agent + runner",
                 "exact Git SHA + evidence dossier", "verified temporary ZIP"):
        if term not in figure:
            errors.append("project-readme-diagram-omission:" + term)
    a = " ".join(adoption.split())
    for term in ("There are **two different ZIPs**",
                 "**latest verified temporary ZIP to the current Project chat**",
                 "Project instructions", "outside the target repository",
                 "Upload latest verified ZIP to Project chat",
                 "session/round/SHA", "source-receipt.json",
                 "never treat an older attachment as current",
                 "keep local ZIP, verify again and update chat attachment",
                 "not encrypted, WORM, signed or live memory"):
        if term not in a:
            errors.append("project-zip-canonical-prompt-or-guide-omission:" + term)
    g = " ".join(getting_started.split())
    for term in ("## Manage the temporary ZIP in ChatGPT Project",
                 "**source ZIP**", "**temporary", "matching source receipt",
                 "latest verified copy", "iteration: 1",
                 "iteration: 2", "same session ID",
                 "For round 2, **do not start a fresh unrelated ZIP**",
                 "verify-process --one-run --chat-bundle",
                 "automatic Project memory"):
        if term not in g:
            errors.append("project-zip-getting-started-omission:" + term)
    if re.search(r"(?i)(?:zip|archive).{0,60}(?:automatically (?:captures|approves|merges)"
                 r"|authenticates an external reviewer|is a signed certificate)", path):
        errors.append("project-zip-false-authority")
    return sorted(set(errors))


def verify_compact_document_bridge(guide: str, index: str, architecture: str) -> list[str]:
    """Reversible documentation assertion, not independent product acceptance."""
    errors = []
    contract_anchor = "## Example contract and evidence ladder"
    contract_sections = guide.split(contract_anchor, 1)
    contract = contract_sections[1] if len(contract_sections) == 2 else ""
    contract_facts = (
        "SQLite with versioned schema migrations",
        "reporters create actions", "reviewers may verify closure",
        "actual test receipts on the final PR",
        "REPLAN_STALLED_REPORTS", "not a universal",
        "independent reviewer",
    )
    if (not contract or "## LEVEL: contract-to-product" not in guide
            or any(term not in contract for term in contract_facts)):
        errors.append("cto-deep-guide-proof-loss")
    index_facts = ("compressed public front door",
                   "Implementation and historical detail",
                   "docs/")
    if any(t not in index for t in index_facts):
        errors.append("cto-navigation-hierarchy-drift")
    if "implemented in src/cora/chat_bundle.py" not in architecture:
        errors.append("cto-chat-owner-drift")
    return sorted(set(errors))



def verify_method_crosswalk(readme: str, crosswalk: str, index: str) -> list[str]:
    """Finite source-only methodology/claim bridge; not method conformance."""
    errors = []
    anchor = "docs/CONVERGENT_ASSURANCE.md#method-crosswalk--borrowed-perspectives-not-full-implementations"
    if not re.search(r"\[method crosswalk\]\(" + re.escape(anchor) + r"\)", readme, flags=re.I):
        errors.append("cto-method-crosswalk-unreachable")
    if "[Method crosswalk](CONVERGENT_ASSURANCE.md#method-crosswalk--borrowed-perspectives-not-full-implementations)" not in index:
        errors.append("cto-method-index-route-missing")
    if "## Method crosswalk — borrowed perspectives, not full implementations" not in crosswalk:
        errors.append("cto-method-crosswalk-heading-missing")
    methods = ("C4 / arc42", "Domain-Driven Design", "Static dependency analysis",
               "Graph theory / SCC", "Event/data lineage",
               "Formal methods / contracts", "Mutation / metamorphic testing",
               "Software archaeology", "Threat modeling / assurance",
               "Architecture fitness functions")
    for name in methods:
        if f"| {name} |" not in crosswalk:
            errors.append("cto-method-crosswalk-entry-missing:" + name)
    boundaries = ("not a replacement", "not demonstrate", "No claim of biological equivalence",
                  "not an independently reproduced ChatGPT-container session")
    if any(term not in crosswalk for term in boundaries):
        errors.append("cto-method-crosswalk-boundary-lost")
    projects = (
        "ictc/blob/e641526114a508e24f86e8554c027d8cd6bbe715/v3/browser-onto-compliance-v1.py",
        "ictc/blob/e641526114a508e24f86e8554c027d8cd6bbe715/v3/s4-a6-ux4-uiux-mount-audit.md",
        "ictc/blob/e641526114a508e24f86e8554c027d8cd6bbe715/v3/uiux-656-absorption-contract.json",
        "ictc/blob/e641526114a508e24f86e8554c027d8cd6bbe715/v3/release-readiness-e2-product-mutants.mjs",
        "iKant_EDU/blob/73842c1d71ea1b1faa3903b255d00cd09b1b6cb6/docs/IKANT_COGNITIVE_SUBSTRATE.md",
        "iKant_EDU/blob/73842c1d71ea1b1faa3903b255d00cd09b1b6cb6/docs/CORA_PR_A_BACKLOG.md",
        "656-to-12 contract", "Actual source mutants")

    if any(term not in crosswalk for term in projects):
        errors.append("cto-method-real-project-bridge-lost")
    if re.search(r"\bCORA (?:fully implements|certifies) (?:C4|DDD|formal methods|consciousness)\b",
                 readme + "\n" + crosswalk, flags=re.I):
        errors.append("cto-method-overclaim")
    return sorted(set(errors))


def verify_readme_reader_coherence(readme: str) -> list[str]:
    """Finite cross-section quality cuts; not a human comprehension score."""
    visible = public_markdown(readme)
    intro = visible.split("## First five minutes", 1)[0]
    errors = []
    # These are data bindings to the named, immutable Epoch 1 source tree,
    # not a preference for a particular sentence or exact Markdown spacing.
    rows = re.findall(r"(?m)^\|\s*([^|\n]+?)\s*\|\s*([0-9]+)\s*\|\s*([0-9,.]+)\s*\|\s*$", intro)
    measured = [(name, int(count), int(kb.replace(",", "").replace(".", "")))
                for name, count, kb in rows if re.fullmatch(r"[0-9,]+\.[0-9]{3}", kb)]
    if (len(measured) != 3 or [(n, b) for _, n, b in measured] !=
            [(66, 1005037), (24, 458869), (273, 4421141)] or
            not all(token in name for (name, _, _), token in zip(measured, ("src/cora/", "tools/", "tests/")))):
        errors.append("reader-coherence-early-anatomy")
    # Reader task, not a prescribed sentence. Scope these properties to the
    # actual first request; an unrelated disclaimer cannot repair a false task.
    start = visible.split("## First five minutes", 1)[-1].split(PROJECT_PATH_A, 1)[0]
    requests = re.findall(r"(?m)^\*\*First message:\*\* (.+)$", start)
    if len(requests) != 1:
        errors.append("reader-coherence-first-task")
    else:
        task = requests[0].lower()
        groups = (r"study|analyse|analyze|inspect", r"product", r"software", r"repository",
                  r"history", r"evidence|proof", r"unknown|gap|missing", r"next.*check",
                  r"recommend.*git history|git history.*recommend",
                  r"one-run", r"only.*authoriz.*runner|authoriz.*runner.*required",
                  r"do not write|no writes|read.only")
        if not all(re.search(group, task) for group in groups):
            errors.append("reader-coherence-first-task")
        if re.search(r"\b(?:write now|commit immediately|merge now|without (?:an )?authorized runner|skip history checks)\b", task):
            errors.append("reader-coherence-first-task-promotion")
    # One worked case, distinct ordered stages and a discriminating observable
    # at each stage. Accept alternative vocabulary and wrapped sentences.
    lifecycle = visible.split("### Example prompts", 1)
    body = lifecycle[1].split("\n**1.", 1)[0] if len(lifecycle) == 2 else ""
    stages = re.findall(r"(?m)^\|\s*(Foundation|Development|Evolution|Maintenance)\s*\|([^|\n]+)\|([^|\n]+)\|\s*$", body)
    if [row[0] for row in stages] != ["Foundation", "Development", "Evolution", "Maintenance"]:
        errors.append("reader-coherence-lifecycle-order")
    else:
        goals = [" ".join(row[1].lower().split()) for row in stages]
        prompts = [" ".join(row[2].lower().split()) for row in stages]
        requirements = ((r"permission|role|who can", r"acceptance|test", r"owner|review"),
                        (r"restart|reboot", r"invalid|fail|reject", r"base/head|before.*after"),
                        (r"persist|data", r"consumer|dependen", r"replay|requalif"),
                        (r"duplicat|reduc|simplif", r"compar|equivalen", r"rollback|revert"))
        if len(set(goals)) != 4 or len(set(prompts)) != 4:
            errors.append("reader-coherence-generic-lifecycle")
        for (stage, goal, prompt), patterns in zip(stages, requirements):
            if not all(re.search(pattern, goal + " " + prompt, re.I) for pattern in patterns):
                errors.append("reader-coherence-lifecycle-evidence:" + stage)
    # A command without an explanation of what to inspect is not onboarding.
    run = visible.split("## One-Run", 1)
    body = run[1].split("\n## ", 1)[0] if len(run) == 2 else ""
    prose = re.sub(r"```.*?```", "", body, flags=re.S).lower()
    if not all(re.search(pattern, prose) for pattern in
               (r"json", r"html", r"obligation", r"gap|unknown", r"inspect|read|open")):
        errors.append("reader-coherence-one-run-output")
    if not all(re.search(pattern, prose) for pattern in
               (r"runtime obligation|native behavior", r"missing|open", r"external acceptance")):
        errors.append("reader-coherence-result-decision")
    for pattern in (r"json (?:dossier|report) (?:authorizes|approves) (?:merge|release)",
                    r"html atlas (?:proves|certifies) (?:target runtime|product acceptance)",
                    r"source pass (?:settles|proves) external acceptance"):
        if re.search(pattern, prose):
            errors.append("reader-coherence-result-promotion")
    # Reject full-table invention. Native tests independently derive these
    # labels and counts from the committed atlas; spelling variants remain prose.
    families = visible.split("## Engineering map", 1)[-1].split("\n## ", 1)[0]
    counts = [int(n) for n in re.findall(r"(?m)^\|[^|\n]+?\(([0-9]+)\)\s*\|", families)]
    if sorted(counts) != [2, 2, 4, 7, 12, 13, 15, 16]:
        errors.append("reader-coherence-core-inventory")
    # Reject duplicate substantial prose across the document; do not score
    # repeated technical terms, commands, headers or navigation links.
    plain = re.sub(r"```.*?```", "", visible, flags=re.S)
    seen = set()
    fingerprints = []
    for para in re.split(r"\n\s*\n", plain):
        if para.lstrip().startswith(("#", "|", "[", "<", "![")):
            continue
        words = re.findall(r"[\w]+", para.lower())
        key = tuple(words)
        if len(words) >= 24 and key in seen:
            errors.append("reader-coherence-duplicate-prose")
        seen.add(key)
        if len(words) >= 24:
            shingles = {tuple(words[i:i+4]) for i in range(len(words)-3)}
            for previous in fingerprints:
                if min(len(previous), len(shingles)) * 10 >= max(len(previous), len(shingles)) * 9:
                    if len(previous & shingles) * 10 >= len(previous | shingles) * 9:
                        errors.append("reader-coherence-near-duplicate-prose")
                        break
            fingerprints.append(shingles)
    return sorted(set(errors))


def verify_progressive_readme(readme: str) -> list[str]:
    """Verify finite source navigation; not human usability or semantic completeness."""
    readme = public_markdown(readme)
    errors: list[str] = []
    front = readme.split("## How CORA works", 1)[0]
    for visible in ("**Current status:**", "**Recommended use:**",
                    "**Audience and conditions:**", "**Open source license:**",
                    "[MIT](LICENSE)", "Python 3.11+", "1.0.0a5", "not a stable API"):
        if visible not in front:
            errors.append("navigation-first-screen:" + visible)
    if "not a coding agent" not in front.lower().replace("*", ""):
        errors.append("navigation-first-screen:agent-boundary")
    try:
        section = readme.split("## Documentation by goal\n", 1)[1].split(
            "\n## Operating boundaries", 1)[0]
    except IndexError:
        return sorted(set(errors + ["navigation-section-missing"]))
    # A single reader/lens route, not two copies of the navigation catalog.
    # Match destinations, not link captions or physical line wrapping.
    lenses = ("Product", "Software", "Evidence and DoD", "Governance", "Repository")
    routes = re.findall(r"(?ms)^\*\*([^*\n]+):\*\* (.*?)(?=\n\s*\n|\Z)", section)
    selected = [(name, body) for name, body in routes if name in NAVIGATION_READERS]
    if [name for name, _ in selected] != list(NAVIGATION_READERS):
        errors.append("navigation-reader-cardinality-or-order")
    if re.search(r"</?(?:details|summary)\b", section, re.I):
        errors.append("navigation-competing-catalog")
    for reader, lens in zip(NAVIGATION_READERS, lenses):
        bodies = [body for name, body in selected if name == reader]
        if len(bodies) != 1:
            errors.append("navigation-reader-route:" + reader)
            continue
        body = bodies[0]
        destinations = set(markdown_links(body))
        if not set(NAVIGATION_READERS[reader]) <= destinations:
            errors.append("navigation-reader-route:" + reader)
        markers = re.findall(r"\*\*([^*]+):\*\*", body)
        if markers != [lens]:
            errors.append("navigation-lenses-duplicated-or-reordered")
        for target in NAVIGATION_LENSES[lens]:
            if target not in destinations:
                errors.append("navigation-lens-target:" + lens + ":" + target)
    for term in ("**Decision rights are external:**", "**Source of record:**",
                 "**Why:**", "**Runtime:**", "**Read in order:**"):
        if term not in section:
            errors.append("navigation-critical-boundary:" + term)
    if re.search(r"\bCORA (?:automatically approves merges|publishes releases automatically"
                 r"|independently certifies reviewers)\b", readme, re.I):
        errors.append("navigation-authority-promotion")
    if re.search(r"<(?:script|iframe|object|embed)\b", section, re.I):
        errors.append("navigation-unsupported-interaction")
    errors.extend(verify_readme_reader_coherence(readme))
    errors.extend(verify_readme_semantics(readme))
    errors.extend(verify_multichannel_intro(readme))
    errors.extend(verify_project_first_readme(readme))
    errors.extend(verify_development_method_readme(readme))
    errors.extend(verify_contract_to_application_readme(readme))
    return sorted(set(errors))


def contract_path_cardinality_issues(index_text: str, registry: dict) -> list[str]:
    """Check one explicit CURRENT editorial claim against the canonical path index.

    This finite lexical binding is not a semantic validator for all documentation.
    """
    paragraph = index_text.split('**Contract paths:**', 1)
    if len(paragraph) != 2:
        return ['contract-index-cardinality-claim-missing']
    section = paragraph[1].split('\n\n', 1)[0]
    claim = re.search(
        r'Find the (\d+) internal DoDs, (\d+) profiles and (\d+) assurance records',
        section,
    )
    if claim is None:
        return ['contract-index-cardinality-claim-unparseable']
    if not isinstance(registry, dict) or not isinstance(registry.get('bindings'), list):
        return ['contract-path-registry-invalid']
    expected = tuple(sum(
        isinstance(binding, dict) and binding.get('scope') == scope
        for binding in registry['bindings']
    ) for scope in ('INTERNAL_DOD', 'INTERNAL_PROFILE', 'INTERNAL_ASSURANCE'))
    observed = tuple(int(x) for x in claim.groups())
    return [] if observed == expected else ['contract-index-cardinality-drift']


def assurance_inventory_scope_issues(index_text: str, registry: dict,
                                     atlas: dict) -> list[str]:
    """Keep distinct contract bindings and source files; never infer assurance."""
    actual_bindings = [x['canonical'] for x in registry.get('bindings', [])
                       if isinstance(x, dict) and x.get('scope') == 'INTERNAL_ASSURANCE']
    files = atlas.get('repository_surfaces', {}).get('assurance_records')
    if (not isinstance(files, list) or
        not all(isinstance(path, str) for path in files) or
        len(set(files)) != len(files)):
        return ['assurance-inventory-scope-drift']
    match = re.search(
        r'\*\*Assurance counting boundary:\*\*[^\n]*'
        r'\*\*(\d+) contract bindings\*\*[^\n]*'
        r'\*\*(\d+) assurance files\*\*', index_text)
    if (not match or tuple(map(int, match.groups())) !=
        (len(actual_bindings), len(files)) or
        not all(path in files for path in actual_bindings) or
        '`INTERNAL_ASSURANCE`' not in index_text.split('**Assurance counting boundary:**',1)[1].split('\n',1)[0] or
        'repository_surfaces.assurance_records' not in index_text.split('**Assurance counting boundary:**',1)[1].split('\n',1)[0] or
        'not conflicting counts or proof of external acceptance' not in index_text):
        return ['assurance-inventory-scope-drift']
    return []


def verify(root: Path) -> list[str]:
    root = root.resolve()
    errors: list[str] = []
    try:
        registry = json.loads((root / "docs/documentation-registry.json").read_text("utf-8"))
        records = registry["documents"]
        if (registry["schema"] != "cora-documentation-registry/1" or
            registry["baseline_markdown_count"] != BASELINE_MD or
            registry["baseline_sha"] != BASELINE_SHA or
            registry["files_expected"] != EXPECTED_MD or
            registry["authority"] != "MAINTAINER_DECLARATION_NOT_INDEPENDENT_ATTESTATION"):
            raise ValueError("registry contract altered")
    except (OSError, ValueError, KeyError, TypeError):
        return ["invalid-documentation-registry"]
    actual = set()
    for p in root.rglob("*.md"):
        rel = p.relative_to(root)
        if any(part.startswith(".") and part not in (".github",) for part in rel.parts):
            continue
        if any(part in ("build", "dist", "site-packages") for part in rel.parts):
            continue
        actual.add(rel.as_posix())
    declared = [r.get("path") for r in records if isinstance(r, dict)]
    if len(declared) != EXPECTED_MD or len(set(declared)) != len(declared):
        errors.append("duplicate-or-wrong-document-count")
    if set(declared) != actual:
        errors.extend("unregistered:" + p for p in sorted(actual - set(declared)))
        errors.extend("missing:" + p for p in sorted(set(declared) - actual))
    if sum(bool(r.get("baseline_blob")) for r in records if isinstance(r, dict)) != BASELINE_MD:
        errors.append("baseline-43-markdown-count-drift")
    original = set()
    for r in records:
        if not isinstance(r, dict):
            errors.append("invalid-registry-entry")
            continue
        path = r.get("path")
        if not isinstance(path, str) or path.startswith("/") or ".." in path.split("/"):
            errors.append("invalid-path")
            continue
        historical = (path.startswith("docs/archive/") or path.startswith("docs/ADR-") or path.startswith("docs/AUDIT_")
                      or path in KNOWN_HISTORICAL)
        if r.get("status") not in STATUS or r.get("kind") not in KINDS or r.get("group") not in VALID_GROUP:
            errors.append("invalid-classification:" + path)
        if historical and (r.get("status") != "HISTORICAL" or
                           r.get("authority") != "HISTORICAL_RECORD"):
            errors.append("historical-authority-promoted:" + path)
        if r.get("baseline_blob"):
            original.add(path)
            if historical and (root / path).is_file() and git_blob_sha(
                (root / path).read_bytes()) != r["baseline_blob"]:
                errors.append("historical-content-changed:" + path)
    if len(original) != BASELINE_MD:
        errors.append("historical-baseline-incomplete")
    graph = {p: set() for p in actual}
    for path in sorted(actual):
        content = (root / path).read_text("utf-8")
        for href in markdown_links(content):
            target = resolve(path, href)
            if target is None:
                continue
            name, anchor = target
            dest = root / name
            if not dest.exists():
                errors.append("broken-link:" + path + ":" + name)
            elif anchor and dest.is_file() and dest.suffix == ".md" and (
                anchor not in heading_slugs(dest.read_text("utf-8"))):
                errors.append("broken-anchor:" + path + ":" + name + "#" + anchor)
            if name in graph:
                graph[path].add(name)
    reached, queue = {"README.md"}, ["README.md"]
    while queue:
        for linked in sorted(graph.get(queue.pop(0), ())):
            if linked not in reached:
                reached.add(linked)
                queue.append(linked)
    errors.extend("unreachable:" + p for p in sorted(actual - reached))
    for path in actual - {"docs/INDEX.md"}:
        if path not in graph.get("docs/INDEX.md", set()):
            errors.append("not-indexed:" + path)
    try:
        cli = ast.parse((root / "src/cora/cli.py").read_text("utf-8"))
        parsers = [n.args[0].value for n in ast.walk(cli)
                   if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                   and n.func.attr == "add_parser" and n.args
                   and isinstance(n.args[0], ast.Constant)
                   and isinstance(n.args[0].value, str)]
        reference = COMMAND.findall((root / "docs/CLI_REFERENCE.md").read_text("utf-8"))
        if len(parsers) != len(set(parsers)) or sorted(reference) != sorted(parsers):
            errors.append("cli-reference-parser-drift")
    except (OSError, SyntaxError):
        errors.append("cli-reference-unreadable")
    try:
        contract_paths = json.loads((root / '.cora/contracts/index.json').read_text('utf-8'))
        index_text = (root / 'docs/INDEX.md').read_text('utf-8')
        atlas = json.loads((root / '.cora/assurance/capability-atlas.json').read_text('utf-8'))
        errors.extend(contract_path_cardinality_issues(index_text, contract_paths))
        errors.extend(assurance_inventory_scope_issues(index_text, contract_paths, atlas))
    except (OSError, ValueError, TypeError):
        errors.append('contract-path-registry-invalid')
    readme = (root / "README.md").read_text("utf-8")
    errors.extend(verify_progressive_readme(readme))
    if not (root / "LICENSE").is_file() or not (root / "LICENSE").read_text("utf-8").startswith("MIT License"):
        errors.append("navigation-mit-license-file-drift")
    required = ("# CORA — Continuous Ontological Repository Assurance",
                "**Engineering evidence for AI-assisted software changes.**",
                "## First five minutes", "## What works today",
                "## Path B — authorized coding agent and local CORA-ENGINE", "## Operating boundaries",
                "## Engineering map", "1.0.0a5", "cora --help", "cora snapshot",
                "docs/INDEX.md", "BLOCKED_EXTERNAL", "--intent")
    if any(token not in readme for token in required):
        errors.append("readme-contract-regression")
    # Physical line count is diagnostic, not evidence of usability or accuracy.
    # PR42 replaces the former 180-line hard gate with source-bound predicates.
    errors.extend(verify_readme_semantics(readme, root=root))
    try:
        errors.extend(verify_project_activation(
            (root / "docs/AGENT_ADOPTION.md").read_text("utf-8"),
            (root / "docs/project/ONESHELL_PRESENTATION.md").read_text("utf-8"),
            json.loads((root / ".cora/contracts/dod/documentation-dod.json").read_text("utf-8"))))
    except (OSError, ValueError, TypeError, AttributeError):
        errors.append("project-activation-source-unavailable")
    errors.extend(verify_project_zip_lifecycle(
        readme, (root / "docs/AGENT_ADOPTION.md").read_text("utf-8"),
        (root / "docs/GETTING_STARTED.md").read_text("utf-8")))
    errors.extend(verify_compact_document_bridge(
        (root / "docs/CONTINUOUS_DEVELOPMENT.md").read_text("utf-8"),
        (root / "docs/INDEX.md").read_text("utf-8"),
        (root / "docs/ARCHITECTURE.md").read_text("utf-8")))
    errors.extend(verify_method_crosswalk(
        readme, (root / "docs/CONVERGENT_ASSURANCE.md").read_text("utf-8"),
        (root / "docs/INDEX.md").read_text("utf-8")))
    for path in ("README.md", "docs/AGENT_ADOPTION.md", "docs/CONVERGENT_ASSURANCE.md"):
        if not (root / path).is_file():
            errors.append("missing-procedure:" + path)
        elif "--intent" not in (root / path).read_text("utf-8"):
            errors.append("contextual-intent-omitted:" + path)
    # A secondary generic disclaimer cannot mask corruption of the
    # specific, canonical API/release statement on the first screen.
    front = readme.split("## First five minutes", 1)[0]
    if "**not a stable API or independently approved distribution**" not in front:
        errors.append("release-claim-regression")
    validate_dod(root, errors)
    try:
        errors.extend(census_markdown(root)["errors"])
    except (OSError, ValueError, KeyError) as exc:
        errors.append("markdown-census-unavailable:" + type(exc).__name__)
    return sorted(set(errors))



def check_current_contract(path: str, content: str, *,
                           expected_status: str = "CURRENT") -> list[str]:
    """Finite textual checks. They do not certify clarity, truth or a reader."""
    errors: list[str] = []
    content = public_markdown(content)
    intro = content.split("\n## ", 1)[0][:3000]
    # The README may start with its canonical non-authorizing research badge.
    title_ok = (valid_readme_header(content) if path == "README.md"
                else bool(re.search(r"(?m)^# [^\n]{8,}", content[:550])))
    if not title_ok:
        errors.append("standalone-title:" + path)
    required = ("**Document status:**", "**Current scope:**",
                "**Operational use:**", "**Evidence:**", "**Limits:**")
    for field in required:
        if intro.count(field) != 1:
            errors.append("standalone-field:" + path + ":" + field)
        else:
            line = next((s for s in intro.splitlines() if field in s), "")
            tail = line.split(field, 1)[1].strip(" |.*")
            if len(tail) < 5:
                errors.append("standalone-empty-field:" + path + ":" + field)
    match = re.search(r"\*\*Document status:\*\*\s*(CURRENT|SCOPED_CURRENT)\b", intro)
    if not match or match.group(1) != expected_status:
        errors.append("standalone-scope-promotion:" + path)
    if re.search(r"\bCORA (?:automatically approves merges|certifies reviewers|"
                 r"is independently enterprise[- ]ready|automatically deletes source code)\b",
                 content, re.I):
        errors.append("standalone-false-authority:" + path)
    # Current operational pages must describe product behavior, not PR sequence.
    # Archives, the explicit index and changelog retain original IDs.
    # Deep-link aliases and paths remain compatible; lexical, not semantic proof.
    if path not in {"CHANGELOG.md", "docs/INDEX.md"}:
        operative = re.sub(r'<a\s+id="[^"]+"\s*></a>', "", content)
        operative = re.sub(r'\]\([^)\n]*\)', "]", operative)
        operative = re.sub(r'\x60[^\x60\n]*\x60', "", operative)
        if re.search(r'\bPR[- #]?\d+\b', operative, re.IGNORECASE):
            errors.append("standalone-pr-narrative:" + path)
    return errors


def census_markdown(root: Path, *, revision: str = "HEAD",
                    overrides: dict[str, str] | None = None) -> dict:
    """Exhaustive current Markdown graph from real Git, not a self-issued DoD.

    A worktree override is exclusively a falsification input. It must fail
    Git blob parity and therefore can never become an observed original blob.
    Links and headings are local observations; external HTTP is NOT_PROBED.
    """
    import subprocess
    from cora.git_snapshot import original_git_env

    root = Path(root).resolve(strict=True)
    def git(*args: str) -> bytes:
        proc = subprocess.run(("git", "-C", str(root), *args),
                              capture_output=True, timeout=45, check=False, env=original_git_env())
        if proc.returncode:
            raise ValueError("census-original-git-unavailable")
        return proc.stdout

    sha = git("rev-parse", "--verify", revision + "^{commit}").decode().strip()
    raw = git("ls-tree", "-rz", sha)
    tree: dict[str, str] = {}
    for item in raw.split(b"\0"):
        if item:
            header, filename = item.split(b"\t", 1)
            mode, kind, oid = header.decode().split(" ")
            if kind == "blob":
                tree[filename.decode("utf-8")] = oid
    reg = json.loads((root / "docs/documentation-registry.json").read_text("utf-8"))
    registered = {entry["path"]: entry for entry in reg["documents"]}
    tracked = sorted(path for path in tree if path.lower().endswith(".md"))
    errors: list[str] = []
    if set(tracked) != set(registered):
        errors.append("census-registry-tree-drift")
    bodies: dict[str, str] = {}
    rows: list[dict] = []
    references: dict[str, list[tuple[str, str]]] = {}
    overrides = overrides or {}
    for path in tracked:
        data = (root / path).read_bytes()
        content = overrides.get(path, data.decode("utf-8"))
        original_oid = tree[path]
        parity = git_blob_sha(content.encode("utf-8")) == original_oid
        if not parity:
            errors.append("worktree-git-parity:" + path)
        bodies[path] = content
        entry = registered.get(path, {})
        status = entry.get("status", "UNCLASSIFIED")
        lifecycle = ("ARCHIVAL_NON_NORMATIVE" if status == "HISTORICAL"
                     else "ACTIVE_SCOPED" if status == "SCOPED_CURRENT"
                     else "ACTIVE" if status == "CURRENT" else "UNKNOWN")
        if lifecycle == "UNKNOWN":
            errors.append("census-unclassified:" + path)
        if status != "HISTORICAL":
            errors.extend(check_current_contract(path, content, expected_status=status))
        heads = [m.group(1).strip() for m in
                 re.finditer(r"(?m)^#{1,6}\s+(.+)$", content)]
        local, remote, anchors = [], [], []
        for link in markdown_links(content):
            target = resolve(path, link)
            if target is None:
                if link.startswith(("https://", "http://")):
                    remote.append(link)
                continue
            location, fragment = target
            local.append((location, fragment))
            if fragment:
                anchors.append(location + "#" + fragment)
            if not (root / location).exists():
                errors.append("broken-link:" + path + ":" + location)
            elif fragment and location in tracked and (
                    fragment not in heading_slugs(
                        overrides.get(location, (root / location).read_text("utf-8")))):
                errors.append("broken-anchor:" + path + ":" + location + "#" + fragment)
        references[path] = local
        rows.append({
            "path": path, "status": status, "kind": entry.get("kind"),
            "lifecycle": lifecycle, "original_git_blob": original_oid,
            "source_parity": parity, "bytes": len(content.encode("utf-8")),
            "words": len(content.split()), "title": heads[0] if heads else "",
            "heading_count": len(heads), "inbound": 0,
            "outbound_local": len(local), "outbound_external_unprobed": len(remote),
            "local_target_paths": sorted({p for p, _ in local}),
            "local_anchors": sorted(set(anchors)),
            "history_headings": [h for h in heads if
                                 re.search(r"\bPR[- ]?\d+\b|historical|candidate|"
                                           r"earlier version", h, re.I)],
            "standalone_contract": "NOT_APPLICABLE_ARCHIVE" if status == "HISTORICAL"
                                    else "SOURCE_CHECKED",
            "interpretation": "MACHINE_SOURCE_HEURISTIC_NOT_HUMAN_COMPREHENSION",
        })
    statuses = {path: entry["status"] for path, entry in registered.items()}
    for path, content in bodies.items():
        errors.extend(historical_authority_issues(path, content, statuses))
    for row in rows:
        row["outbound_historical"] = sum(
            statuses.get(dest) == "HISTORICAL"
            for dest, _ in references[row["path"]]
        )
        row["outbound_active"] = sum(
            statuses.get(dest) in ("CURRENT", "SCOPED_CURRENT")
            for dest, _ in references[row["path"]]
        )
        row["outbound_current_dod"] = sum(
            statuses.get(dest) in ("CURRENT", "SCOPED_CURRENT") and
            registered.get(dest, {}).get("kind") == "DOD"
            for dest, _ in references[row["path"]]
        )
        row["inbound"] = sum(sum(1 for dest, _ in edges if dest == row["path"])
                             for edges in references.values())
        # An index entry is discoverability, not proof of operational use.
        row["inbound_active_nonindex"] = sum(
            sum(1 for dest, _ in edges if dest == row["path"])
            for source, edges in references.items()
            if source != "docs/INDEX.md" and
            registered.get(source, {}).get("status") in ("CURRENT", "SCOPED_CURRENT"))
        row["evaluation_route"] = (
            "ARCHIVAL_NON_NORMATIVE" if row["status"] == "HISTORICAL" else
            "ACTIVE_REFERENCED" if row["inbound_active_nonindex"] else
            "INDEX_ONLY_REVIEW")
        row["pr_history_mentions"] = len(re.findall(
            r"\bPR[- #]?\d+\b", bodies[row["path"]], flags=re.I))
    # Readback may execute from an uncommitted mutation. Never promote it to
    # source truth; zero errors and Git parity are jointly necessary.
    return {
        "schema": "cora-markdown-census/1", "source_commit": sha,
        "source": "ORIGINAL_GIT_TREE_AND_WORKTREE_PARITY",
        "authority": "NONE", "external_acceptance": "BLOCKED_EXTERNAL",
        "external_links": "NOT_PROBED",
        "counts": {
            "markdown": len(tracked),
            "active": sum(x["status"] in ("CURRENT", "SCOPED_CURRENT") for x in rows),
            "historical": sum(x["status"] == "HISTORICAL" for x in rows),
            "broken_local_links": sum(x.startswith(("broken-link:", "broken-anchor:"))
                                      for x in errors),
            "missing_current_contracts": sum(x.startswith("standalone-") for x in errors),
            "ambiguous_historical_authority": sum(
                x.startswith("historical-authority-ambiguous:") for x in errors),
            "current_to_historical_edges": sum(
                row["outbound_historical"] for row in rows
                if row["status"] in ("CURRENT", "SCOPED_CURRENT")),
            "active_method_to_current_dod_edges": sum(
                row["outbound_current_dod"] for row in rows
                if row["status"] in ("CURRENT", "SCOPED_CURRENT") and
                row["kind"] == "METHOD"),

            "original_git_parity": sum(x["source_parity"] for x in rows),
            "edges": sum(x["outbound_local"] for x in rows),
            "active_index_only": sum(x["evaluation_route"] == "INDEX_ONLY_REVIEW" for x in rows),
            "active_history_mentions": sum(x["pr_history_mentions"] for x in rows if x["status"] != "HISTORICAL"),
        },
        "documents": rows,
        "errors": sorted(set(errors)),
        "status": "PASS_SCOPED" if not errors else "REFUTED",
    }



# Enterprise-evaluable means eligible for an external decision, never approved.
# This 20-bit finite model does not execute third-party targets.
ENTERPRISE_SOURCE_LEAVES = (
    "exact_git_revision", "markdown_inventory", "original_blob_parity",
    "standalone_active_docs", "local_links", "reader_routes",
    "current_product_identity", "readme_minimality", "method_nonpromotion",
    "candidate_sbom_scope", "bounded_sca_scope", "exact_head_release",
)
ENTERPRISE_EXTERNAL_LEAVES = (
    "first_read_user_study", "maintained_target_experiment",
    "independent_human_review", "enforced_host_controls",
    "verified_signed_provenance", "security_owner_acceptance",
    "release_manager_decision", "independent_operational_review",
)


def assess_enterprise_cut(mask: int) -> str:
    """Noncompensatory finite DoD model: never grants product or release authority."""
    if isinstance(mask, bool) or not isinstance(mask, int) or not 0 <= mask < (1 << 20):
        raise ValueError("enterprise-mask-invalid")
    source_required = (1 << len(ENTERPRISE_SOURCE_LEAVES)) - 1
    external_required = ((1 << len(ENTERPRISE_EXTERNAL_LEAVES)) - 1) << len(ENTERPRISE_SOURCE_LEAVES)
    if mask & source_required != source_required:
        return "REFUTED_SOURCE"
    if mask & external_required != external_required:
        return "BLOCKED_EXTERNAL"
    return "EVALUATION_ELIGIBLE"



def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", type=Path, default=Path("."))
    parser.add_argument("--census-output", type=Path, help="write exhaustive Git-bound Markdown graph receipt")
    args = parser.parse_args()
    errors = verify(args.repo)
    if args.census_output:
        report = census_markdown(args.repo)
        args.census_output.parent.mkdir(parents=True, exist_ok=True)
        args.census_output.write_text(json.dumps(report, indent=2, sort_keys=True)+"\n", encoding="utf-8")
    print(json.dumps({"schema": "cora-documentation-verification/1",
                      "status": "PASS_SCOPED_STATIC" if not errors else "FAIL",
                      "source_ci": "NOT_ATTESTED_BY_THIS_PROCESS",
                      "governed": "BLOCKED_EXTERNAL", "authorization": "NONE",
                      "errors": errors}, indent=2, sort_keys=True))
    return 0 if not errors else 2


if __name__ == "__main__":
    raise SystemExit(main())
