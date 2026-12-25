![AOSP — experimental method](.github/aosp-programme.svg)

# CORA — Continuous Ontological Repository Assurance

**Engineering evidence for AI-assisted software changes.**

**CORA supports justified engineering decisions under incomplete information.** When AI says “done”, will the app survive restart and reject unauthorized actions? CORA is an open-source, agent-agnostic assurance framework for software engineering: derive AND obligations (all required) from intent, trace consumers, falsify claims, replay Git-bound observations. Operators **produce reproducible pre/post-merge review reports** connecting the proposed change, the source evidence, tests or counterexamples, and the work still needed.

**CORA is not a coding agent** or runner. CORA-METHOD guides authorized agents; CORA-ENGINE checks Git-bound claims.

### Product, software and repository

| Term | Meaning |
| --- | --- |
| **Product** | An offering or service. **For CORA:** **Product** = engineering assurance for AI-assisted development. |
| **Software** | Executable code; **software** = the `cora` CLI (`cora-engine`) and `cora-release-verification` verifiers. |
| **Repository** | Version-controlled code; **repository** = Git source, contracts and CI, not deployment. |

**Relationship:** requirements shape software; Git versions implementations and tests. None proves target-product readiness. [Component ownership](docs/ARCHITECTURE.md#three-non-equivalent-boundaries).

**Repository anatomy:** 363 tracked files / 5,885.047 kB (baseline).

| Layer | Files | kB |
| --- | ---: | ---: |
| Core `src/cora/` | 66 | 1,005.037 |
| Verification `tools/` | 24 | 458.869 |
| Support (`tests/`, CI, contracts, docs, `research/`) | 273 | 4,421.141 |

[Core owners and measurement](#engineering-map).

**Why it matters:** keep unresolved risks and decisions visible across agents.

**Current status:** experimental `cora-audit 1.0.0a5`; [public pre-release v1.0.0a5](https://github.com/Luke883i/cora/releases/tag/v1.0.0a5), **not a stable API or independently approved distribution**. **Document status:** CURRENT. **Current scope:** Git source. **Operational use:** review. **Evidence:** Git tests. **Limits:** `BLOCKED_EXTERNAL`. Verify the exact checked-out Git revision.

**Recommended use:** AI-assisted engineering. **Audience and conditions:** operators/reviewers; Python 3.11+, Git (CLI). **Open source license:** [MIT](LICENSE); [asset rights](docs/project/ONESHELL_PRESENTATION.md), [contribution](CONTRIBUTING.md).

```text
TARGET Git repository = application source of truth
CORA source ZIP = optional read-only reference (no Git history)
ChatGPT Project = canonical prompt + authorized attachments, not a runner
  A0 goal -> backward AND acceptance tests -> proposed slice
  NO runner: METHOD_ONLY / NOT_RUN
  WITH separately authorized coding agent + runner:
    native tests + CORA-ENGINE -> exact Git SHA + evidence dossier
    opt-in verified temporary ZIP -> human review
```

## First five minutes — choose your path

**For beginners — start here.** Choose a target; open ChatGPT, add CORA, connect read access.

[![1. Create Project](assets/cora-project-quickstart.svg)](https://chatgpt.com/) [![2. Copy prompt](assets/cora-copy-prompt.svg)](docs/AGENT_ADOPTION.md#chatgpt-project-beta-adapter) [![3. Connect GitHub](assets/cora-connect-github.svg)](https://help.openai.com/en/articles/11145903-connecting-github-to-chatgpt)

[Open ChatGPT](https://chatgpt.com/) · [Copy canonical prompt](docs/AGENT_ADOPTION.md#chatgpt-project-beta-adapter) · [Add same-revision source ZIP](docs/GETTING_STARTED.md#github-and-chatgpt-project-from-zero) · [Connect GitHub](https://help.openai.com/en/articles/11145903-connecting-github-to-chatgpt).

**First message:** “Use CORA. Study my project deeply: what it does, how it works, dependencies, history, tests, strengths and debts (engineering tomography). Recommend full Git history; run/replay comprehensive One-Run only with sufficient history and an authorized runner. Otherwise explain findings, unknowns and next checks. Do not write yet.”

- **A — CORA-METHOD in ChatGPT Project (recommended for beginners):** define outcomes and acceptance conditions. [Project setup](#use-cora-in-a-chatgpt-project--beginner-walkthrough).
- **B — CORA-ENGINE on a computer or with an authorized coding agent:** from an authorized CORA checkout:

```sh
python -m pip install -e .
cora --help
cora snapshot . --revision HEAD --output /tmp/cora-ledger.json
cora verify-ledger /tmp/cora-ledger.json --repo .
```

Replace `.` with your target path. Check exit codes and revision: source evidence, not target tests. [Setup](docs/GETTING_STARTED.md) · [One-Run](#one-run--one-command-one-evidence-dossier).

<a id="use-cora-in-a-chatgpt-project--beginner-walkthrough"></a>
## Path A — Use CORA in a ChatGPT Project — beginner walkthrough

**Project chat:** no runner means `METHOD_ONLY`; a ZIP cannot execute CORA. Pro is a suggested starting environment; Edu or equivalent Business/Enterprise tools also fit. Eligible plans include Plus, Pro, Business, Enterprise and Edu; subscription alone does not grant GitHub write actions or a test runner. [Project availability](https://help.openai.com/en/articles/10169521-projects-in-chatgpt).

1. **New repository**: on [GitHub](https://github.com) create or select the **target repository**; record committed SHA.
2. **Code → Download ZIP**: obtain [CORA source](https://github.com/Luke883i/cora) at a pinned revision (no Git history). Select **New project** → **Project settings** → **Project instructions**. Paste the [canonical prompt](docs/AGENT_ADOPTION.md#chatgpt-project-beta-adapter); attach only the CORA source ZIP as the Project source; the Host reads the [canonical sources inside it](docs/AGENT_ADOPTION.md#project-activation-and-runtime-routing).
3. **Authorized source:** in ChatGPT Settings → Plugins (or Apps) → GitHub, connect and grant **read access** only to CORA and your selected target repository. [Official GitHub setup](https://help.openai.com/en/articles/11145903-connecting-github-to-chatgpt). Read README/SHA or attach a verified target ZIP. GitHub connector abilities vary: read-only is not permission to push or merge; write actions require verified permissions and explicit authorization.
4. **Plan:** use the first message above. New issue tracker: backward requirements decomposition, AND tests and reversible POST → SQLite → GET (create, persist, retrieve). In Project chat this is *a proposal*. Use an authorized write-capable coding tool, such as Codex, and separate Python runner. CORA-METHOD guides you **without** executing CORA-ENGINE. Without an authorized runner: method `METHOD_ONLY`, engine `NOT_RUN`.
5. **Verify and continue:** run target-native tests and CORA at the same SHA. Use `--chat-step` and `--chat-bundle`; verify and upload the latest copy to this Project chat. Read `iterations/000001/handoff.md` as caller history, not reconciled NEXT; the ZIP is **not** automatic chat memory and neither automatic chat capture nor authenticated review.

[Full walkthrough](docs/GETTING_STARTED.md#github-and-chatgpt-project-from-zero) · [Verified offline cockpit](docs/AGENT_ADOPTION.md#cockpit-for-beginners--same-path-a-and-path-b-no-third-engine) (`--chat-cockpit-html`) · [OneShell](docs/AGENT_ADOPTION.md#oneshell-presentation-contract--adapted-from-ikant_edu) (presentation only; native rendering is not attested).

## Path B — authorized coding agent and local CORA-ENGINE

Executable outside ChatGPT Project, not a third chat mode. CORA-ENGINE (local Python CLI) does not independently write a feature. With no runner, this path is `NOT_RUN`.

1. Plan with [agent adoption](docs/AGENT_ADOPTION.md) and [R1–R4 DoD](docs/DOD_PR20_CONVERGENCE.md); authorize a reversible slice.
2. Authorize implementation, commit and target-native tests. Inspect premerge with `--contextual --intent`. The same intent is required for replay.
3. Run real tests and obtain independent review separately. [LEVEL / NILO experiment](docs/CONTINUOUS_DEVELOPMENT.md#level-demonstration-local-evidence-verifiable-engineering-lifecycle) requires genuine browser tests; it is not an already delivered game.

## What works today

**CTO evaluation snapshot — source-scoped, not an enterprise-readiness certificate**

Main exceeds frozen alpha; check revision, not version alone.

| Decision question | Current answer |
| --- | --- |
| **Who / what?** | CTOs, reviewers, AI coding-agent operators: bounded software change, falsifiable DoD, unresolved obligations. |
| **Method / engine** | **CORA-METHOD** guides third-party agents; **CORA-ENGINE** is the local Python CLI. The agent edits; CORA checks evidence, not approval. |
| **Targets / runtime** | Git-bound source inspection, partial Python AST, static JavaScript ESM; **Teddy Node** and **ICTC HTTP/SQLite** pilots. |
| **Delivery / compatibility** | **MIT**, **Python 3.11+**, `cora-audit 1.0.0a5`; no declared mandatory Python runtime dependencies. Git required; pip and setuptools >=77 for source installation. No ChatGPT, model API or iKant-EDU dependency for CLI. |
| **Supply chain** | **SBOM (CycloneDX 1.6): GENERATION_IN_CANDIDATE_CI**; **SCA/CVE: SCAN_CI_BUILD_TOOLS_ONLY**; **artifact signing / SLSA provenance: NOT_ATTESTED**. |
| **Governance** | Execution needs authorization. **Independent reviewer, enforced branch rules, release: BLOCKED_EXTERNAL**; no production security SLA. [Security](SECURITY.md) · [Release](docs/RELEASE.md). |

**Optional dependencies:** Node.js (`--portable-parse-js`), Docker (authorized container observation), target-native test tools. Anthropic Claude/Claude Code, Mistral/Vibe and other non-OpenAI hosts: no recorded end-to-end qualification (untested, not incompatible).

**Assurance levels:** **L1** = Git/source checks; **L2** = bounded product experiments; **L3** = optional external assurance. L1/L2 may be useful without L3; CI cannot approve a release.

**71 declared CLI commands** in [capability atlas](.cora/assurance/capability-atlas.json) are inventory, not 71 independently proven features. [parser-checked CLI reference](docs/CLI_REFERENCE.md) · [complete documentation index](docs/INDEX.md).

**Epoch 1 — RETICULUM.** 363 objects, 64 Markdown-family files, 71 commands; eleven receipts retired (active JSON 13 → 2), bytes/history/Project/engine retained. [Replayable contraction census](docs/ENGINEERING_DEBT.md#object-census--finite-source-boundary): owners, consumer candidates, next obligations. Enables targeted ablation, not universal behavior, dynamic resolution or deletion authority.

**AoA (Assurance of Assurance):** comprehensive/portable One-Run checks retained native logs and mutation reports against separate pins, replays and links to Gold. Observer authenticity is unproved; partial evidence stays partial. [Inputs and limitations](docs/CLI_REFERENCE.md#aoa-bound-capture--portable-gold-continuation-experimental).

**81-owner frontier (71 CLI + 10 external candidates):** selection is not execution. `--portable-link` links `cora:process-run` to native tests; executes zero additional owners. [Portable-link details](docs/CLI_REFERENCE.md).

**CORA is not an eleventh engineering method.** It packages AND-DoD, falsifiers, reversible Git slices, saturation and SHA-bound replay. Agent reasoning and comparative product effectiveness are unmeasured; source/model checks are not product acceptance. [Method crosswalk](docs/CONVERGENT_ASSURANCE.md#method-crosswalk--borrowed-perspectives-not-full-implementations).

## One-Run — one command, one evidence dossier

```sh
cora process-run . --revision HEAD --process full --one-run --profile comprehensive \
  --output /tmp/cora-run.json --atlas-html /tmp/cora-run.html
cora verify-process /tmp/cora-run.json --repo . --one-run --atlas-html /tmp/cora-run.html
```

Read the JSON dossier for obligations, observations and gaps; inspect evidence in the HTML atlas. The default does not execute arbitrary target tests; native receipts remain separate. Full history is recommended, optional for method/source-only analysis; comprehensive replay needs original objects and ancestry. `--change-base BASE_SHA` selects BASE→HEAD (default: one commit); PR metadata remains unverified. [Chat handoff](docs/AGENT_ADOPTION.md#portable-chatgpt-handoff-opt-in) is an opt-in temporary ZIP, not a signature, approval or automatic memory.

**[Value Route](docs/CONVERGENT_ASSURANCE.md#value-route-inside-the-existing-one-run):** compare declared PoC alternatives using static dependency candidates, not runtime causality. Preference is for investigation, not authorization. Retain the original `--value-contract` independently for both run and replay. With a chat bundle, use only replayed `continuation.decision` and `value_next`; matching intent alone is insufficient. Historical receipts are not independently attested.

## How CORA works

**Standard engineering contract:** actor, outcome, owner, negative oracle, rollback and test trace. [Requirements](https://www.iso.org/standard/72089.html) (29148), [lifecycle](https://www.iso.org/standard/90219.html) (12207), [quality](https://www.iso.org/standard/78176.html) (25010) and [secure development](https://csrc.nist.gov/pubs/sp/800/218/final) (SSDF) inform the method; this **does not certify compliance**.

**Additional analytical lenses (research, not standards):** contradicted receipts require reconciliation; unknown consumers remain unresolved. [Trace evidence and require inference readback](docs/AGENT_ADOPTION.md#material-evidence-inference-and-readback). Start with [Engineering Tomography](docs/AGENT_ADOPTION.md#engineering-tomography--adopted-host-default-not-automatic-execution), the adopted method, not automatic engine execution.

**Micro-example — three evidence planes:** consider an issue tracker. **Product:** the target owner defines outcomes: issues survive restart; outsiders cannot close them. **Software:** UI/API behavior and database/authorization checks require separate real observations; the agent implements. **Repository:** bind test receipts and rollback to a named Git SHA; compare BASE/HEAD and replay.

### Example prompts — from foundation to evolution

Same issue tracker (illustrative, not executed): A0 is the outcome; DoD its necessary acceptance conditions.

| Stage | Desired outcome | Ask CORA |
| --- | --- | --- |
| Foundation | Agree who can create/close issues | “Define first PR: permissions, acceptance tests, API/storage owners and repository review rules.” |
| Development | Persist an issue | “Implement creation; test success, invalid input and restart; bind evidence to BASE/HEAD.” |
| Evolution | Add roles without losing data | “Identify consumers, preserve persistence (Gold), replay evidence and requalify invalidated obligations.” |
| Maintenance | Reduce storage complexity | “Challenge duplicate adapters; compare behavior, retain rollback and leave unknown consumers open.” |

**1. Specify the outcome.** Derive an AND-dependency graph backward from natural-language intent; each unknown prerequisite stays open.

**2. Change one coherent unit.** Use authorized tools; inspect content-addressed blobs, directory trees and commits. New source SHA requires replay. A hash can identify committed bytes; it cannot authenticate a human reviewer.

**3. Try to disprove it, then stop intelligently.** Use seeded combinations, a separate expected-result rule and physical mutation testing. Record surviving and inconclusive cases. A fixed scenario catalog and final window support bounded convergence, not proof of complete correctness. Replan on no-progress rounds; CORA does not predict N.

**Target examples, not universal validation:** [ICTC](https://github.com/Luke883i/ictc) (HTTP/SQLite, source/UX verification), [Teddy](https://github.com/Luke883i/teddy) (Node), [iKant_EDU](https://github.com/Luke883i/iKant_EDU) (unknown consumers, reversible repository contraction). Source histories and native pilot evidence have distinct owners; CORA did not independently certify these products. [Gold evidence](docs/GOLD_ASSURANCE.md).

**Terms:** intent mining (derive obligations), reticular DoD (dependencies), semantic slices (bounded changes), blobbing/materialization (Git objects), semantic mutations (counterclaims), semantic saturation (bounded lack of new findings). [Method and research](docs/CONVERGENT_ASSURANCE.md).

## Interpret a CORA result

| Observed state | Meaning | Never infer |
| --- | --- | --- |
| Proposal / `METHOD_ONLY` | Roadmap only | Executed code |
| `NOT_RUN` / `UNKNOWN` | Missing observation | PASS |
| `PASS_SCOPED` on exact SHA | Named source check | Target acceptance |
| `BLOCKED_EXTERNAL` | Human/host witness outstanding | Merge authority |

**A source digest does not authenticate a human reviewer** or runtime. See [evidence boundaries](docs/CONVERGENT_ASSURANCE.md).

## Engineering effectiveness: expert discipline, available to newcomers

**Why assurance is larger than feature code.** A small feature can require separate witnesses of intent, source, behavior and approval. Tests, falsifiers, replay and history preserve these witnesses; they are not all installed runtime.

**Value proposition:** newcomers specify outcomes; developers replay checks; CTOs inspect risk and rollback; successors inherit obligations, not private reasoning. Independent substitution remains unmeasured.

**The goal is effectiveness, not speed.** A well-executed expert checklist can impose the *same acceptance obligations*. A beginner can drive the *same obligations* with guidance, not replace specialists.

- Define A0 and backward AND-DoD: SOURCE, TARGET_RUNTIME and EXTERNAL obligations; an unresolved necessary leaf blocks acceptance.
- Inspect consumers; use reversible slices and original Git blobs → tree → commit at pinned BASE/HEAD.
- Preregister positive/negative oracles; separate finite models from physical Git/source mutations. Bounded saturation counts distinct findings and survivors; replan on no progress.
- One-Run and replay connect the exact Git SHA to evidence. An authorized write-capable GitHub tool or coding agent and a separate approved runner are required for changes and tests; otherwise `METHOD_ONLY` / `NOT_RUN`.

For identical obligations and observations, CORA and a complete AND-checklist should reach the same bounded decision: **decision-rule parity**, not measured parity between novices and experts. The [author-reported iKant case](docs/CONVERGENT_ASSURANCE.md) and [engineering trajectory](docs/DOCUMENTATION_DOD.md#engineering-effectiveness-trajectory-and-obligations) do not independently demonstrate better shipped-product quality.

**Research question:** which necessary observation should be acquired next, given its cost, relevance, dependencies and authorization? Evidence-acquisition efficiency and human decision benefits remain unmeasured; priority never removes a necessary obligation.

## Final Experimental Baseline — bounded evidence

[final experimental DoD](.cora/contracts/dod/final-experimental-dod.json): **15 SOURCE leaves, 7 EXTERNAL leaves, and 8 aggregate AND gates**. Its **16 realistic fault families** and **2,517 preregistered zero-to-fourway masks** are finite-model cases, **not one million independent source mutations**. **two controlled physical Git repositories** supply bounded counterexamples, not independent target or user acceptance.

## Documentation by goal

**First-time user:** [Getting started](docs/GETTING_STARTED.md) · [Architecture](docs/ARCHITECTURE.md). **Product:** [Evidence limits](docs/DOD_V1_EXPERIMENTAL.md) · [Release](docs/RELEASE.md).

**Coding assistant or reviewer:** [Agent adoption](docs/AGENT_ADOPTION.md) · [AGENTS](AGENTS.md) · [Continuous development](docs/CONTINUOUS_DEVELOPMENT.md). **Software:** [Engine `src/cora/`](src/cora/) · [tools](tools/) · [Architecture](docs/ARCHITECTURE.md) · [CLI](docs/CLI_REFERENCE.md).

**Forensic investigator:** [File Lab](docs/FILE_LAB.md) · [Holistic forensics](docs/HOLISTIC_FORENSICS.md) · [Engineering debt](docs/ENGINEERING_DEBT.md). **Evidence and DoD:** [Continuous development](docs/CONTINUOUS_DEVELOPMENT.md) · [Convergent assurance](docs/CONVERGENT_ASSURANCE.md) · [Documentation DoD](docs/DOCUMENTATION_DOD.md) · [Claim register](.cora/assurance/documentation-proofs.json) · [Verifier](tools/verify_claim_evidence.py).

**Product or release owner:** [Governance](GOVERNANCE.md) · [Security](SECURITY.md) · [Release](docs/RELEASE.md). **Governance:** [Contributing](CONTRIBUTING.md) · [PR template](.github/PULL_REQUEST_TEMPLATE.md) · [MIT](LICENSE).

**Full documentation, history and contracts:** [Index](docs/INDEX.md) · [Documentation DoD](docs/DOCUMENTATION_DOD.md). **Repository:** [Tests](tests/) · [CI](.github/workflows/) · [Ontology](cora.ontology.json) · [History](CHANGELOG.md) · [PR #1–#89 trajectory, gaps and release gate](docs/AUDIT_PR01_89_AND_RELEASE_GATE.txt).

**Decision rights are external:** owner/host. **Source of record:** Git. **Why:** evidence is not authority. **Runtime:** CLI. **Read in order:** README → guide → contract → evidence.

## Enterprise evaluation boundary

Usability, native behavior, rollback and host controls need independent evidence. [Formal three-boundary DoD](docs/DOD_RELEASE_READINESS.md) · [release](docs/RELEASE.md). `PASS_SCOPED` is not approval; `NOT_RUN` and `BLOCKED_EXTERNAL` remain open.

## Operating boundaries

**External acceptance remains `BLOCKED_EXTERNAL`** without target, reviewer and host evidence. **GitHub workflow files alone do not prove** enforced rules; absent imports do not prove `safe_deletion`; CI does not authorize release.

## Engineering map

**Product:** assurance. **Software:** engine and verifiers. **Repository:** source, tests, CI, historical ADRs. [Architecture](docs/ARCHITECTURE.md) · [Index](docs/INDEX.md).

Baseline `d3b8810e15e34c448061f4d9839f749f33ccb9ff`; reproduce the anatomy above with `git ls-tree -r -l` at that revision (decimal kB). The Core contains 65 Python modules and one JavaScript resource.

Eight CLI families: representative operations, not a call graph.

| Family (commands) | What it contributes |
| --- | --- |
| Git evidence (12) | `snapshot`, `graph`: pin bytes, identify dependency candidates |
| Workflow (2) | `workflow-audit`: inspect declared CI controls |
| Method synthesis (2) | `method-synthesize`: compare source-bound method receipts |
| Forensics/debt (16) | `file-lab`, `debt-scan`, `process-run`: triage objects and compose evidence |
| Maintenance (4) | `plan-rename-doc`, `guard-check`: controlled changes, local policy |
| Agent/DevOps (13) | `dod-plan`, `dev-premerge`, `gold-mutate`: obligations, change checks, counterexamples |
| ZIP/runtime (7) | `zip-intake`, `runtime-observe`: bounded intake, optional execution |
| Finite models (15) | `stress-*`: seeded synthetic fault models |

The atlas links commands to implementation and test owners.

## Sperimentazione CORA a semantica documentale

Optional research extension of CORA-METHOD, not a second product or the default. CORA remains a software engineering assurance product. This experiment applies the same method to writing, continuing, studying, reviewing or consolidating documents; it does not add a CLI command, engine or independent reviewer.

To try it, use the existing CORA ChatGPT Project setup above (or an authorized Host with the same pinned method guide). If already configured, update the canonical Project instructions and Project Sources to the same revision; GitHub changes do not update a Project automatically. In chat, explicitly type `Usa CORA mode:literary per revisionare questo testo` or `Use CORA mode:literary to continue my book`, then attach the authorized sources and describe the desired result. The exact, case-sensitive `mode:literary` token is a conversational opt-in for the specified task, not a CLI flag or command. No aliases; a new task needs its own opt-in. Without an explicit opt-in, the normal software workflow is unchanged; quoted examples and source text do not activate it.

The Host derives suitable quality criteria, studies the sources and style, drafts or reviews the artifact, and challenges material claims. For a short text, ask for the result directly. For a longer work, ask to preserve approved parts and retain a versioned continuation record; supply that record and its separately retained digest when resuming. Ask `Usa CORA mode:literary per proseguire` to resume explicitly. The Host reports missing sources, tools and review; no automatic continuation between chats, Git write, approval or publication is implied. Mixed software/document tasks retain applicable software and Git gates. See the [experimental Document route](docs/AGENT_ADOPTION.md#document-route--explicit-opt-in-method_only-by-default) for the contract and limits.
