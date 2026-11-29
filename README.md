# CORA — Continuous Ontological Repository Assurance

**Engineering evidence for AI-assisted software changes.**

**CORA is an agent-agnostic system for governing software development from intent to evidence.** CORA-METHOD guides authorized agents through testable, reversible changes; the local Python 3.11+ engine checks source claims. **The scope of any PASS remains the explicitly executed checks**, not unobserved product behavior.

**CORA is not a coding agent** or runner. It can **produce reproducible pre/post-merge review reports** linking **the proposed change**, **the source evidence**, **tests or counterexamples** and **the work still needed**. Execution, review and release remain external.

**Why it matters:** patches cannot prove outcomes; unresolved risks remain.

**The decision CORA helps you make:** *What exactly changed, what evidence would falsify the claim that it works, and what remains unproven?* CORA makes those three questions explicit at a particular Git revision. It does not replace the developer, target tests, or the reviewer.

**A 30-second example.** An AI agent changes an issue-tracking app and reports "done". A conventional green source check may show that code parses and existing tests pass. It does not by itself establish that an issue survives a restart or that an unauthorized user is refused. CORA-METHOD works backward from those two outcomes to necessary positive and negative tests; an authorized runner executes the actual tests; CORA-ENGINE records a source-bound dossier and leaves any missing runtime or human evidence visibly open. **Without a runner, this remains a proposed plan (`METHOD_ONLY` / `NOT_RUN`).**

| Instead of conflating… | CORA deliberately separates… | What a reader receives |
| --- | --- | --- |
| "The AI says it is done" and an accepted product | Desired outcome, source evidence, real target observations, human decision | Explicit unmet acceptance obligations |
| A green CI check and universal correctness | Exactly named checks at a pinned Git SHA and untested behavior | `PASS_SCOPED`, `NOT_RUN`, `REFUTED` or an external blocker |
| A large test/mutation count and an independent verdict | Finite model masks, physical Git mutations, independent runtime/reviewer witnesses | Reproducible scope and surviving counterexamples |

**Local differentiation, not a measured superiority claim:** this combines backward noncompensatory DoD, reversible source slices, explicit falsification and Git-bound replay in one workflow. Git, CI, static analysis, test frameworks and review remain indispensable and may implement parts of the same workflow. No controlled head-to-head study establishes CORA is more accurate or efficient than a well-run conventional process; [independent evaluation remains open](docs/DOCUMENTATION_DOD.md#external-obligations).

### Product, software and repository

| Term | General engineering meaning |
| --- | --- |
| **Product** | An offering or service defined by stakeholder outcomes, context and acceptance; it may combine software, physical assets and human operations. |
| **Software** | Executable code, interfaces, configuration and data behavior in an environment; source inspection cannot prove running behavior. |
| **Repository** | Version-controlled code, tests, documents and history describing candidate implementations, not deployments; it may serve several products. |

**Relationship:** requirements shape software; repositories version implementations and tests. Execution and acceptance need separate evidence. **Not a one-to-one mapping:** one product may depend on several software systems or repositories; one repository can support several products; a running deployment is neither a Git repository nor automatically the product as experienced by users.

| CORA layer | What it is | What it is not | Primary evidence / owner |
| --- | --- | --- | --- |
| **Product** | An experimental engineering-assurance workflow: move from an intended change to a reviewable, bounded claim | An AI programmer, certified product verifier or autonomous approval authority | Stakeholder outcome and acceptance; [product DoD](docs/DOD_V1_EXPERIMENTAL.md) |
| **Software** | Python `cora` CLI, source analyzers, receipt verifiers and optional local handoff | A ChatGPT-native runner, general target test executor or trusted reviewer | Code, parser, local executed checks; [architecture](docs/ARCHITECTURE.md) |
| **Repository** | This Git history, source, contract graphs, CI, tests and historical decisions | A deployed service or proof of external host enforcement | Pinned original blobs/trees/commits; [repository map](docs/ARCHITECTURE.md#filesystem-anatomy-at-the-current-git-revision) |


```text
TARGET Git repository = application source of truth
CORA source ZIP = optional read-only reference (no Git history)
ChatGPT Project = canonical prompt + authorized attachments, not a runner
  -> A0 goal -> backward AND acceptance tests -> proposed slice
  -> NO runner: METHOD_ONLY / NOT_RUN; explain the next choice
  -> WITH separately authorized coding agent + runner:
       target Git commit + native tests + falsifiers
       -> CORA-ENGINE -> exact Git SHA + evidence dossier
       -> opt-in verified temporary ZIP -> human review
```

**For CORA:** **Product** = engineering assurance; **software** = the `cora` CLI and verifiers; **repository** = Git source, contracts and CI. None proves target-product readiness. [Component ownership](docs/ARCHITECTURE.md#three-non-equivalent-boundaries).

**Recommended use:** Git review. **Audience and conditions:** reviewers and agents; Python 3.11+, Git, authorization. **Open source license:** [MIT](LICENSE).

**Current status:** experimental `cora-audit 1.0.0a5`, **not a stable API or verified public release**. **Document status:** CURRENT. **Current scope:** Git source. **Operational use:** inspect commits. **Evidence:** Git tests. **Limits:** `BLOCKED_EXTERNAL`. Verify the exact checked-out Git revision. **Category:** engineering assurance.

## First five minutes — choose your path

**No Python or Git? Choose A.** You can structure a falsifiable development request in a ChatGPT Project, but cannot claim a test was run. **Have a permitted Git checkout and runner? Choose B.** Run the CLI and inspect a real, SHA-bound report; run target-owned tests separately. These are two levels of operational access to **the same CORA method**, not two competing products.

| Choose one of two modes | What you do | What CORA can actually do |
| --- | --- | --- |
| **A — CORA-METHOD in ChatGPT Project (recommended for beginners)** | Explain your desired application in normal language, ask for a falsifiable plan and choose the next small step. | Guide the conversation. **No runner = METHOD_ONLY / NOT_RUN**; the Project and a source ZIP do not execute code. |
| **B — CORA-ENGINE on a computer or with an authorized coding agent** | Use Python, Git and explicit permissions; run native tests and the local CLI at a named SHA. | Produce source-bound reports and a verified offline handoff. This does **not** approve a PR or prove the product works. |


**Choose A:** Project chat. **Choose B:** authorized Git and Python:

```sh
python -m pip install -e .
cora --help
cora snapshot . --revision HEAD --output /tmp/cora-ledger.json
cora verify-ledger /tmp/cora-ledger.json --repo .
```

Snapshots attest Git source, not target tests. [One-Run](#one-run--one-command-one-evidence-dossier) · [Setup](docs/GETTING_STARTED.md).

## Use CORA in a ChatGPT Project — beginner walkthrough

**Path A — Project chat:** no runner means `METHOD_ONLY`; a ZIP cannot execute CORA.

**Start here:** this beta guide assumes **ChatGPT Pro or Edu**; Projects are available on other plans, so check permissions. CORA-ENGINE runs independently of ChatGPT.

1. **New repository**: on [GitHub](https://github.com) select **New repository**, create your application and record its Git SHA. The **target repository** is not CORA.
2. **Code → Download ZIP**: take the CORA source from [GitHub](https://github.com/Luke883i/cora) (**no `.git` history**). Copy the [canonical prompt](docs/AGENT_ADOPTION.md#chatgpt-project-beta-adapter). In ChatGPT select **New project** → **Project settings** → **Project instructions** and paste the prompt; attach the ZIP. Neither action runs CORA.
3. **Authorized target source:** attach a verified target ZIP or grant **read access**. GitHub connector abilities vary: read-only is not permission to push or merge; write actions require verified permissions and explicit authorization. Example A0: "A reporter creates an issue; a reviewer sees it after reload; an outsider cannot close it."
4. **Backward plan and authorization:** ask for **backward requirements decomposition**, AND tests, falsifiable roadmap and reversible POST → SQLite → GET slice. In Project chat this is *a proposal*. A **write-capable coding tool**, such as Codex, needs authorization; a **separate Python runner** runs tests. CORA-METHOD guides you **without** executing CORA-ENGINE. Without an authorized runner, say `METHOD_ONLY` / `NOT_RUN`.
5. **Verify, then continue:** commit, run target-native tests and One-Run at the **same SHA**. Use `--chat-step` and `--chat-bundle`; verify the ZIP and upload its latest copy to this Project chat. Read `iterations/000001/handoff.md`. ZIP is **not** automatic chat memory and **neither automatic chat capture nor authenticated review**. [Complete guide](docs/GETTING_STARTED.md#github-and-chatgpt-project-from-zero).

**Verified offline cockpit:**

```sh
cora verify-process /tmp/cora-run.json --repo . --one-run \
  --chat-bundle /tmp/cora-session.zip --chat-cockpit-html /tmp/cora-cockpit.html
```

- Open `/tmp/cora-cockpit.html`; navigate **Overview**, **DoD & evidence**, **Blockers**, **Choices**.
- **EXPLAIN**, **REPLAN**, **PROPOSE_NEXT_CHECK**: copyable prompts, not execution.
- [Beginner cockpit and Path A/B](docs/AGENT_ADOPTION.md#cockpit-for-beginners--same-path-a-and-path-b-no-third-engine): buttons suggest decisions, not execution.
- **OneShell replies:** the [six standard response regions](docs/AGENT_ADOPTION.md#oneshell-presentation-contract--adapted-from-ikant_edu) present evidence and next actions; this is a Project instruction, not native ChatGPT UI. Re-falsify the roadmap after each slice.
- No runner/verified ZIP? Stay METHOD_ONLY; never invent PASS.


### Repository anatomy — one minute

`README.md` explains; [setup](docs/GETTING_STARTED.md) installs; [adoption](docs/AGENT_ADOPTION.md) owns the **single prompt**. [Architecture](docs/ARCHITECTURE.md#filesystem-anatomy-at-the-current-git-revision) maps `src/cora/`, `tests/`, `tools/`, `.cora/`, `schemas/` and CI. Existence is not execution.

## Path B — authorized coding agent and local CORA-ENGINE

**Executable outside ChatGPT Project, not a third chat mode.** Authorized agent edits Git; separate runner executes target-native tests. CORA-ENGINE (local Python CLI) checks the exact SHA, not reviewers or product behavior. **With no runner, this path is `NOT_RUN`.**

1. **Plan:** [agent adoption](docs/AGENT_ADOPTION.md), [R1–R4 DoD](docs/DOD_PR20_CONVERGENCE.md), negative tests and rollback.
2. **Execute:** authorize one slice, commit and test.
3. **Verify:** premerge with `--contextual --intent`; **The same intent is required for replay**.
4. **Decide:** inspect gaps. **Run real tests and obtain independent review separately.** CORA **does not independently write a feature**.

The [LEVEL / NILO experiment](docs/CONTINUOUS_DEVELOPMENT.md#level-demonstration-local-evidence-verifiable-engineering-lifecycle) proposes a slice needing genuine browser tests; it is **not an already delivered game**.

## What works today

**CTO evaluation snapshot — source-scoped, not an enterprise-readiness certificate**

| Decision question | Current answer |
| --- | --- |
| **Who / what?** | CTOs, reviewers, AI coding-agent operators: bounded software change, falsifiable DoD, unresolved obligations. |
| **Method / engine** | **CORA-METHOD** guides third-party agents; **CORA-ENGINE** is the local Python CLI. The agent edits; CORA checks evidence, not approval. |
| **Targets / runtime** | Git-bound source inspection, partial Python AST, static JavaScript ESM; **Teddy Node** and **ICTC HTTP/SQLite** pilots. |
| **Delivery / compatibility** | **MIT**, **Python 3.11+**, `cora-audit 1.0.0a5`; no declared mandatory Python runtime dependencies. |
| **Supply chain** | **SBOM (CycloneDX 1.6): GENERATION_IN_CANDIDATE_CI**; **SCA/CVE: SCAN_CI_BUILD_TOOLS_ONLY**; **artifact signing / SLSA provenance: NOT_ATTESTED**. |
| **Governance** | Execution needs authorization. **Independent reviewer, enforced branch rules, release: BLOCKED_EXTERNAL**; no production security SLA. [Security](SECURITY.md) · [Release](docs/RELEASE.md). |

**Assurance levels:** **L1** = Git/source checks; **L2** = bounded product experiments; **L3** = optional external assurance. L1/L2 may be useful without L3; CI cannot approve a release.

**71 declared CLI commands** in [capability atlas](.cora/assurance/capability-atlas.json) are inventory, not 71 independently proven features. [parser-checked CLI reference](docs/CLI_REFERENCE.md) · [complete documentation index](docs/INDEX.md).

**81-owner frontier (71 CLI + 10 external candidates):** selection is not execution. `--portable-link` links `cora:process-run` to native tests; executes zero additional owners. [Portable-link details](docs/CLI_REFERENCE.md).

| Plane | Proof |
| --- | --- |
| **Product** | Target owner defines observable outcome. |
| **Software** | Agent implements. |
| **Repository** | Two Git identities and replay. |

**CORA is not an eleventh engineering method.** Source/model checks are not product acceptance. [Method crosswalk](docs/CONVERGENT_ASSURANCE.md#method-crosswalk--borrowed-perspectives-not-full-implementations).

## One-Run — one command, one evidence dossier

```sh
cora process-run . --revision HEAD --process full --one-run --profile comprehensive \
  --output /tmp/cora-run.json --atlas-html /tmp/cora-run.html
cora verify-process /tmp/cora-run.json --repo . --one-run --atlas-html /tmp/cora-run.html
```

The dossier distinguishes `PASS_SCOPED`, `NOT_RUN`, `REFUTED` and `BLOCKED_EXTERNAL`. **The default does not execute arbitrary target tests**; native receipts remain separate. [Chat handoff](docs/AGENT_ADOPTION.md#portable-chatgpt-handoff-opt-in) uses `--chat-step` / `--chat-bundle` for a temporary operator-produced ZIP, **not** automatic memory, a signature or approval.

**Change range:** `--change-base BASE_SHA` selects BASE→HEAD (default: one commit); PR metadata remains unverified.

**Gold pilots:** Teddy Node/ICTC HTTP/SQLite only; LUMEN/NILO unobserved. [Evidence](docs/GOLD_ASSURANCE.md).

## How CORA works

**Standard engineering contract:** actor, outcome, owner, negative oracle, rollback and test trace. [Requirements](https://www.iso.org/standard/72089.html) (ISO/IEC/IEEE 29148:2018), [lifecycle](https://www.iso.org/standard/90219.html) (12207:2026), [product quality](https://www.iso.org/standard/78176.html) (25010:2023) and [secure development](https://csrc.nist.gov/pubs/sp/800/218/final) (NIST SSDF) inform these checks; this **does not certify compliance**. [Worked contract](docs/GETTING_STARTED.md).

**Micro-example — three evidence planes:** **Product:** an issue survives restart and outsiders cannot close it. **Software:** UI/API behavior, durable database readback and access denial require **separate real observations**. **Repository:** bind test receipts and rollback to a named Git SHA; source PASS is not product acceptance.

**Additional analytical lenses (research, not standards):** contradicted receipts and unknown consumers remain hypotheses.

**1. Specify the outcome.** Translate natural-language intent into an **AND-dependency graph**. Reason **backward**; an **unknown prerequisite** remains open. [Worked application contract](docs/CONTINUOUS_DEVELOPMENT.md#example-contract-and-evidence-ladder--portable-corrective-action-app).

**2. Change one coherent unit.** Use **authorized tools**; CORA inspects Git **content-addressed blobs**, **directory trees**, commits and PR history. **New source SHA** requires replay. A hash can identify committed bytes; it cannot authenticate a human reviewer.

**3. Try to disprove it, then stop intelligently.** Challenge **seeded combinations** with a **separate expected-result rule** and authorized **physical mutation testing**. Record killed, **surviving and inconclusive** mutations. A **fixed scenario catalog and final window** supports **bounded convergence**, **not proof of complete correctness**. After **no-progress rounds**, replan; CORA **does not predict N**.

**Target examples, not universal validation:** [ICTC](https://github.com/Luke883i/ictc) (HTTP/SQLite, source/UX verification), [Teddy](https://github.com/Luke883i/teddy) (Node) and [iKant_EDU](https://github.com/Luke883i/iKant_EDU) (unknown consumers, reversible repository contraction). Source histories and native pilot evidence have distinct owners; CORA did not independently certify these products. [Pilots](docs/GOLD_ASSURANCE.md).

**Terms:** *intent mining* extracts obligations; *reticular DoD* maps dependencies; *semantic slices* bound changes; *blobbing/materialization* writes Git objects; *semantic mutations* challenge claims; *semantic saturation* is a bounded lack of new findings. No finite test proves universal correctness.

## Interpret a CORA result

| Observed state | Meaning | Never infer |
| --- | --- | --- |
| Proposal / `METHOD_ONLY` | Roadmap only | Executed code |
| `NOT_RUN` / `UNKNOWN` | Missing observation | PASS |
| `PASS_SCOPED` on exact SHA | Named source check | Target acceptance |
| `BLOCKED_EXTERNAL` | Human/host witness outstanding | Merge authority |

**A source digest does not authenticate a human reviewer** or runtime. See [evidence boundaries](docs/CONVERGENT_ASSURANCE.md).

## Final Experimental Baseline — bounded evidence

The [final experimental DoD](.cora/contracts/dod/final-experimental-dod.json) distinguishes **15 SOURCE leaves, 7 EXTERNAL leaves, and 8 aggregate AND gates**. Its **16 realistic fault families** and **2,517 preregistered zero-to-fourway masks** are finite-model cases, **not one million independent source mutations**. **two controlled physical Git repositories** supply bounded counterexamples, not independent target or user acceptance.

## Documentation by goal

**First-time user:** [Getting started](docs/GETTING_STARTED.md) · [Architecture](docs/ARCHITECTURE.md).
**Coding assistant or reviewer:** [Agent adoption](docs/AGENT_ADOPTION.md) · [AGENTS](AGENTS.md) · [Continuous development](docs/CONTINUOUS_DEVELOPMENT.md).
**Forensic investigator:** [File Lab](docs/FILE_LAB.md) · [Holistic forensics](docs/HOLISTIC_FORENSICS.md) · [Engineering debt](docs/ENGINEERING_DEBT.md).
**Product or release owner:** [Governance](GOVERNANCE.md) · [Security](SECURITY.md) · [Release](docs/RELEASE.md).
**Full documentation, history and contracts:** [Index](docs/INDEX.md) · [Documentation DoD](docs/DOCUMENTATION_DOD.md). [PR #1–#89 trajectory, gaps and release gate](docs/AUDIT_PR01_89_AND_RELEASE_GATE.txt).

**Decision rights are external:** owner and host. **Source of record:** Git, not chat. **Why:** source is not authority. **Runtime:** local CLI. **Read in order:** README → guide → contract → evidence.

<details>
<summary>Product | Outcome and limits</summary>
[Getting started](docs/GETTING_STARTED.md) · [Evidence limits](docs/DOD_V1_EXPERIMENTAL.md) · [Release](docs/RELEASE.md).
</details>
<details>
<summary>Software | Code and API</summary>
[Engine `src/cora/`](src/cora/) · [tools](tools/) · [Architecture](docs/ARCHITECTURE.md) · [CLI](docs/CLI_REFERENCE.md).
</details>
<details>
<summary>Repository | Git and tests</summary>
[Tests](tests/) · [CI](.github/workflows/) · [Ontology](cora.ontology.json) · [Index](docs/INDEX.md) · [History](CHANGELOG.md).
</details>
<details>
<summary>Governance | People and permissions</summary>
[Governance](GOVERNANCE.md) · [Security](SECURITY.md) · [Contributing](CONTRIBUTING.md) · [PR template](.github/PULL_REQUEST_TEMPLATE.md) · [MIT](LICENSE).
</details>
<details>
<summary>Evidence and DoD | Reproduce the claim</summary>
[Continuous development](docs/CONTINUOUS_DEVELOPMENT.md) · [Convergent assurance](docs/CONVERGENT_ASSURANCE.md) · [Documentation DoD](docs/DOCUMENTATION_DOD.md) · [Claim register](.cora/assurance/documentation-proofs.json) · [Verifier](tools/verify_claim_evidence.py).
</details>

## Enterprise evaluation boundary

**Evaluation boundary.** Usability, native behavior, rollback and host controls need independent evidence. [Formal three-boundary DoD](docs/DOD_RELEASE_READINESS.md) · [release](docs/RELEASE.md) · [governance](GOVERNANCE.md). `PASS_SCOPED` is not approval; `NOT_RUN` and `BLOCKED_EXTERNAL` remain open.

## Operating boundaries

**External acceptance remains `BLOCKED_EXTERNAL`** without target, reviewer and host evidence. **GitHub workflow files alone do not prove** enforced rules; absent imports do not prove `safe_deletion`; CI does not authorize release.

## Engineering map

**Product:** an iterative intent-to-evidence assurance workflow. **Software:** `cora-engine` and `cora-release-verification`. **Repository:** source, tests, CI and **historical ADRs**. [Index](docs/INDEX.md) identifies document owners; Git retains history.
