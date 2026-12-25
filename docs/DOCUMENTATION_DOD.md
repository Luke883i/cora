# CORA documentation semantic DoD

**Document status:** CURRENT
**Current scope:** Source-checkable documentation graph and independently unverified reader gates.
**Operational use:** Apply source/provenance, anchor and status checks to every registered document.
**Evidence:** Markdown registry, claim-to-Git profile and negative tests.
**Limits:** Finite machine readability is not a human study or external approval.


The [machine contract](../.cora/contracts/dod/documentation-dod.json) defines 28 nodes: 18 source obligations, three independent external obligations, five intermediate cuts, and two global roots.

**G_DOC_SOURCE** requires all of I_VALUE, I_ACCESS, I_CONSISTENCY, I_OPERATION, and I_EVIDENCE. **G_DOC_ACCEPTED** requires G_DOC_SOURCE and E01, E02, and E03. Every dependency is AND-composed.

## Current reticular DoD — global, intermediate and local

**Global G_RETICULAR_SOURCE (AND):** a new reader can locate the current product contract and two execution routes; every tracked Markdown has one source-bound classification; navigation links and anchors resolve; operative documents cannot silently promote historical records into current instructions; every hardening change preserves existing software/test/profile consumers. This is a *source-checkable editorial cut*, composed with the existing 28-node documentation contract, not another assurance engine or self-certifying release gate.

**Global G_RETICULAR_ACCEPTED (AND):** G_RETICULAR_SOURCE plus genuine unfamiliar-reader E01, independently operated maintained-target E02 and effective GitHub host/non-author-review E03. Neither static text scanning nor local CI can discharge these external duties.

| Intermediate cut | Necessary local conditions | Existing owner, witness or counterexample |
| --- | --- | --- |
| I_IDENTITY | L01 README names product/software/repository and alpha limits; L02 METHOD_ONLY vs ENGINE execution and independent adoption authority remain distinct | README, ARCHITECTURE, AGENT_ADOPTION; original S01–S03; falsify an auto-approval claim |
| I_NAVIGATION | L03 exactly 49 registered Markdown (32 active, 17 historical) with original-Git parity; L04 all local paths, headings and legacy anchor aliases resolve; five reader routes remain accessible | `verify_documentation.census_markdown`; original navigation mutants and source/origin readback |
| I_AUTHORITY | L05 every live-to-historical Markdown edge is explicitly framed as prior/historiographic evidence, never today's operative DoD; L06 archive records and the three protected historical out-of-archive exceptions remain byte-identical | `historical_authority_issues`, historical blob registry, file-lab/architecture negative and legitimate-history positive fixtures |
| I_CONSUMERS | L07 retain or migrate every exact README heading/phrase consumed by original source verifiers, claim-profile anchors and tests; L08 first-read, File Lab, release and governance routes resolve to current owners; each core method page links directly to its scoped current DoD rather than relying on INDEX-only discoverability or archival proxies | `verify_documentation.py`, `verify_repository_contract.py`, `verify_layout_simplification.py`, `documentation-proofs.json`; negative deleted-heading/replaced-owner mutants |
| I_EVIDENCE | L09 exact-HEAD documentation/census/claim replay and original test suite, with surviving and inconclusive mutants recorded; L10 independent runtime/user/reviewer/host evidence remains explicit debt | Candidate Git SHA, CI check-runs, typed source reports and separate external receipts; zero self-issued authorization |

**Non-compensatory falsifiers:** missing or duplicate registry entry; broken relative link or anchor; forged Git blob/parity; operational link to a historical DoD without a local historical qualifier; historical file rewrite; loss of a heading still required by a downstream consumer; README promise inflated to enterprise approval; a locally green finite simulation called product-runtime evidence. Each must be rejected by its *relevant* checker or retained as an unresolved gap; a lexical scan cannot assert open-world semantic completeness.

**Measured outputs:** registry coverage 49/49, current 32, historical 17, 17 archival byte identities, no unclassified current document, zero ambiguous historic-authority edges, zero broken tracked links/anchors, retained original 18 claim/evidence leaves and parser census of 71 declared CLI commands. These are declared **acceptance thresholds**, not a statement that the candidate's CI has run. The census exposes directed edges, inbound nonindex counts, historical outbound counts and Git parity to challenge archive-index-only reachability. Remote URLs are `NOT_PROBED`; actual users, execution trust and platform governance are independently assessed.

**Minimal-change discipline:** correct current consumer links and original verification predicates *before* removing a heading; never relocate or rewrite protected historical source to make topology cosmetically uniform. The historical audit remains retrievable from the INDEX, not a current engineering rule. This section records the current desired outcome without altering the original machine DoD IDs, S01–S18 authorities or E01–E03 boundaries.

## Engineering effectiveness: trajectory and obligations

**Source-derived trajectory, not a causal superiority study.** The engineering proposition spans several implemented owners rather than a single prompt or a single checker. The following milestones are verified as historical merged PR subjects and anchored to current source/documentation owners; a merged PR alone is **not** proof of runtime quality at a later SHA.

| Trajectory milestone | Concrete engineering leverage | Current inspectable owner / boundary |
| --- | --- | --- |
| [Executable self-governance](https://github.com/Luke883i/cora/pull/78), [portable source targets](https://github.com/Luke883i/cora/pull/79) | A0 and explicit non-promoting source gates; heterogeneous repository handling | [noncompensatory reticulum](../src/cora/reticulum.py), [method guide](AI_CODE_ASSURANCE.md) |
| [Consumer hypergraph](https://github.com/Luke883i/cora/pull/82), [physical counterfactuals](https://github.com/Luke883i/cora/pull/83) | Falsify deletion and dependency assumptions against original Git and target-native observers where available | [forensic guide](HOLISTIC_FORENSICS.md), [continuous workflow](CONTINUOUS_DEVELOPMENT.md) |
| [Chat cockpit](https://github.com/Luke883i/cora/pull/87), [beginner adoption](https://github.com/Luke883i/cora/pull/90) | A beginner-facing choice of explain/replan/next check, with verified optional handoff | [Project adapter](AGENT_ADOPTION.md#chatgpt-project-beta-adapter), [chat bundle](../src/cora/chat_bundle.py) |
| [External test pilot](https://github.com/Luke883i/cora/pull/98), [One-Run](https://github.com/Luke883i/cora/pull/99) | Evidence from separately executed maintained-target tests and original Git, not source-only simulation | [capability reference](CLI_REFERENCE.md), [native evidence guidance](GOLD_ASSURANCE.md) |
| [Agent reuse contract](https://github.com/Luke883i/cora/pull/102), [product/software/repo distinctions](https://github.com/Luke883i/cora/pull/103), [typed AND graph](https://github.com/Luke883i/cora/pull/105) | One owner for constraints, exact scopes, refusal to promote missing external witnesses | [adoption](AGENT_ADOPTION.md), [architecture](ARCHITECTURE.md), [reticulum tests](../tests/test_reticular_convergence.py) |

**Minimal semantic kernel of efficacy (five linked steps).** (1) Ask for the target's product, software and Git-repository contract at **A0**. (2) Derive a **necessary AND graph** backwards, preserving distinct SOURCE / TARGET_RUNTIME / EXTERNAL obligations. (3) Direct a permitted coding agent to materialize a minimal reversible branch, not a grand speculative rewrite. (4) Challenge it with independently specified positives/negatives, finite semantic mutants and, when supported, actual original-Git/target-native counterexamples; log survivors and replan when progress stalls. (5) Replay receipts at the observed SHA and leave unobserved runtime, host governance and reviewer obligations open. These five are **not** five independently certified software capabilities; each names a required consumer/evidence boundary.

**Comparison to a well-executed expert checklist:** a rigorous checklist with *the same required leaves, evidence identities and no-bypass AND rule* yields the same logical accept/not-accept decision. CORA's differentiator is **operationalizing and preserving** the procedure for a conversational operator plus external agent, with source-bound tests, counterexamples and handoff. This is conditional **decision-rule parity**, not evidence that inexperienced operators attain expert accuracy or superior target outcomes. No comparative randomized study, independently recruited beginner cohort, productivity study, validated safety delta or real-world product superiority is observed here.

**Access is not execution.** ChatGPT Projects can hold CORA-METHOD instructions on supported plans including Plus, Pro and Edu, but Project context does not automatically reach external coding agents. Authorized GitHub **write-capable** actions can materialize branch/commit/PR when available; ordinary GitHub read access does not. Only a real approved runner executes native tests or CORA-ENGINE. A source ZIP is not Git history. Independent actor, host and product acceptance are still **BLOCKED_EXTERNAL**. [Official Projects availability](https://help.openai.com/en/articles/10169521-projects-in-chatgpt) · [GitHub app availability](https://help.openai.com/en/articles/11145903-connecting-github-to-chatgpt).

**Testable conditional equivalence:** a finite model comparison (all combinations of four SOURCE leaves plus a blocked EXTERNAL leaf) can compare an independently authored Boolean checklist against the existing `cora.reticulum.assess_cut` semantics: SOURCE root should be model-eligible iff every SOURCE prerequisite is present; EXTERNAL must never become an observed acceptance through local text inputs. A passing model oracle proves **only its declared finite truth table**, not real agent quality or native target behavior. See `tests/test_reader_navigation.py` for the source-facing regression. External efficacy study design requires matched agent/task baselines, identical acceptance oracles, measured successful product outcomes and independent operators; do not substitute a link-only comparator for that study.

## Post-106 Project prompt: 30-PR trajectory and scoped DoD

**Pinned main:** `7f1cd6a5bf968eed34ab9da572a6b7defe26b279`, merge PR #106. These are the thirty most recently merged PRs (not a consecutive numerical range or thirty independent experiments). The following grouping is analytical; titles and scope originate in GitHub PR records, while the prompt requirements are a new inference.

| Trajectory group | Thirty source milestones | Inferred prompt obligation |
| --- | --- | --- |
| **74–78: research → executable contract** | [#74](https://github.com/Luke883i/cora/pull/74) 7-repository source atlas; [#75](https://github.com/Luke883i/cora/pull/75) public field guide; [#76](https://github.com/Luke883i/cora/pull/76) novice coordination research; [#77](https://github.com/Luke883i/cora/pull/77) conventional science evidence; [#78](https://github.com/Luke883i/cora/pull/78) executable governance | Research and bounded source evidence feed A0, not an acceptance certificate. |
| **79–86: portability → Git/consumers** | [#79](https://github.com/Luke883i/cora/pull/79) target-neutral Git portability; [#81](https://github.com/Luke883i/cora/pull/81) non-root manifests; [#82](https://github.com/Luke883i/cora/pull/82) consumer hypergraph; [#83](https://github.com/Luke883i/cora/pull/83) physical counterfactuals; [#84](https://github.com/Luke883i/cora/pull/84) owner contraction; [#86](https://github.com/Luke883i/cora/pull/86) contract-safe consolidation | Keep target ontology, original Git, consumer graph, reversibility and physical counterexamples. |
| **87–91: beginner cockpit → readable CI** | [#87](https://github.com/Luke883i/cora/pull/87) verified cockpit; [#88](https://github.com/Luke883i/cora/pull/88) beginner documentation; [#89](https://github.com/Luke883i/cora/pull/89) named tests/CI; [#90](https://github.com/Luke883i/cora/pull/90) novice-first adoption; [#91](https://github.com/Luke883i/cora/pull/91) evidence convergence | Single beginner cockpit, portable opt-in handoff, and native tests without invented host authority. |
| **93–99: capability selection → real target pilot** | [#93](https://github.com/Luke883i/cora/pull/93) self-closure ledger; [#94](https://github.com/Luke883i/cora/pull/94) opt-in tools; [#95](https://github.com/Luke883i/cora/pull/95) CLI native oracles; [#96](https://github.com/Luke883i/cora/pull/96) 81-owner routing; [#97](https://github.com/Luke883i/cora/pull/97) Semgrep/native evidence; [#98](https://github.com/Luke883i/cora/pull/98) foreign native pilot; [#99](https://github.com/Luke883i/cora/pull/99) One-Run reconciliation | Use relevant existing owners; 81-owner catalog is not 81 executions or independently proven outcomes. |
| **100–106: governance → product communication** | [#100](https://github.com/Luke883i/cora/pull/100) OneShell boundary; [#101](https://github.com/Luke883i/cora/pull/101) guard mutants; [#102](https://github.com/Luke883i/cora/pull/102) agent reuse contract; [#103](https://github.com/Luke883i/cora/pull/103) three object ontology; [#104](https://github.com/Luke883i/cora/pull/104) Git read bounds; [#105](https://github.com/Luke883i/cora/pull/105) typed reticulum; [#106](https://github.com/Luke883i/cora/pull/106) engineering value | Preserve typed AND-evidence, product/software/repo distinctions, reviewer and runtime vetoes. |

**Minimum post-106 change:** Keep one canonical Project beta v2 prompt in [AGENT_ADOPTION](AGENT_ADOPTION.md#chatgpt-project-beta-adapter), original P01–P25 and S1–S3/C1–C3, exact target ownership and source/runtime/host vetoes. Add five newcomer clauses N1–N5 in the *same* code fence: outcome and three-object explanation; actual host tool discovery; CREATE/BUILD/VERIFY/OPERATE/MAINTAIN/EVOLVE/RETIRE; one reversible beginner choice; continued Git/CI/issue/consumer surveillance on demand. This is not a new CORA engine, a live monitoring service, or implicit GitHub authority.

**Backward AND-DoD:** `G_PROMPT_ACCEPTED = G_PROMPT_SOURCE AND E01_NOVICE AND E02_REAL_TARGET AND E03_HOST_REVIEW`. Source root `G_PROMPT_SOURCE = I_INTENT AND I_EXECUTION AND I_FALSIFICATION`, from local leaves L01–L08. The typed proposed graph, actor/effects contract, rollback, source owners and metrics are extensions of the [existing documentation DoD](../.cora/contracts/dod/documentation-dod.json) under `project_prompt_post106`. Missing external necessary evidence blocks acceptance.

**Falsification matrix:** 25 legacy P-obligations × 3,600 plus 5 novice N-obligations × 2,000 = **100,000 distinct full-prompt source-text counterfactuals**, each scored under an independently specified expected failure ID. Four adversarial forms: remove first required clause fact, remove second fact, add an adjacent contradictory order, or inject an order from lower-trust host/issue text. Scenarios vary roles, product phases and unavailable evidence. Preserve the original 10,000 adversarial prompts and 200 benign presentations; SHA-256 fingerprints detect duplicate texts. Zero survivors is the *source-text* acceptance threshold. It does not imply 100,000 semantically independent concepts, language-model evaluations, original-Git mutations, active beginner participants or product/runtime tests.

**Execution:** `python -m unittest -q tests.test_project_instructions` on an authorized clone pinned to the candidate HEAD, plus existing documentation and CI workflow checks. Keep all source test failures and negative controls visible. A mutable copied ZIP and an unexecuted checklist are not the target native test run.

**Open external leaves:** E01 an unfamiliar novice completes an independent product task; E02 a maintained target passes native positive/negative, rollback and maintenance oracles; E03 real host permissions, independent reviewer and authorized protected merge/release. The Git source tests cannot satisfy these leaves. Real ChatGPT Project behavior and connected tools vary by environment.

**Rollback:** revert post-106 source changes on the proposal branch, retaining historical Git records, original Project P01–P25, native target tests and the earlier [4,800-character historical prompt snapshot](https://github.com/Luke883i/cora/pull/91) as *historical*, while treating the new 6,200-character prompt ceiling as an explicitly scoped candidate guardrail.

## Bounded local value demonstration

**Secondary, narrow source-document experiment (not the engineering value proposition).** Imagine the same proposed issue-tracker change under two source review strategies. The code parses and CI is green, but nobody has yet executed a restart persistence check, a forbidden-actor negative test or independent review. A *link-only documentation check* can certify that destinations still resolve; it cannot distinguish the statement "CI green certifies target product" from a careful source-scoped claim. CORA's existing `verify_readme_multiscale_contract` rejects that specific false promotion, while leaving the missing target tests and human approval open. This is a **local, constructed information advantage over a link-only checker**, not proof of better outcomes than a mature CI + tests + peer review process.

| Evidence plane | Available observation in the example | Honest decision |
| --- | --- | --- |
| Target product | Restart and unauthorized-access observations **not run** | `NOT_RUN`; product acceptance remains open |
| CORA software | A local source-text oracle identifies a preregistered false claim | `REFUTED` for that textual claim only |
| Git repository | A named revision and source/check receipts, when executed and read back | `PASS_SCOPED` only for checks actually run |
| Human and host | No independently authenticated reviewer or required-check enforcement observed | `BLOCKED_EXTERNAL` |

**Seven source documents, seven distinct owners:**

| Current Markdown | Primary role | Failure that must stay visible |
| --- | --- | --- |
| `README.md` | Product promise and reader routing | Inflated acceptance or unproved superiority |
| `docs/GETTING_STARTED.md` | Runnable onboarding / no-runner route | Confusing instruction with actual execution |
| `docs/ARCHITECTURE.md` | Product/software/repository and source-owner map | Promoting a source module into target runtime truth |
| `docs/INDEX.md` | Exhaustive navigation, not a second authority | Link existence confused with a true claim |
| `docs/DOCUMENTATION_DOD.md` | Source/external AND acceptance oracles | Calling synthetic coverage a reader study |
| `docs/AGENT_ADOPTION.md` | Canonical opt-in Project adapter and agent task packet | Claiming a prompt transfers permissions or runs CLI |
| `docs/AI_CODE_ASSURANCE.md` | Backward method and falsification discipline | Confusing a finite mask with physical source testing |

**Preregistered challenge, deterministic source-only replay.** In `tests/test_reader_navigation.py`, `test_100_complete_cross_document_value_mutations` builds 100 distinct **complete seven-file textual alternatives** (700 in-memory full-document representations). Each variant changes all seven documents without changing any Markdown link destination. Two classes of meaning-preserving edits (20 variants) are expected to survive; eight classes of **affirmative false promotions** (80 variants) are expected to be rejected by the existing multiscale README oracle. Expected classes and claims are fixed before checking; SHA-256 fingerprints prevent duplicates. This does not constitute 700 physical Git mutations, 100 independent readers or 100 different target test executions.

| Compared source-only check | 80 adversarial full-document bundles rejected | 20 benign bundles accepted | Domain and interpretation |
| --- | ---: | ---: | --- |
| Link-destination-only comparator | **0/80** | **20/20** | By construction, all destinations are unchanged; it measures navigation only |
| CORA finite multiscale source oracle + positive reader guards | **80/80** | **20/20** | Only the eight predeclared false-claim families; no open-world semantic guarantee |

**Reproduction:** use an authorized checkout of the candidate Git HEAD and run `python -m unittest -q tests.test_reader_navigation.ProgressiveDocumentationTests.test_100_complete_cross_document_value_mutations`. Inspect exit status and the printed stream digest; compare against the HEAD's committed test source. Also run `python -m unittest -q tests.test_reader_navigation.ProgressiveDocumentationTests.test_cto_100_local_global_editorial_mutations` to protect the earlier 100-source-text oracle. A ZIP without original Git history can exercise code but cannot attest the pinned Git tree. The post-refactor exact-HEAD CI and independent source review remain separate DoD leaves.

**Falsification limits:** the same project authors authored both the semantic oracle and the adversarial phrases; these finite attacks are vulnerable to overfitting. New paraphrases, claims located outside the README, broken target behavior, reviewer impersonation and actual host policy remain **unmeasured** by this comparison. A competent conventional review process with domain-specific semantics may reject the same claims. The bounded advantage is **better discrimination than link-only validation for this declared challenge**, not dominance over CI, code review, security tools or external audit.

**Independent satellite-only challenge:** six extra diagnostic variants insert the same unsafe sentence into exactly one of the six satellites while keeping README unchanged. All six evade the *README-specific* multiscale predicate by design; this does not show whether unrelated repository-wide checkers catch them. Therefore the 80/80 result cannot be extrapolated into an all-document semantic safety claim. Cross-document claim interpretation is an explicit open source-coverage leaf.

**Editorial alternatives, tested as proposals (not human preference evidence):** marketing-first risks unsupported superlatives; CLI-first obscures the initial decision; ontology-first can overwhelm a novice; proof-first points the reader to one reproducible claim, an explicit comparator and the missing external evidence. The selected proof-first route preserves original headings, the canonical prompt and current owners. This follows the separation of tutorials, how-to, explanation and reference described by [Diataxis](https://diataxis.fr/), without claiming Diataxis certification; secure-development tasks and evidence boundaries are consistent in intent with [NIST SSDF SP 800-218](https://csrc.nist.gov/pubs/sp/800/218/final), not a conformance audit.

**Unresolved AND leaves:** E01 independent unfamiliar-reader completion, E02 an externally maintained real-target test and E03 effective host/non-author review. No trial count, controlled external comparison, signed witness or production-readiness conclusion is implied by the 100-case source experiment.

## Source obligations

- **I_VALUE:** README explains the product promise before the internal implementation history, distinguishes product/software/repository, and never inflates its proof claims (S01, S02, S03, S06).
- **I_ACCESS:** Complete inventory and navigable links from README; newcomer walkthrough and AI agent adoption; each Markdown gets exactly one registry record (S04, S05, S07, S08, S18).
- **I_CONSISTENCY:** Correct DoD precedence, historical material preserved, contextual intent included in procedures, alpha/merge/publication separated, all 43 baseline Markdown present (S09, S10, S12, S16, S17).
- **I_OPERATION:** CLI reference covers the real parser; repository checks and operational documents agree with the current methods (S11, S13, S14).
- **I_EVIDENCE:** Negative tests, source regression and CI run at the final revision (S15).

The registry provides original Git blob references for the 43 baseline Markdown files. Historical ADRs and audits are historical records, not current acceptance authority. Current guides may be revised without changing the conclusions that the historical documents reached.

## External obligations

- **E01:** A truly unfamiliar engineer completes the first-read task without prior chat guidance.
- **E02:** An independent coding-agent operator completes adoption on a different maintained repository with a real oracle and PR review.
- **E03:** An administrator demonstrates effective required checks and independent reviewer access.

A passing static document verifier is a source-contract observation, **not** proof that I_EVIDENCE has completed final-head CI or that external obligations exist. G_DOC_ACCEPTED stays BLOCKED_EXTERNAL until real outside witnesses have been collected.

## Falsification requirements

Negative fixtures must reject missing files, duplicated identities, broken links, wrong history classification, missing CLI references, incomplete contextual intent, altered DoD prerequisites and claims of release authorization from source checks alone. The test results must be bound to the exact final Git SHA. Synthetic model coverage and local fixtures are not human usability tests.

<a id="revision-bound-claim-to-evidence-profile-merged-pr-22"></a>
## Revision-bound claim-to-evidence profile

The separate [claim/proof profile](../.cora/assurance/documentation-proofs.json) binds each S01–S18 leaf to one README proposition in its actual section, a named implementation/contract file, an existing test source and a concrete falsifier. The [source verifier](../tools/verify_claim_evidence.py) reads each witness as a Git blob from the **same pinned commit**, checks fixed semantic boundary oracles (including CLI parser, intent digest, declaration IDs, legacy blob identity, source-vs-external DoD and cross-document contradiction patterns), and emits a replayable SHA- and blob-attributed receipt.

From an authorized checkout, with the original documentation baseline reachable in Git, run:

```sh
python tools/verify_claim_evidence.py --repo . --revision HEAD --output /tmp/cora-doc-proofs.json
python tools/verify_claim_evidence.py --repo . --revision HEAD --verify-report /tmp/cora-doc-proofs.json
```

A source receipt means **PASS_SCOPED_SOURCE** for the implemented *finite* predicates and Git provenance only. The checker cannot prove all meanings in natural language or any real runtime behavior. Test-file paths are source-role witnesses, not attestations that the tests executed. The exact final-HEAD GitHub check-runs and independent E01 (novice), E02 (real agent/target pilot), E03 (effective host and non-author reviewer) must be observed separately; `G_DOC_ACCEPTED` remains `BLOCKED_EXTERNAL` and `authorization=NONE`.

Adversarial Git fixtures physically commit contradicting current-doc claims, detached intent wiring, parser drift, DoD edge changes, historical blob rewrites, CI proof omissions and stale receipt forgeries. They exercise falsifier sensitivity rather than assert exhaustive semantic proof. The source-oracle code and its profile are PR-editable and cannot approve changes to themselves.

<a id="progressive-navigation-micro-dod--pr-23-source-merged"></a>
## Progressive navigation and five reader paths

No parallel documentation engine is introduced. Reuse the source leaves **S01–S18** and the revision-bound claim profile and the existing `verify_documentation.py` entrypoint. The following **editorial DoD is a proposed non-compensatory cut**, not a new certificate of human understanding:

| Local cut | Necessary property and source evidence | Falsifier / user |
| --- | --- | --- |
| **N1 Identity** | CORA is one evidence-first product, one Python CLI distribution with two declared software identities, and a distinct repository; first-screen README and ontology | Rename one identity while keeping links syntactically valid; newcomer |
| **N2 Useful first screen** | Value proposition, recommended workflow, concrete user audience, alpha/limitations and existing MIT license are visible before disclosure | Hide license or safety limits in collapsed material; evaluator |
| **N3 Progressive routes** | Five uniquely identifiable reader–lens routes map product, software, repository, governance and evidence in a single visible catalog; no JS or competing catalogs | Remove, duplicate or misroute a lens; introduce a competing fold; reader |
| **N4 Audience path** | Getting started, coding agent, forensics, human product/security/release owner and full index are directly accessible without expanding | Misroute one persona to a wrong/absent task; newcomer/agent |
| **N5 Evidence and authority** | DoD, actual CLI/source verifiers, revision-bound proof profile, Git/CI and independent decision rights remain distinct | Promote model PASS to approval, claim real runtime or publication; reviewer |
| **N6 History and semantic minimalism** | The 48-item index and 17 historical blobs remain intact; the 18 README claim/proof leaves, complete parser, first-use task routes and bounded truth predicates must remain green. Line count is tracked as a diagnostic, **never a release gate** | Remove a claim, stale Git status, misleading runtime authority, break a user route or a link; maintainer |

**G_NAV_SOURCE = N1 ∧ N2 ∧ N3 ∧ N4 ∧ N5 ∧ N6.** This is checked only by finite structural/semantic source predicates, existing provenance contracts, and actual CI on the reviewed HEAD. **G_NAV_ACCEPTED = G_NAV_SOURCE ∧ E01 ∧ E02 ∧ E03**, so an unfamiliar-human navigation trial, an independent maintained-target agent pilot and host-enforced non-author review remain **BLOCKED_EXTERNAL** without actual witnesses.

The `test_reader_navigation.py` experiment creates **1,000 reproducible adversarial editorial/reader-target input variants** across ten prespecified mutation families. They are ten classes with 100 distinct text vectors each, *not* 1,000 independent humans, authentic user sessions or independent semantic concepts. Each variant must break an explicit current invariant while an unchanged source must pass; output reports case counts and family-specific survivors. The mutation corpus cannot measure real task completion, calibrated product quality or accessibility in every browser. Human first-read remains the falsifier for those external claims.

## Capability and method completeness — source cut

The [capability atlas](../.cora/assurance/capability-atlas.json) is the machine census for the `cora` CLI and non-CLI repository surfaces. It records **71 commands / eight method families**, per-command implementation and test-source witnesses, explicitly classified target-side effects, and all tracked modules, operational tools, CI workflows and contract/documentation records. Do not interpret 71 subcommands as 71 separately qualified user-visible product outcomes.

The companion [capability DoD](../.cora/contracts/dod/capability-dod.json) is a noncompensatory AND lattice: **C01–C07** distinguish identity, complete parser/dispatch documentation, effects, repository inventory, cross-document chronology, Git provenance/replay and actual CI attribution. The Git source verifier can check bounded parts of C01–C06; **C07 cannot become observed CI success merely because its source code or tests exist**. E01–E03 remain independent user, maintained-target and host/reviewer acceptance obligations.

Source replay, from an authorized CORA checkout:

```sh
python tools/verify_capability_atlas.py --repo . --revision HEAD --output /tmp/cora-capability.json
python tools/verify_capability_atlas.py --repo . --verify-report /tmp/cora-capability.json
```

Every generated receipt binds method and test-source Git blob OIDs to a revision. The verifier checks `argparse` entrypoints, source-import/dispatch relationships, test-file syntax/role, current method documentation, repository-surface completeness, sensitive interaction labels, DoD edges and critical README/architecture/changelog consistency. A reported test OID is a **source witness only**: no execution, branch protection, release, reviewer or functional correctness is authenticated. Actual required CI status must be observed on the exact final SHA outside the source receipt; external behavior must be tested separately.

<a id="pr42-readme-semantic-refactor-amendment-source-bound-not-human-acceptance"></a>
## README semantic preservation and falsification

The former **≤180 physical-line** gate has been falsified: adding harmless Markdown whitespace can fail it, while compact lines can contain false claims. A numeric line budget is **not** a valid proxy for clarity, safe onboarding, correctness or semantic preservation. The rule is retired as a blocking predicate; line/word counts remain optional diagnostics. This amendment does not change the original 28-node documentation evidence DAG or promote E01–E03.

The [machine-readable README refactor DoD](../.cora/contracts/dod/documentation-dod.json) adds a separately checked, non-authorizing `readme_refactor` contract. Its **ten source cuts** cover exact S01–S18 section/claim binding, current source/release identity and dated provenance truth, first-use order, all five reader routes and five declared lenses (now one visible reader–lens catalog), exact 71-command identity, One-Run status honesty, Git-tracked relative links, explicit independent-operator limits and finite falsifiers. All ten are AND-required: a missing source claim or incorrect disclosure defeats a source PASS regardless of other successes.

The [navigation regression](../tests/test_reader_navigation.py) maintains the original 1,000 adversarial vectors and adds **10,000 deterministic, distinct, preregistered variants** (`seed=883`, 20 families × 500): 4,000 meaning-preserving editorial transformations that must PASS and 6,000 false-authority/claim-count/command/link/traceability changes that must FAIL. Zero incorrect classifications, original-Git 18/18 proof replay, exact-HEAD Python 3.11/3.13 CI and a proofable checksum of the mutant stream are the SOURCE thresholds. A **true unfamiliar engineer**, an external maintained-target agent study and effective protected GitHub non-author review remain separately **BLOCKED_EXTERNAL** without real operator witnesses.

The README is the current product entry; a source-document pass cannot approve a release. The current navigation regression source and `README.md` Git blob must be compared to the reviewed candidate, with commit identity invalidated by any subsequent edit. No new orchestrator, auto-merge, release, or paper-only human study is authorized.


<a id="pr48--cto-facing-multi-abstraction-front-door-dod-source-candidate"></a>
## CTO first-read clarity and source-bound front door

**Goal:** reduce the work required for a new reader to find a defensible,
source-linked product claim, rather than increasing the apparatus used to
describe it. The README now states value, an ordinary engineering
method, two authentic project histories, one practical invocation and
limits. The supporting docs keep the detailed engineering example,
architecture, role distinctions and machine contracts.

**Noncompensatory SOURCE leaves (each must pass on the same Git HEAD):**

| Leaf | Required, falsifiable observation |
| --- | --- |
| R48-A clarity | First read distinguishes observable product outcome, Python software, Git repository and agent/host roles; technical vocabulary precedes CORA's proprietary labels. |
| R48-B compression | Root README at most 1,800 whitespace words, introductory promise 115–310 words, with no competing second source-of-truth or deleted supporting contract. Word counts are **guardrails**, not human comprehension proofs. |
| R48-C source identity | All 18 S01–S18 original claims remain bound to their required README sections and original Git blob/test references; 71 commands remain inventory, not 71 demonstrated behaviors. |
| R48-D multi-abstraction evidence | ICTC browser role/viewport witness and 656 screenshot-derived issues/12 root causes are separated from synthetic UI campaigns and physical source mutants; iKant_EDU is a **computational cognitive architecture**, not biological/phenomenological cognition, and source history keeps UNKNOWN consumer and protected-workflow constraints. |
| R48-E method honesty | Backward AND-gate acceptance, bounded slices, seeded fault combinations, independent model oracle, real isolated mutants, novelty-window stopping rule, continuation advice and same-HEAD invalidation remain distinct. |
| R48-F usability/routing | Five existing readers, five declared lenses, quickstart and One-Run, clean relative links and the comprehensive 48-document index survive. The full corrective-action app contract is preserved in the existing continuous-development guide. |
| R48-G falsification | 100 additional unique local/global editorial mutations: 20 benign acceptances and 80 planted semantic faults rejected. Original 1k/10k vector campaigns retain 1,000 rejected, 4,000 accepted equivalences and 6,000 rejected dangerous changes, zero survivors. |
| R48-H integrity | No original tests, protected CI workflows, historical Git blobs, owners or product software rewritten merely to pass editorial review. CI, git diff and replay are checked against the **final candidate SHA**. |

**Global DoD:** R48-A ∧ R48-B ∧ R48-C ∧ R48-D ∧ R48-E ∧
R48-F ∧ R48-G ∧ R48-H ∧ E01 ∧ E02 ∧ E03. The eight SOURCE
leaves can be supported by local source and CI receipts; E01 actual
unfamiliar-reader comprehension, E02 externally maintained target
behavior and E03 enforceable host/human reviewer gates remain
**BLOCKED_EXTERNAL** until independently observed.

**Performance criteria proposed for an actual CTO study, not yet
observed:** first-read identification of value, operating model,
evidence limits and next action without historical context; shortest
path to reproduction; questions asked and interpretation errors
recorded against a deliberately competing long-form baseline. Neither
static assertions nor deterministic lexical mutants measure this.

**Source owners:** `README.md`; `tools/verify_documentation.py`;
`tests/test_reader_navigation.py` (100 new + historical 1k/10k);
`.cora/assurance/documentation-proofs.json`; `docs/INDEX.md`;
`docs/ARCHITECTURE.md`; `docs/CONTINUOUS_DEVELOPMENT.md`.
The original machine-readable DoD is **retained**, not weakened.

<a id="pr48-migration--source-derived-claritycompression-and-external-qualification"></a>
## Source-derived clarity, compression and external acceptance

This amendment refines the existing R48-A–H AND-gate; it does **not** create a competing DoD or replace the fixed S01–S18 ledger.

- **C / Clarity:** on first scan explain what CORA inspects, why source assurance differs from coding, the path from a falsifiable goal to a scoped decision, and the next command. Structural text checks can reject missing claims; they cannot measure comprehension.
- **K / Completeness:** preserve all S01–S18, five reader routes, five lenses, exact CLI/One-Run/replay path, and source-versus-runtime/host status. The full ten-method comparison belongs to the existing [convergence guide](CONVERGENT_ASSURANCE.md#method-crosswalk--borrowed-perspectives-not-full-implementations).
- **X / Compression:** primary README contains the value/method/usage/limits and two concrete examples without duplicating method documentation or PR archaeology. README whitespace words and first-scan bounds are guardrails; eliminate duplicate narrative while keeping verifiable anchors.
- **V / Multi-audience value:** CTO reads the decision boundary; developer obtains a testable next action; reviewer finds independent falsifiers; forensic engineer traces Git/source lineage; product owner sees external acceptance limitations. Success requires a real first-read study, not word frequency.
- **E / Evidence:** ICTC has separate (i) role/viewport browser screenshot-producing code, (ii) screenshot-derived semantic UX audit, (iii) 656/12 source contract and (iv) real E2 physical source mutants. iKant_EDU has a bounded functional computational cognitive architecture and a recoverable Git/consumer history. Neither demonstrates a fresh run by CORA, an independent ChatGPT-container test or user acceptance.
- **F / Falsification:** 100 deterministic *text/document* variations across local README and linked current docs must include 20 meaning-preserving changes accepted and 80 corrupted claims/links/gates rejected, with zero wrong outcomes; retain the original 1k/10k campaigns. One variant is not one physical software mutation or human respondent.
- **I / Integrity:** use only existing document source owners, preserve historical records, protected CI and product software; recheck on the final PR head and after each subsequent commit. Actual CI, original-Git replay and independent review are different oracles.

**Global obligation = C AND K AND X AND V AND E AND F AND I AND E01 AND E02 AND E03.** Local source tests can support bounded C/K/X/E/F/I; V as *observed human comprehension*, user/target trials and enforced host approval remain **BLOCKED_EXTERNAL** until witnessed. `PASS_SCOPED` must never substitute for them.

## Enterprise-evaluable documentation cut — non-authorizing

**Global outcome G_ENTERPRISE_EVALUABLE:** a CTO can determine product identity, run a bounded local source review, reproduce its receipt, locate each authoritative current document and distinguish source checks from independent acceptance. This is **not** enterprise certification, procurement approval, a signed release or evidence that external target behavior was validated. The evaluation is noncompensatory: an absent required source check is `REFUTED_SOURCE`; satisfied source checks with absent external evidence are `BLOCKED_EXTERNAL`; fully populated declarations yield only `EVALUATION_ELIGIBLE`, never automatic approval.

**Source obligations (S0–S11, all required):** exact Git revision; complete 49/49 Markdown census and Git parity; 32 declared active and 17 historical paths; standalone active-document contracts; zero broken relative links or anchors; five distinct reader routes; current product/CLI/agent boundary; bounded README word budget (at most 2,900 words, including five beginner steps and engineering-effectiveness mapping) with no PR-numbered headings; nonpromotional assurance method; CycloneDX candidate-CI scope without invented attestations; SCA restricted-scope disclosure; release documentation that requires exact candidate HEAD. Each obligation is owned by the existing [documentation verifier](../tools/verify_documentation.py), [claim-evidence verifier](../tools/verify_claim_evidence.py), [repository verifier](../tools/verify_repository_contract.py), or the corresponding [release workflow](../.github/workflows/ci-release-candidate.yml). They do not independently attest execution by the GitHub host.

**External obligations (E0–E7, non-inferable from Git source):** first-read human comprehension, genuine maintained-target experiments, independently identified reviewer, enforced hosting rules, verified signed provenance, security acceptance, release-manager decision and independent operational review. Each requires externally attributable evidence and remains open until that evidence is actually supplied.

**DoD-of-DoD:** each obligation must name a source, an independent oracle or concrete falsifier, the owning verifier, the exact revision invalidating prior evidence and whether the observation is SOURCE or EXTERNAL. The 20-bit AND-cut is stressed with 1,000,000 deterministic distinct finite vectors, plus physical Markdown/claim corruption controls in [enterprise documentation regression tests](../tests/test_enterprise_documentation.py). The vectors exercise *contract semantics*, not a million independent repository edits, people or real product executions. The original 10,000 README counterexamples remain separately required. Failures must remain distinguishable from `NOT_RUN`; every new source revision requires fresh candidate-SHA CI.

**Live-document history metric:** zero numbered PR narratives in operational Markdown prose outside the explicitly historical CHANGELOG and index. The original verifier strips only compatibility anchor tags, Markdown link destinations and inline code identifiers before searching; paths, aliases and archival Git identities remain intact. The standalone-pr-narrative negative control rejects a fabricated current PR claim while accepting valid legacy links. This lexical gate is necessary but does not prove complete semantic de-storicization.

**Minimality rule:** prefer one existing authoritative owner over a new parallel registry, engine, framework or dashboard. Archive identity is retained; index-only visibility is not evidence of current operational use. No document may claim that Git hashes, SBOM generation or green source CI establish reviewer identity, supply-chain signing, protected hosting or enterprise readiness.

## Reader-first engineering transfer — current minimum source DoD

**Goal:** an unfamiliar CTO or engineer can locate what CORA does, reproduce a source-scoped command, challenge an overclaim, and see what remains blocked, without learning its development chronology first. This is a *source/documentation candidate* measure; no documentation unit test establishes actual human comprehension or external readiness. Reuse the original `S01–S18` documentation contract, verifier, Chat bundle source and source-tested editorial budgets. No second registry, product, software engine, approval gate or "enterprise-ready" designation.

| ID | Necessary source condition | Measurable bound / owner / falsifier |
| --- | --- | --- |
| R63-01 | Product / software / repository boundaries not conflated | README names all three; `docs/ARCHITECTURE.md` owns scope, no second engine; existing source verifier |
| R63-02 | First command, verification and verdict visible | Quickstart and One-Run both retain executable CLI invocation; `PASS_SCOPED`, `NOT_RUN`, `REFUTED`, `BLOCKED_EXTERNAL` stay discriminable |
| R63-03 | One canonical ChatGPT Project adapter | Exactly one paste-ready beta prompt under `docs/AGENT_ADOPTION.md`; README and `GETTING_STARTED.md` link it, not duplicate its instructions |
| Project adapter v2 | Agent task packet and portable continuation source gates | 25 distinct mandatory instruction obligations, 25 additive authority-counterexample patterns, 10,000 unique bounded adversarial text variants (5,000 corrupted clauses; 5,000 additive contradictions) and 200 benign controls. All source mutants must receive their independently predeclared rejection reason; no model/real-target acceptance follows from lexical passes. |
| R63-04 | Least-privilege permissions and host boundary | Plus/Edu is a *recipe baseline*, not a guaranteed entitlement; connected GitHub permissions depend on the actual tool and authorization; read access is not write approval; local CLI needs real execution |
| R63-05 | Temporary handoff accurately described | `src/cora/chat_bundle.py` retains ZIP/source receipt, `iterations/000001/handoff.md`, finite limits and no signature/memory/approval claim |
| R63-06 | Evidence-backed crossrepo narrative | Seven real historical PR links across CORA, ICTC, Teddy, iKant_EDU; no assertion that CORA independently validated their products |
| R63-07 | Terms are discriminating | Blobbing, materialization, falsification, AND-DoD and finite saturation distinguish source objects, outcomes and inferential limits |
| R63-08 | Preservation and bounded complexity | 49 registered Markdown, 32 active/17 historical, historic byte identity and zero broken local links; root README **at most 1,750 words**, current navigation and documentation test bounds |
| R63-09 | Negative controls catch narrative corruption | Existing 1k, 10k and enterprise finite source falsifiers; targeted physical text mutants for false connector write/authorization claims, prompt duplication, wrong handoff path, and invented approval |
| R63-10 | Exact-head review and no self-approval | Candidate exact Git SHA, repository/documentation/claim verification, relevant native tests and CI; effective host protection, independent review and user trials remain separate |

**Source cut:** `R63_SOURCE = R63-01 ∧ R63-02 ∧ ... ∧ R63-10`. **Governed cut:** `R63_ACCEPTED = R63_SOURCE ∧ E01_FIRST_READ_HUMAN ∧ E02_AGENT_ON_EXTERNAL_MAINTAINED_TARGET ∧ E03_ENFORCED_HOST_AND_NON_AUTHOR_REVIEW`. A missing obligation is `BLOCKED_EXTERNAL` or `REFUTED`, never averaged away.

**Historical editorial budget (superseded by the current contract below):** 1,750 words. The direct reader report that Project onboarding was inadequate demonstrates why the former 1,450-word heuristic blocked a complete five-step path. That change and its source-test limit were simultaneous; neither number is an engineering standard or evidence of human comprehension. Use progressive disclosure into the single prompt owner; preserve source/external assurance boundaries.

**Checklist before PR acceptance:** snapshot exact BASE/HEAD; verify zero deleted/renamed runtime objects; read-back canonical prompt and source ZIP path; run `python tools/verify_documentation.py --repo .`, `python tools/verify_claim_evidence.py --repo . --revision HEAD --output /tmp/cora-reader-proofs.json` and `--verify-report /tmp/cora-reader-proofs.json`; execute `test_reader_navigation.py`, `test_enterprise_documentation.py` (including R63 negatives), and `test_chat_bundle_portability.py`; inspect exact-HEAD GitHub checks and record external gates without claiming they passed.

### ChatGPT Project and timeless navigation — source acceptance

**Project prompt priority:** current target instructions, explicit tool/permission checks and a separate coding-agent task packet must be observable, not inferred from merely pasting into ChatGPT Project. A0, backward AND-DoD, test falsifiers, original Git receipts and opt-in handoff remain distinct. The canonical ZIP contract is `iterations/000001/{step.json,source-receipt.json,dod.json,handoff.md,manifest.json}`; the source-bound verifier cannot certify model obedience, prompt injection resistance or external user comprehension.

**User outcome:** a first-time reader identifies a ChatGPT Project path directly in the README; the Project adapter remains canonical in `AGENT_ADOPTION.md`, without duplicated prompt text. The five steps specify plan availability without invented entitlement, GitHub read access versus explicitly authorized write actions, a real runner for CORA-ENGINE and native tests, and the finite ZIP handoff path.

**Noncompensatory source gates:** README project-path presence; five readable and sequence-checked steps; zero PR-number chronology in the README; no changed archival blob; registered Markdown graph still 48/48; product/software/repository boundaries; version- and permission-truthful claims; existing 1k/10k editorial mutants; exact-HEAD CI. The README budget is **2,900 words** with a **26,000-byte exclusive cap** as provisional lint guardrails, expanded to explain engineering effectiveness, the matched expert-checklist obligations and conditional novice-to-Git workflow; the first-scan introduction keeps its independent 380-word maximum. These source metrics are not a universal readability standard or a human comprehension study.

**External gates:** unfamiliar reader first-task completion, independently maintained target/runner test, protected reviewer authorization and real Project access remain **NOT_ATTESTED** until witnessed. A source checklist does not authenticate GitHub permissions or a ChatGPT Project execution.

## Post-126 epoch boundary — source inventory, retention and novice access

Baseline: CORA main [2fb7958f](https://github.com/Luke883i/CORA/tree/2fb7958fb125894ce7f6a3c42485552f5468af79), original tree `3a533ac8ce207611d21e7e2e34c15552b1dc1814` (the three preceding candidate trees match their merged trees; 42/42 candidate workflows reported successful; original identities in Git). This is a source inventory and a prospective closeout, not signed origin or universal behavioral proof. The exact Git tree, not a copied path list, owns every blob identity. All 17 historical registry baseline blobs match that tree. GitHub API source/tree readback is not a local original-history checkout or a signed supplier statement.

The baseline recursive tree has 360 blobs, 5,860,134 bytes: 44 .cora, 17 .github, 11 root, 1 assets, 57 docs, 1 examples, 55 research, 6 schemas, 66 src, 78 tests, 24 tools. The 202 existing role rules cover 360/360 with no unmatched rule in the path-pattern census; this is declared role coverage. The 49 registered Markdown documents include 17 immutable historical records; research .markdown and non-Markdown evidence remain separately classified. The capability atlas has 65 Python modules, 24 operational tools, 14 workflows, 71 test modules, 26 internal DoDs, 3 profiles and 6 assurance records. 71 CLI declarations match 71 documented commands and 71 atlas entries; each declared method and test path exists. These are source witnesses, not 71 universally demonstrated behaviors.

**Intruder audit / retention decision:** no deletion or move is justified by this source census. In particular the research ZIPs in observer-compiler-paper are consumed by ci-semantic-lattice; the 149-source register by public-field-guide build/audit tools; the original `pr01-37-commit-diff-audit.json` by genealogy and engineering-closure code; the emblem by presentation contracts and tests. Historical verification JSON without a direct lexical consumer is still retained as declared history; no-hit is UNKNOWN, not permission. Research assets are not installed package runtime. Preserve original Git and review any future relocation through artifact-audit, file-lab, layout mapping, source replay, affected native consumers and independent retention approval. No new archive is needed merely to hide assurance volume.

**Engineering adequacy:** distinguish product outcome, executable engine/release tools, repository contracts/tests/history, and METHOD_ONLY guidance. A novice directing an AI needs intent-to-evidence traceability and authority separation; this motivates the assurance mass, not a claim that every file is needed in every operation or that novice effectiveness has been demonstrated. AoA /1-/3, Bound Capture, Negative Continuation, Physical Evidence Link and Portable Gold Continuation are executable opt-ins in existing owners. The optional AoA runtime is owned by `workflow_rationalization.py` and the existing comprehensive/portable One-Run owners: original native observation, separate capture pins, negative continuation, reported physical outcomes, and declared Gold/dependency linkage. The target's own runner supplies its vote; CORA replays original inputs, not authority asserted by a chat or self-digest. See [AoA input and replay contract](CLI_REFERENCE.md#aoa-bound-capture--portable-gold-continuation-experimental). Document route mode:literary is method-only, not an executable document engine; independently observed target adoption, authentic pin custody, full causal closure, complete dynamic coverage, actual novice usability and agent substitution remain open.

**Closeout AND obligations:** EPOCH1 exact Git/role/document registry and immutable history; EPOCH2 beginner route, accurate visuals, exact prompt owner, scoped read/write/runner and fallback; EPOCH3 S01–S18 and 71-command parser/dispatch/witness coverage; EPOCH4 AoA original-input replay, bounds and negative preservation; EPOCH5 native candidate CI and reproducible review artifacts; EPOCH6 independent users, maintained target, host review and release authorization. No compensating gate, no stable-release or new tag claim. Verify with the original documentation, claim-evidence, capability-atlas, artifact-role and One-Run gates; the candidate's actual CI is required, not the baseline's green state. Rollback by reverting the bounded source changes; retain the published alpha.

**Editorial tournament (bounded source experiment):** the candidate combines ten identity lenses, ten novice entry narratives and ten decision-value lenses (1,000 complete compositions), keeping the same substantive body and existing scope boundaries. The selection rule maximizes the weakest of identity, novice and enterprise lexical scores, then total lexical scores and compactness. This is a declared editorial proxy, not 1,000 independent authors, proof of universal semantic equivalence, or a usability study. The three compact action cards use real Markdown destinations and text fallbacks, not simulated UI. The benchmark was informed by [GitHub README guidance](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes) and [OpenSSF Scorecard](https://scorecard.dev/) risk categories; neither is a conformance claim. Actual independent users, support, runtime and protected hosting evidence remain separate.

The tournament's Git object tree is `a2b072ceceb2c3f9fcdbbdce3aa812ec94595f6a`: 1,000 distinct complete README blobs (23,087,500 bytes), ten subtrees, and the original generation recipe `86f8070703f61a1b81b91e0ed73cac21bbf5c8c6`. Winner `identity-0/README-015.md`, blob `60f85aaaeb2fc6b1bc472266671f69b1e832b0b6`, 2,649 whitespace words and 362 in the first scan. Scores (declared lexical proxy): identity 10/10, novice 9/10, enterprise 9/10; weakest-axis-first, then total and compactness. This is a separate, unreferenced laboratory tree, not 1,000 new tracked documents; Git garbage collection may eventually remove unreferenced objects. The selected composition is the editorial baseline; its qualified successor distinguishes method METHOD_ONLY from engine NOT_RUN in the novice route, preserving the original effectiveness oracle's unique mutation anchor. The original source obligations, 18 claim leaves, negative tests and independent acceptance boundary remain necessary.

### Editorial Gold — reader-first source qualification

One front door: engineering identity and value before setup; measured anatomy linked to eight actual CLI families; two authorized usage routes; a worked product lifecycle; interpretation of One-Run observations; one navigation catalog; explicit limits. The Project flow diagram belongs with onboarding, not the first-read definition. Keep the document experiment a short, explicit opt-in linked to the existing, byte-pinned guide; verify its scope and reject false authority rather than freezing its README phrasing.

Conjoin original technical truth, 18 claim leaves, real local links, exact Git inventory, Project/CLI nonregression and finite reader-coherence cuts. Mutation operators must alter the intended property (no silent no-op). Scope identity declarations to the introduction; reject hidden, late or ambiguous roles while allowing harmless whitespace. Reuse the current value sentence for cross-document counterexamples, not a stale quotation. Require actionable first request, scoped output interpretation, real family counts and reject exact/near-exact substantial repetition. Positive controls include independently phrased complete requests and opt-in descriptions; negative controls include keyword-preserving contradictory authority, generic or missing lifecycle, altered data, and near-duplicate prose. These are finite source predicates; no universal semantic or human-usability claim.

Acceptance still requires the complete original seeded campaigns and exact-head CI. Independent readers must demonstrate that they can explain the product, choose A/B, begin a read-only tomography and interpret a scoped result; this is not inferred from passing editorial tests. The 2,900/380-word budgets remain maxima, not quality scores. No change to native runtime, protected Project sources, release authority or historical contracts.
