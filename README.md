# CORA — Continuous Ontological Repository Assurance

**Engineering evidence for AI-assisted software changes.**

![AOSP — experimental method](.github/aosp-programme.svg)

**CORA supports justified engineering decisions under incomplete information.** CORA-METHOD guides authorized agents from intent to reversible, testable changes; the local Python 3.11+ engine checks source claims. **The scope of any PASS remains the explicitly executed checks**, not unobserved product behavior.

**CORA is not a coding agent** or runner. It can **produce reproducible pre/post-merge review reports** linking **the proposed change**, **the source evidence**, **tests or counterexamples** and **the work still needed**. Execution, review and release remain external.

**Why it matters:** CI can pass while an issue fails after restart; unresolved risks remain. [See the engineering-effectiveness case](#engineering-effectiveness-expert-discipline-available-to-newcomers).

### Product, software and repository

| Term | General engineering meaning |
| --- | --- |
| **Product** | An offering or service defined by stakeholder outcomes, context and acceptance; may combine software, physical assets and human operations. |
| **Software** | Executable code, interfaces, configuration and data behavior in an environment; source inspection cannot prove running behavior. |
| **Repository** | Version-controlled code, tests, documents and history of candidate implementations, not deployments; may serve several products. |

**Relationship:** requirements shape software; repositories version implementations and tests. Execution and acceptance need separate evidence.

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

**Recommended use:** guide AI development on Git. **Audience and conditions:** reviewers and agents; Python 3.11+, Git, authorization. **Open source license:** [MIT](LICENSE).

**Current status:** experimental `cora-audit 1.0.0a5`, **not a stable API or verified public release**. **Document status:** CURRENT. **Current scope:** Git source. **Operational use:** inspect commits. **Evidence:** Git tests. **Limits:** `BLOCKED_EXTERNAL`. Verify the exact checked-out Git revision. **Category:** engineering assurance.

## First five minutes — choose your path

| Choose one of two modes | What you do | What CORA can actually do |
| --- | --- | --- |
| **A — CORA-METHOD in ChatGPT Project (recommended for beginners)** | Explain your desired product in normal language, let the AI derive expert-level acceptance checks, then authorize the next step. | Guide the conversation and, **only if connected tools permit**, delegate GitHub writing. **No runner = METHOD_ONLY / NOT_RUN**; the Project and ZIP do not execute code. |
| **B — CORA-ENGINE on a computer or with an authorized coding agent** | Use Python, Git and explicit permissions; run native tests and the local CLI at a named SHA. | Produce source-bound reports and a verified offline handoff. This does **not** approve a PR or product. |


**Choose A:** Project chat. **Choose B:** authorized Git and Python:

```sh
python -m pip install -e .
cora --help
cora snapshot . --revision HEAD --output /tmp/cora-ledger.json
cora verify-ledger /tmp/cora-ledger.json --repo .
```

Snapshots attest Git, not target tests. [One-Run](#one-run--one-command-one-evidence-dossier) · [Setup](docs/GETTING_STARTED.md).

## Engineering effectiveness: expert discipline, available to newcomers

**CORA's engineering proposition is about effectiveness, not speed.** A well-executed expert checklist can impose the *same acceptance obligations*: outcome, tests, counterexamples, rollback, evidence and approval. CORA claims no superiority. It aims to **turn the discipline into an agent-guided, revision-bound workflow** for non-programmers, with reproducible source claims for specialists. A prompt alone cannot confer expertise, grant permissions or validate the resulting product.

| What an effective expert checklist demands | How CORA guides the AI agent | What remains necessary |
| --- | --- | --- |
| Define the *product* outcome, actors, data, forbidden behavior and acceptance | **A0 + backward AND-DoD**: SOURCE, TARGET_RUNTIME and EXTERNAL obligations; one unresolved necessary leaf blocks global acceptance | The target owner must judge the actual outcome |
| Implement only a justified change | **Small reversible vertical slices**, dependency/consumer inspection, rollback and original Git **blobs → tree → commit** at pinned BASE/HEAD | A separately authorized writer and accountable target owners |
| Challenge the hypothesis, not merely repeat a passing test | **Preregistered positive/negative oracles**, finite semantic fault models, authorized **physical Git/source mutations**, survivors and explicit counterexamples | Independent target-native tests and relevant security/domain expertise |
| Reassess instead of claiming success from many tests | **Bounded saturation**: count distinct findings and surviving counterexamples; on no progress, revisit assumptions and derive the next unresolved AND leaf | No preselected magic number of mutations or proof of total correctness |
| Distinguish what was observed from what is still asserted | **One-Run and replay** tie a source dossier to the exact Git SHA; portable cockpit explains DoD, blockers and next safe choice | External reviewer, actual host controls, merge and deployment decisions |

**A beginner can drive the *same obligations*, not magically perform the same engineering work.** In a ChatGPT Project, say: *“I need an issue tracker. People report a problem; a reviewer sees it after restart; outsiders must not close it. Guide me one safe step at a time.”* CORA-METHOD derives requirements, positive/negative tests and evidence gaps. With an **authorized write-capable GitHub tool or coding agent**, the operator may then materialize branch, blobs, commits and a PR. An **approved runner** executes target tests and optionally CORA-ENGINE. Without tools: **`METHOD_ONLY` / `NOT_RUN`**, never fabricated execution.

**Operational case (author-reported):** one non-programmer (one FTE) reports directing iKant-EDU with CORA-METHOD in ChatGPT Edu Projects: pinned prompt/ZIP, separate target, authorized Git changes, native tests, CI, human review and separate runtime authorization. [Initial integration](https://github.com/Luke883i/iKant-EDU/commit/ed9f1db6ea81c66e4510c5aea9dc553cc590c7de) · [Historical source baseline](https://github.com/Luke883i/iKant-EDU/blob/1ece6d3147c53e83e62b5e3df3d4cb603597f0b6/README.md) · [Current maintainer guide](https://github.com/Luke883i/iKant-EDU/blob/0cb45f518cafa2d3901d8092757008d74600c268/docs/MCP_FIRST_DEVELOPER.md). This suggests feasibility, not measured productivity or exclusive causal attribution.

**Cryptographic evidence engineering:** content-addressed Git, domain-separated SHA-256, physical counterexamples and exact-revision replay make evidence contestable. See [the worked iKant case](docs/CONVERGENT_ASSURANCE.md#cryptographic-evidence-engineering-and-the-ikant-case) for challenge correlation, HMAC, Ed25519 and writer fencing. No new cryptographic primitive or general security claim. [AOSP programme](https://github.com/Luke883i/academics) · [ROA research](https://github.com/Luke883i/ROA).

**Why numerical and semantic methods matter:** a model that tries ten thousand combinations is not ten thousand product tests. CORA keeps **finite masks**, **physical source mutations**, **original-Git receipts**, **survivors**, **invalidation after changes** and **external observations** distinct. The [Annex B: full bryophyte study (PDF)](https://raw.githubusercontent.com/Luke883i/ROA/519a85bb15e8a964ce2f4d2cb6fdba44ab2382e7/Reticular%20Local%20Abstraction%20RLA-CRC-ECNN/Annex%20B%20-%20RLA%20biological%20Case%20Bryophyte.pdf) and [bryophyte simulator specification](https://github.com/Luke883i/ROA/blob/519a85bb15e8a964ce2f4d2cb6fdba44ab2382e7/Reticular%20Local%20Abstraction%20RLA-CRC-ECNN/ROA%20Bryophyte%20Epistemic%20Lab/ROA_Bryophyte_Epistemic_Lab_README.md) illustrate model execution versus external validation; the water multiplier in equation 12 is not a physiological verdict. The [reticulum regression oracles](https://github.com/Luke883i/cora/blob/6e22d7d0f75829d4fceed442416cd2bf532f22b5/tests/test_reticular_convergence.py) illustrate the engineering counterpart (exact scope, ordering and noncompensatory obligations). This raises the inspectability and falsifiability of the development process; it does not independently demonstrate better shipped-product quality. The [engineering trajectory and source-linked claim ledger](docs/DOCUMENTATION_DOD.md#engineering-effectiveness-trajectory-and-obligations) identify the implemented owners and independent gaps.

**Research question:** which necessary observation should be acquired next, given its cost, relevance, dependencies and authorization? Evidence-acquisition efficiency and human decision benefits remain unmeasured; priority never removes a necessary obligation.

**The rigorous comparison:** for identical A0 obligations and observations, a complete expert AND-checklist and CORA's noncompensatory reticulum must reach the **same bounded decision**; any missing required leaf prevents acceptance. This is **decision-rule parity**, not measured parity between novices and experts or superiority over an expert running tests and review. [Finite documentation regression](docs/DOCUMENTATION_DOD.md#bounded-local-value-demonstration), not product validation.

## Use CORA in a ChatGPT Project — beginner walkthrough

**Path A — Project chat:** no runner means `METHOD_ONLY`; a ZIP cannot execute CORA.

**Start here:** Projects are available to eligible ChatGPT users, including **Plus, Pro, Business, Enterprise and Edu** (and other supported plans). Project instructions and connected apps depend on workspace settings; **subscription alone does not grant GitHub write actions or a test runner**. CORA-ENGINE runs independently of ChatGPT. [Project availability](https://help.openai.com/en/articles/10169521-projects-in-chatgpt).

1. **New repository**: on [GitHub](https://github.com) select **New repository**, create your application and record its Git SHA. The **target repository** is not CORA.
2. **Code → Download ZIP**: take the CORA source from [GitHub](https://github.com/Luke883i/cora) (**no `.git` history**). Copy the [canonical prompt](docs/AGENT_ADOPTION.md#chatgpt-project-beta-adapter). In ChatGPT select **New project** → **Project settings** → **Project instructions** and paste the prompt; attach the ZIP and both [Project Markdown sources](docs/AGENT_ADOPTION.md#project-activation-and-runtime-routing). Neither action runs CORA.
3. **Authorized target source:** attach a verified target ZIP or grant **read access**. GitHub connector abilities vary: read-only is not permission to push or merge; write actions require verified permissions and explicit authorization. Example A0: "A reporter creates an issue; a reviewer sees it after reload; an outsider cannot close it."
4. **Backward plan and authorization:** ask for **backward requirements decomposition**, AND tests, falsifiable roadmap and reversible POST → SQLite → GET slice. In Project chat this is *a proposal*. A **write-capable coding tool**, such as Codex, needs authorization; a **separate Python runner** runs tests. CORA-METHOD guides you **without** executing CORA-ENGINE. Without an authorized runner, say `METHOD_ONLY` / `NOT_RUN`.
5. **Verify, then continue:** commit, run target-native tests and One-Run at the **same SHA**. Use `--chat-step` and `--chat-bundle`; verify the ZIP and upload its latest copy to this Project chat. Read `iterations/000001/handoff.md` as caller history, not the reconciled NEXT. ZIP is **not** automatic chat memory and **neither automatic chat capture nor authenticated review**. [Complete guide](docs/GETTING_STARTED.md#github-and-chatgpt-project-from-zero).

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

**CORA is not an eleventh engineering method.** It packages AND-DoD, falsifiers, reversible Git slices, saturation and SHA-bound replay. Agent reasoning and comparative product effectiveness are unmeasured; source/model checks are not product acceptance. [Method crosswalk](docs/CONVERGENT_ASSURANCE.md#method-crosswalk--borrowed-perspectives-not-full-implementations).

## One-Run — one command, one evidence dossier

```sh
cora process-run . --revision HEAD --process full --one-run --profile comprehensive \
  --output /tmp/cora-run.json --atlas-html /tmp/cora-run.html
cora verify-process /tmp/cora-run.json --repo . --one-run --atlas-html /tmp/cora-run.html
```

The dossier distinguishes `PASS_SCOPED`, `NOT_RUN`, `REFUTED` and `BLOCKED_EXTERNAL`. **The default does not execute arbitrary target tests**; native receipts remain separate. [Chat handoff](docs/AGENT_ADOPTION.md#portable-chatgpt-handoff-opt-in) uses `--chat-step` / `--chat-bundle` for a temporary operator-produced ZIP, **not** automatic memory, a signature or approval.

**[Value Route](docs/CONVERGENT_ASSURANCE.md#value-route-inside-the-existing-one-run):** compare declared PoC alternatives using static dependency candidates, not runtime causality. Preference is for investigation, not authorization. Retain the original `--value-contract` independently for both run and replay. With a chat bundle, use only replayed `continuation.decision` and `value_next`; matching intent alone is insufficient. Historical receipts are not independently attested.

**Change range:** `--change-base BASE_SHA` selects BASE→HEAD (default: one commit); PR metadata remains unverified.

**Gold pilots:** Teddy Node/ICTC HTTP/SQLite only; LUMEN/NILO unobserved. [Evidence](docs/GOLD_ASSURANCE.md).

## How CORA works

**Standard engineering contract:** actor, outcome, owner, negative oracle, rollback and test trace. [Requirements](https://www.iso.org/standard/72089.html) (ISO/IEC/IEEE 29148:2018), [lifecycle](https://www.iso.org/standard/90219.html) (12207:2026), [product quality](https://www.iso.org/standard/78176.html) (25010:2023) and [secure development](https://csrc.nist.gov/pubs/sp/800/218/final) (NIST SSDF) inform these checks; this **does not certify compliance**. [Worked contract](docs/GETTING_STARTED.md).

**Micro-example — three evidence planes:** An AI agent says "done". **Product:** an issue survives restart and outsiders cannot close it. **Software:** UI/API behavior, durable database readback and access denial require **separate real observations**, including negative tests. **Repository:** bind test receipts and rollback to a named Git SHA; source PASS is not product acceptance.

**Additional analytical lenses (research, not standards):** contradicted receipts and unknown consumers remain hypotheses. [Trace material evidence both ways and require inference readback](docs/AGENT_ADOPTION.md#material-evidence-inference-and-readback).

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
