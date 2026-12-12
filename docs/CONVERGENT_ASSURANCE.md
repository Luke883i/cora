# CORA — convergent source and claim assurance

**Document status:** CURRENT
**Current scope:** Typed noncompensatory source-to-obligation convergence.
**Operational use:** Correlate intent, Git change, unknown dependencies and negative source tests.
**Evidence:** Reticulum implementation, contextual policies, source receipts and oracles.
**Limits:** Borrowed methodologies and seeded models are not independent standards certifications.
**Applicable current DoD:** [convergent R1-R4](DOD_PR20_CONVERGENCE.md) specifies scoped obligations and open evidence; its existence is not proof that any gate passed.


## Product/software/repository intent

The single **CORA** product comprises `cora-engine` and `cora-release-verification`; the source reticulum does not create another agent or trust authority. Existing agent and Gold models share `reticulum.ordered_cut`, but retain their prior fixed vocabulary and output formats. The existing profile `.cora/contracts/dod/convergence-dod.json` distinguishes source implementation from full real-world R1–R4 obligations and governed acceptance.

## Cryptographic evidence engineering and the iKant case

**Method, not a new cryptosystem.** CORA makes the path from an intended change to its source-bound justification explicit. The operational novelty under investigation is the composition of human direction, replaceable AI agents, backward conjunctive obligations, content-addressed changes, physical falsification, replay and independent authorization. It is not a proof of superiority over an equivalent expert checklist, nor a claim that a digest certifies software correctness.

| Development step | Concrete observation or falsifier |
| --- | --- |
| Pin intent, BASE and trust policy | Read actual committed Git and target-owned acceptance rules; a candidate cannot approve its own policy. |
| Blob, tree, commit | Git content identities and mode bind preimages and materialized changes; read back the actual object and ancestry. |
| Record and replay | [git_snapshot.py](../src/cora/git_snapshot.py) reads committed trees/blobs; [evidence.py](../src/cora/evidence.py) records commit, path, mode, Git OID, byte size and SHA-256. Domain-prefixed canonical hashes distinguish record and ledger contexts. Replay rejects altered or cross-commit records. |
| Derive AND obligations and mutate | [reticulum.py](../src/cora/reticulum.py) binds scoped assessment and invalidation records; test a separate expected-result rule and real disposable mutations. Finite masks are not physical mutations. |
| Continue and approve | [chat_bundle.py](../src/cora/chat_bundle.py) uses digest-linked iteration manifests; keep a digest outside the archive. A rewritten chain is not independently authenticated. Target tests, reviewer and merge/deployment authority remain separate. |

**Author-reported workflow.** One non-programmer, reported as one FTE, opens ChatGPT Edu Projects, installs the pinned CORA prompt and source ZIP, selects iKant-EDU as a separate target, expresses the result in ordinary language and guides study, acceptance criteria, reversible changes and native tests. An authorized coding agent writes actual Git objects; an approved runner executes target tests and optional CORA-ENGINE. The operator examines the PR, survivors and exact-HEAD CI, separately authorizes integration and runtime operation, observes effects and replans. The [initial public integration](https://github.com/Luke883i/iKant-EDU/commit/ed9f1db6ea81c66e4510c5aea9dc553cc590c7de), [Host-language relay](https://github.com/Luke883i/iKant-EDU/commit/d55a92def44a12a3023e18b6d2349a1cc847a96a) and [semantic-hardening baseline](https://github.com/Luke883i/iKant-EDU/blob/1ece6d3147c53e83e62b5e3df3d4cb603597f0b6/README.md) make a real source trajectory inspectable. They do not measure staffing, time saved, every agent's authorship or causal human productivity. Prompt and ZIP alone are not a runner, native dispatcher or installation. See [adoption](AGENT_ADOPTION.md) and the [manual iKant handoff](https://github.com/Luke883i/iKant-EDU/blob/1ece6d3147c53e83e62b5e3df3d4cb603597f0b6/project/INSTALL_SESSION_CHAT.md).

**Target example — cryptographically governed cognitive communication.** iKant-EDU is an experimental Node.js system with one cognitive core, an optional replaceable language provider and a StateVault writer. Functional responsibilities exchange structured data, not neural activations. The JSONL carrier transmits a request and cognitive contributions to a Host language generator and receives a candidate for local admission. The following mechanisms belong to distinct target-owned routes, not to the CORA engine:

| Source-bound mechanism | Property and boundary |
| --- | --- |
| [Session bootstrap](https://github.com/Luke883i/iKant-EDU/blob/1ece6d3147c53e83e62b5e3df3d4cb603597f0b6/src/session-bootstrap.mjs) | Git blob identity and SHA-256 source lock qualify the local software image; not native ChatGPT installation. |
| [Host-language carrier](https://github.com/Luke883i/iKant-EDU/blob/1ece6d3147c53e83e62b5e3df3d4cb603597f0b6/src/session-chat.mjs) | Request ID, random 128-bit challenge and prompt SHA-256 correlate a completion. A random 256-bit process-local key supplies HMAC-SHA-256 of received answer bytes. Neither authenticates the model nor encrypts the channel; the HMAC is not an issuer signature or durable independent witness. |
| [Governed session](https://github.com/Luke883i/iKant-EDU/blob/1ece6d3147c53e83e62b5e3df3d4cb603597f0b6/src/governed-session.mjs) | Opt-in Ed25519 operator-signed canonical policy under `IKANT_LOCAL_POLICY_V1`, pinned key and revision; separates provider proposal from authorization. |
| [Witness fence](https://github.com/Luke883i/iKant-EDU/blob/1ece6d3147c53e83e62b5e3df3d4cb603597f0b6/src/witness-fence.mjs) | Ed25519 checkpoint under `IKANT_WITNESS_V1` binds previous checkpoint, before/after state, decision, index and scope before permitted commit. A valid signature is not global anti-rollback or truth. |
| [Focus trust policy](https://github.com/Luke883i/iKant-EDU/blob/1ece6d3147c53e83e62b5e3df3d4cb603597f0b6/src/focus-trust-policy.mjs) | Signed ticket, consent and release bind issuer, audience, session, claim, state/request, expiry, nonce reservation and revocation. No blanket authority. |
| [Optional identity adapter](https://github.com/Luke883i/iKant-EDU/blob/1ece6d3147c53e83e62b5e3df3d4cb603597f0b6/src/m2-workos-identity.mjs) | RS256 JWT verification and bounded JWKS acquisition from a pinned HTTPS issuer; not proof of actual OAuth deployment or customer key custody. |

Developing such a protocol means defining its threat boundary and canonical data first, selecting established primitives, isolating private keys from generator text, separating correlation from authentication and authorization, then falsifying wrong-key, wrong-scope, altered-byte, expired, replayed and forked-state cases on the target. [Host relay tests](https://github.com/Luke883i/iKant-EDU/blob/1ece6d3147c53e83e62b5e3df3d4cb603597f0b6/test/session-host-language.test.mjs) and [governance tests](https://github.com/Luke883i/iKant-EDU/blob/1ece6d3147c53e83e62b5e3df3d4cb603597f0b6/test/governance.test.mjs) are named source oracles; reading them is not a fresh execution. An unavailable witness must deny the fenced write; a mismatched completion must not become an admitted response. The neural black box remains opaque, internal cognition is not generally encrypted, and a valid signature does not establish semantic truth. Independent threat assessment, key custody, real Host integration and deployment assurance remain open.

**Claim and counterclaim.** iKant's local epistemic-semantic superiority is structural relative to the same unwrapped LLM without equivalent controls: explicit admission, provenance, refusal and revision. It is not general cognitive superiority or independent net benefit. A stronger conventional baseline may match or exceed it. CORA's contribution is inspectable engineering discipline, not autonomous programming, human learning or economic efficiency already demonstrated. An adverse module comparison or equivalent lower-cost implementation can defeat a necessity or benefit claim; preserve such counterevidence. [ROA](https://github.com/Luke883i/ROA/blob/519a85bb15e8a964ce2f4d2cb6fdba44ab2382e7/README.md) frames informational sufficiency for later queries and revisions; [academics](https://github.com/Luke883i/academics/blob/672bb9502ae7ec3c9062c7b1510f1a07392a8c5b/README.md) owns the broader research trajectory. These systems do not require a shared runtime.

**High-leverage contexts** are regulated financial services (audit, model and ICT risk evidence), healthcare/pharmaceutical controlled-document changes, cybersecurity/critical-infrastructure change assurance, and procurement/professional compliance. Evidence and authorization must remain sector-specific; no audit opinion, medical decision, certification, procurement award or production readiness is conferred by CORA or iKant.

## Exact Git and context workflow

Run `cora convergence-plan --goal G_R1_R4_COMPLETE` for source/external cuts. Run `cora dev-premerge TARGET --base BASE_SHA --head PR_SHA --contextual --intent "The scoped change and its acceptance criteria" --convergence-contract PROFILE --output /tmp/cora-context.json`; replay with `cora verify-contextual-gate /tmp/cora-context.json --repo TARGET --intent "The scoped change and its acceptance criteria" --convergence-contract PROFILE`. After integration, run `cora dev-postmerge TARGET --previous REAL_PREMERGE_MAIN --head ACTUAL_MERGE_MAIN --contextual --intent "The scoped change and its acceptance criteria" --convergence-contract PROFILE --output /tmp/post.json`. The legacy commands without `--contextual` remain unchanged. The contextual gate is DEBT_BLOCKED without an explicit change intent; replay requires the same intent. See [agent adoption](AGENT_ADOPTION.md) for the complete workflow.

The contextual path uses `continuous.evaluate` (BASE-committed policy, exact commits and Git change list), `committed_ontology` (explicit product and software roots), `graph_from_commit` (static Python import **candidates**) and `gold_effects.audit_workflow` (potential CI effects). Missing ontology or unresolved source graph is **DEBT_BLOCKED**. Multiple declared owners and uncertain dynamic/relative imports remain review targets, never inferred runtime callpaths. The profile is PR-editable and must not authenticate its own acceptance.

## Selective witness invalidation, not inferred proof

Supply `--witnesses witnesses.json` with a JSON array, for example:

```json
[
  {"id":"W1","dependencies":["src/pkg/a.py"],"revision":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","scope":"SOURCE"},
  {"id":"W2","dependencies":["src/pkg/b.py"],"revision":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","scope":"EXTERNAL"}
]
```

The actual Git old/new changed paths are combined with transitively affected Python static-import **candidate** consumers. An intersecting witness dependency becomes `INVALIDATED_BY_CHANGED_SOURCE`; a nonintersecting one becomes `NOT_INVALIDATED_REQUIRES_REVALIDATION`, NOT PASS; an external one is always `BLOCKED_EXTERNAL`. All results are replayable against the committed Git source. Dynamic, non-Python and external consumers remain unobserved; the absence of a candidate import never proves no effect.

## DevOps timing and no implicit effects

At intake: record human intent, BASE and acceptance oracle. Before implementation: derive DoD, inspect owner ambiguities and select the smallest reversible slice (CORA does not prove global minimality). At premerge: run the contextual gate, required negative regressions and separate physical mutation oracle as authorized. PR-controlled CI only observes potential workflow effects; it does not execute deployments or authenticate readback. Postmerge: re-pin the actual merged main and redo impact/invalidation. An external reviewer alone can confer approval. `gold-mutate` stays an explicitly invoked mutator with AST/sandbox-limited oracles; CI does not run untrusted target code implicitly.

## 10 million seeded *semantic models*

`cora stress-convergence --require-full` constructs 10 fixed one-million-case sessions with 16 realistic software-assurance failure classes: ambiguous owner, dynamic consumer, self-editing policy, stale SHA, false invalidation, unrelated witness promotion, fabricated physical mutations, surviving mutants, unauthorized execution, unclassified CI effects, forged readback, private pilot inflation, premerge SHA drift, postmerge drift, forged review and missing rollback. The catalog enumerates the empty vector plus every 1–4-way interaction (**2,517 distinct normalized signatures**), including 16 singles and all 120 pairs per session; remaining cases are deterministically seeded mixtures. The last 100k should have zero new signatures in the **finite catalog**. Two full executions must produce byte-identical receipts, zero reference mismatches and zero unsafe model promotions. It executes **zero product-source mutants** and cannot establish statistical validity, semantic completeness, operational recovery or independent reviewer authority.

## External R1–R4 obligations

R1 requires an independently qualified real owner map and non-Python/dynamic consumer investigation; R2 requires real target behavioral mutants and independently attested confinement; R3 requires observed, authenticated target-side readback and effective hosting permissions; R4 requires legitimate private 3/3 source readback plus continuing real pre/postmerge/E2E/rollback tests. The required authorized private-source readback and independently governed target outcomes are **not attested** by current source-candidate CI. Do not give PR-controlled workflows private-repository credentials to create a false green.

Source tests/CI can be `PASS_SCOPED` on an exact head. The complete global goal remains `BLOCKED_EXTERNAL` until the above independently collected evidence converges.

<a id="pr-20-hardening-intent-and-deleted-source-causality"></a>
## Intent binding and deleted-source candidate consumers

The contextual DevOps opt-in accepts `--intent 'human-described bounded change and acceptance criteria'` and binds its digest to the exact BASE/HEAD. A missing per-change intent makes the source gate `DEBT_BLOCKED`; an explicit one is `CALLER_SUPPLIED_UNVERIFIED_BOUND_TO_BASE_HEAD`, **not** actual owner authority. Replay must provide the identical `--intent`; mismatched text, base or head refutes the receipt. When source files are deleted, renamed or change object type, CORA uses both the BASE and HEAD static candidate import graphs so removed modules do not silently lose their pre-change import consumers; a missing required BASE graph is debt-blocked. The existing evidence-lattice topology also uses the shared cycle/dangling-edge validator, retaining its separate evidence status vocabulary.


<a id="reflection-33--typed-method-convergence-and-code-durability-contract"></a>
## Typed method convergence and code-durability contract

The [bounded typed crosswalk](../.cora/contracts/profiles/type-assurance-profile.json) specializes the *existing* method-atlas, artifact-role, ontology and reticulum owners. It declares 20 types in seven planes, links 14 current procedures, 10 methodological references (three ISO standards and seven non-ISO references), nine ISO/IEC 25010:2023 quality characteristics and 12 proposed durability invariants. **The crosswalk is a closed-world candidate, not a measurement of quality, ISO conformity, complete runtime use, or an authority to change/delete source.** The current independent checker is [verify_type_assurance.py](../tools/verify_type_assurance.py), within `cora-release-verification`; it checks exact Git blob bytes at the candidate HEAD and that the baseline is an ancestor.

### Bounded comparative learning: ICTC and iKant_EDU

The two repositories are *external consumer examples*, not the origin of new CORA decision authority. ICTC [#246](https://github.com/Luke883i/ictc/pull/246), [#241](https://github.com/Luke883i/ictc/pull/241), and [#239](https://github.com/Luke883i/ictc/pull/239) exhibit progressive navigation, product-document/presentation coherency, and conservative whole-repository source inventory. iKant_EDU [#216](https://github.com/Luke883i/iKant_EDU/pull/216), [#217](https://github.com/Luke883i/iKant_EDU/pull/217), and [#218](https://github.com/Luke883i/iKant_EDU/pull/218) exhibit minimal method absorption, local-owner-preserving reticular hygiene and a read-only prioritized consumer backlog. The **merged PR status and changed-file patches were inspected through GitHub**; the original target full test suites, native provider delivery, external consumers and deployment were **not executed or attested by this CORA change**. Some source/claim boundaries (e.g. the iKant_EDU #215 cutover) remain explicitly open.

### Source implementation and falsification

- Run `python tools/verify_type_assurance.py --repo . --revision HEAD` from a full checkout and inspect `PASS_SCOPED_STRUCTURAL_MODEL`, `authorization: NONE` and `external: BLOCKED_EXTERNAL`.
- Run `python -m unittest discover -s tests -p 'test_type_assurance.py' -v`. The local source-bundle suite exercises 29 distinct negative model families plus two physically committed synthetic Git mutants. The additional real-CORA test is *skipped outside a full Git checkout*, and on a genuine checkout it clones CORA into a disposable local repository and commits two original-source mutants: an owner symbol rename and an ungrounded removal of an external DoD edge.
- The canonical DoD is **still owned** by `.cora/contracts/dod/method-synthesis-dod.json`; the verifier rejects missing external leaves, cut-edge drift and nested-function spoofing. This does not introduce a second reticular runtime or a new CLI command.
- The existing `.github/workflows/ci-documentation.yml` performs exact-head Python 3.11/3.13 checks and writes a source-only receipt. A workflow file does **not** demonstrate that the job executed, passed or is a required branch-protection check; inspect GitHub checks for the precise final candidate HEAD.

### Non-compensatory acceptance and preserved debt

| Gate | Predicates | Sufficient witness | Current boundary |
| --- | --- | --- | --- |
| R3-G0 | BASE ancestry, commit identity, original blob readback | Exact Git object verification | Source-only |
| R3-G1 | 20 declared types, 7 planes and explicit non-universal scope | Bounded profile validator and missing-type mutants | Source-only |
| R3-G2 | 14 current method owners and no spoofed symbol | Canonical method-atlas, original code AST and physical rename mutant | Original checkout CI pending |
| R3-G3 | 10 categorized references and 9 quality axes | Declared crosswalk and altered-reference/quality mutants | No external standard conformance |
| R3-G4 | 12 typed durability obligations and falsifiers | Negative model suites | No real target durability proof |
| R3-G5 | Original reticular DoD closure, no source-to-external promotion | Changed-edge physical Git mutant | Independent approval absent |
| R3-G6 | Full original CORA tests at one final exact HEAD; real ICTC/iKant target probes | Actual workflow run and target-specific CI readback | Pending verification |
| R3-G7 | Independent reviewers, host rules, deployment behavior and governed rollback | External signed/host evidence | BLOCKED_EXTERNAL |

R3-G0–G5 are constrained source checks; the full claim is an AND of R3-G0…R3-G7. A finite synthetic campaign, local fixture test, accepted Git commit, or source-only CI cannot compensate for a missing external witness. A retained `UNKNOWN` consumer, absent target runtime or unobserved user journey must not become an unused file, safe deletion, release GO, verified product quality, or proof of independence.

### Review and post-merge protocol

Preserve the exact BASE/HEAD and original method-atlas/blob hashes; run `python -m unittest discover -s tests -v` and the checker on the *same* candidate SHA; inspect target-specific consumer and data flow effects for all changed source and documentation roles, plus the actual CI completion state. Perform a separate human review before merge. After a real merge, pin the *actual* merged SHA and run fresh `dev-postmerge`, source regression and the relevant behavioral oracles. Rollback means a separate, explicitly authorized reverse change with new readback; the mere presence of a source `git revert` path is not deployment recovery proof.

<a id="integrated-service-original-source-to-document-to-ai-lattice-candidate"></a>
## Integrated source-to-document-to-AI lattice

**Intent.** CORA retains its single product and its original `cora-engine` and `cora-release-verification` software boundaries. The canonical `method-synthesize` command gains a strictly opt-in `--integrated` mode; no new agent, reviewer, execution authority, CI workflow, or 72nd command is introduced. This joins the existing source synthesis receipt, the full 71-command CLI inventory (eight families), original 14 procedure owners, 20 declared object types, 12 multi-abstraction dimensions, current document registry and original 18 README claim/evidence/falsifier relations. Each join is pinned to **one immutable Git revision** and checked by source replay. The resulting 20-row **semantic_crosswalk** binds each object type to its original method owner, source path, declared standards, quality axes, current-document path references and canonical README claim IDs; a missing owner path or an owner/standard mapping inconsistent with the canonical method atlas is a source contradiction, while an empty document reference is an explicit uncovered link rather than a false proof of compliance.

**Use from a full CORA Git checkout:**

```sh
cora method-synthesize . --revision HEAD --integrated --output /tmp/cora-integrated.json --ai-request-output /tmp/cora-ai-request.json
cora verify-method-synthesis /tmp/cora-integrated.json --repo . --integrated
cora stress-convergence --integrated --require-full --output /tmp/cora-integrated-10m.json
```

The generated AI request contains source-bound IDs and instructions to reverse-infer abstractions, distinguish product claims from tested behaviors, identify adversarial scenarios and positive controls, and recommend minimal reversible owner-preserving changes. It **does not invoke a provider**, leak the source bytes, or autonomously change code. To submit an AI result for safe source-scoped correlation, provide a bounded JSON document with `schema=cora-integrated-ai/1`, original `source_commit`, original `case_digest` and `items` carrying a hypothesis, cited support and counterexample references, an ordered abstraction path, an adversarial scenario, a positive control and `action=INVESTIGATE|RETAIN|REVIEW_ADJUST`. Use `--ai-observations RESPONSE` in both the generate and verify commands. All result items remain `UNVERIFIED_AI_HYPOTHESIS`; a duplicate ID, invented reference, stale source, role promotion or changed digest is rejected.

**Mechanically bounded DoD.** [Integrated lattice](../.cora/contracts/dod/integrated-dod.json) contains eight SOURCE leaves, three source AND-cuts and four EXTERNAL leaves with source and governed roots. The existing `reticulum.ordered_cut` verifies its exact dependency closure. G_SOURCE represents only source relationships and negative oracles; G_GOVERNED also requires real source-target behavior, a real model invocation if used, independently authenticated reviewer and host/product readback. It remains `BLOCKED_EXTERNAL`. `--integrated` only asserts *parity of 71 canonical CLI entrypoints*; it does not assert successful runtime execution of every command or certify ISO conformance. Documentation-to-source joins establish declared paths, README phrase/witness relationships and possible lexical inconsistencies; they are **not natural-language entailment or behavioral proof**.

**Realistic finite falsification, not 10M physical edits.** The opt-in model enumerates 32 finite fault families (stale source, claim drift, dynamic consumer, false compliance, authority promotion, missing runtime, no reviewer, missing rollback and others), with two positive families and 30 adversarial families. Ten million seeded trials and bounded same-seed replay must produce no reference/oracle disagreements; it does not establish saturation of real software defects or product correctness. Real original-source physical adversarial tests intentionally mutate the integrated DoD and README evidence in disposable Git clones. Historical corpus and external target behavior remain independently qualified.

**Ownership and closure.** `src/cora/integrated_service.py` composes `method_synthesis.py`, Git source, original claim evidence, type profile and reticulum, not an alternative source of truth. The capability inventory and artifact roles include the new module and contract. `ci-documentation.yml` runs original checkout source replay, tests, physical mutants and the 10M finite model; check the actual GitHub Actions run **at the final PR HEAD**. An independent reviewer must still assess possible doc false positives, unknown dynamic/external consumers, actual 71-command operational fitness, safety and release readiness. Postmerge rerun must use the actual merged SHA.


<a id="five-synergic-developments--retrograde-mechanized-dod-pr29-candidate"></a>
## Five synergic assurance cuts

The five developments are **one minimal dependency lattice**: Semantic Truth Engine (G_TRUTH) → bounded AI Reasoning Engine (G_AI); a parallel original-source Behavioral Proof Engine (G_BEHAVIOR) and continuous cross-revision Semantic Evolution (G_EVOLUTION); all converge to G_UNIFIED. The governed root G_GOVERNED additionally requires real AI-provider execution where claimed, operational qualification of all commands, independent review, real target runtime and host authorization. Source success cannot compensate for those external leaves.

The canonical [five-synergies contract](../.cora/contracts/dod/five-synergies-dod.json) has 29 nodes, fixed in the existing `reticulum.ordered_cut` validator. The five source goals retain their original owners: `integrated_service.py`, `method_synthesis.py`, `continuous.py`, `git_snapshot.py`, and the canonical documentation proof/role/type atlases. `synergy.py` is a read-only composition, not a second authority.

**Mechanical witnesses by goal:**

- **G_TRUTH:** one-to-one 18 README claims → original source path/test AST witnesses. A missing phrase/path is a source contradiction; an AST symbol or named test is not semantic entailment or an executed behavior.
- **G_AI:** a bounded source-free inference request enumerates abstraction paths and positive/negative controls; response verification requires original SHA and case digest, valid/disjoint support/counterevidence and allowed non-authoritative review actions. Model invocation requires an explicit callback and authorization; live provider quality is not attested by a mock.
- **G_BEHAVIOR:** default NO_EXECUTION; operator-opt-in executes and exact-replays three original, read-only CORA source probes. Real runtime, dynamic callers and all 71 behaviors remain unsupported.
- **G_EVOLUTION:** `continuous.evaluate` uses **BASE-committed** policy to classify actual changed files/renames and preserve review roles. Each delta is correlated to current documents/claim witnesses; unresolved consumers remain UNKNOWN. An apparent semantic relation is review-candidate, not proof of a broken runtime behavior.
- **G_UNIFIED:** same-revision five-goal receipt, original owner coordination, digest replay and mandatory finite fault-class falsification. No G_GOVERNED/ISO/product/release GO is implied.

**Preseeded 1,000,000 semantically realistic finite cases.** [Corpus](../.cora/fixtures/five-synergies-mutants.json) contains 32 independent named scenarios over ten explicit failure dimensions: two benign/source-positive controls and 30 fault-class negatives (source drift, missing contract, false compliance, dynamic consumers, counterfeit evidence, missing tests, unchecked CI, rollback gaps and others). Each scenario carries a predeclared oracle and frozen fault vector checked against separate source-side reference mappings. One million seeded cases per run, then a second run and **byte-identical file comparison**, must yield 62,500 scoped positive controls, 937,500 blocked negatives, no disagreements, and no authorization promotion. These are **not one million independent physical code mutants**. The adversarial suite additionally performs original Git-committed mutations of the README/reticulum, forged behavioral receipts, altered consumer impact, invented AI references and the preseeded corpus; each must be rejected or remain review-required.

**Reviewer acceptance:** exact-head full unit regressions, the original source tests, the 1M model twice, and explicit claim-coverage/CI receipts on the same SHA. G_GOVERNED stays externally blocked; a PR author cannot self-approve protected branch rules, reviewer independence, target execution, hosted AI credentials or deploy/rollback.

<a id="pr31--unified-humanai-atlas-and-backward-derived-maturity-dod"></a>
## Unified human/agent atlas and maturity cuts

**Abstract goal:** Humans and AI agents can use one canonical entry point to discover all declared CORA capabilities, navigate to original source/test/method owners, interpret bounded evidence and identify unresolved conditions for responsible adoption. The source integration remains `cora method-synthesize . --synergic`; optional `--atlas-json` and `--atlas-html` materialize machine-readable and self-contained offline views. The existing `--ai-request-output` remains provider-free. Replay with `verify-method-synthesis --synergic --atlas-json ... --atlas-html ...` re-derives the view from original Git and the verified synergic source report.

The [maturity contract](../.cora/contracts/dod/maturity-dod.json) derives G1 identity, G2 source integrity, G3 behavioral validity, G4 governed delivery, G5 product usability and G6 continuous qualification into one 30-node noncompensatory AND graph. It reuses `reticulum.ordered_cut` and `assess_cut`, not a new proof engine. An existing Git witness path is only `MODEL_ELIGIBLE_UNATTESTED`: it does not mean a passed test, functional correctness or product acceptance. Mandatory external leaves remain `BLOCKED_EXTERNAL` regardless of caller-supplied data, and `authorization` remains `NONE`. The HTML itself is not an observed newcomer acceptance test.

The atlas maps all 71 declared CLI command names, eight capability families, 14 original method owners, Python modules, repository tools, workflow files, tests, documentation and contracts at the exact commit. It records common source blob ancestors rather than treating correlated outputs as independent confirmations. HTML escapes input, uses inline CSS/JS only with no remote assets or network fetches, and links to pinned GitHub source paths requiring authorized access. Neither Git source nor CI success certifies effective hosting rules, public releases, independent reviewers, real maintained-target benchmarks, longitudinal validity or operational rollback.

Current source DoD: exact-HEAD original Git replay of source JSON and HTML; 71/8/14 catalog parity; noncompensatory six-gate assessment; real committed Git reviewer-promotion mutant rejected; altered HTML and shared-origin claims rejected; static source/testing references never promoted to execution proof; full regression tests and CI status inspected on the final candidate SHA. Actual host enforcement, third-party behavior and observed usability remain external debt.

## Method crosswalk — borrowed perspectives, not full implementations

CORA is a **source-evidence correlation framework**, not a replacement for the following methods. The table identifies *the observation transferred into CORA* and the boundary that prevents the observation from becoming an unearned claim. A named method does not establish implementation of the entire method.

| Established method | Bounded CORA use / source owner | Does not demonstrate |
| --- | --- | --- |
| C4 / arc42 | Declared product/software/file structure and [architecture](ARCHITECTURE.md), `cora.ontology.json` | Automatically inferred runtime containers, a complete C4 model or arc42 views |
| Domain-Driven Design | Declared owners, responsibilities and boundaries in [ontology](../cora.ontology.json) and [artifact roles](../cora.artifact-roles.json) | Full bounded-context discovery, ubiquitous language or domain truth |
| Static dependency analysis | `src/cora/graph.py` / manifest adapters: candidate Python imports, declared package relations | Dynamic imports, runtime invocation or all non-Python consumers |
| Graph theory / SCC | Typed dependency paths, DoD topological ordering, missing edges and cycle detection | General SCC decomposition, centrality scores or full graph analytics |
| Event/data lineage | Git objects, history, change receipts and portable [chat iteration](AGENT_ADOPTION.md) | Runtime event causality, certified data origin or signed human events |
| Formal methods / contracts | AND-dependency DoD, explicit invariants, falsifiable negative conditions | Model checking, theorem proving or exhaustive formal verification |
| Mutation / metamorphic testing | Finite preseeded fault models, positive/negative oracles, opt-in physical mutants | Model count equaling real target executions or exhaustive metamorphic coverage |
| Software archaeology | Commits, co-change history, old/new dependency candidates and provenance | Hidden usage inferred from historical co-occurrence |
| Threat modeling / assurance | Trust boundaries, policy-sensitive actions, negative tests and unverified authority | A full STRIDE model, penetration test or attested host enforcement |
| Architecture fitness functions | Replayed bounded source DoD, erosion/debt signals and CI-workflow candidates | Global architecture optimality, complete maintainability or approved release |

**Transfer across levels (source-supported examples).** [ICTC browser/role/viewport evidence](https://github.com/Luke883i/ictc/blob/e641526114a508e24f86e8554c027d8cd6bbe715/v3/browser-onto-compliance-v1.py) records screenshot-producing tests; its [UI/UX audit](https://github.com/Luke883i/ictc/blob/e641526114a508e24f86e8554c027d8cd6bbe715/v3/s4-a6-ux4-uiux-mount-audit.md) identifies semantic representation faults; its [656-to-12 contract](https://github.com/Luke883i/ictc/blob/e641526114a508e24f86e8554c027d8cd6bbe715/v3/uiux-656-absorption-contract.json) binds them to candidate owners. [Actual source mutants](https://github.com/Luke883i/ictc/blob/e641526114a508e24f86e8554c027d8cd6bbe715/v3/release-readiness-e2-product-mutants.mjs) are a distinct runtime-related gate. These are repository witnesses, not an independently reproduced ChatGPT-container session.

[iKant_EDU's computational cognitive architecture](https://github.com/Luke883i/iKant_EDU/blob/73842c1d71ea1b1faa3903b255d00cd09b1b6cb6/docs/IKANT_COGNITIVE_SUBSTRATE.md) provides a testable *functional* self/world model with bounded recurrent workspace, appraisal and replaceable LLM; [source-consumer archaeology](https://github.com/Luke883i/iKant_EDU/blob/73842c1d71ea1b1faa3903b255d00cd09b1b6cb6/docs/CORA_PR_A_BACKLOG.md) keeps dynamic consumers UNKNOWN. No claim of biological equivalence, phenomenal consciousness or product acceptance follows.

**One falsifiable claim, three views:** “this file can be deleted safely” is a requirement; missing static import candidates are only one observation; a dynamic consumer, unrun negative test or unrelated Git revision is a falsifier or open obligation. CORA makes the gap reviewable; it cannot authorize removal.
