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

**Method, not a new cryptosystem.** CORA makes the path from an intended change to its source-bound justification explicit. The candidate contribution under investigation is the composition of human direction, replaceable AI agents, backward conjunctive obligations, content-addressed changes, physical falsification, replay and independent authorization. It is not a proof of superiority over an equivalent expert checklist, nor a claim that a digest certifies software correctness.

| Development step | Concrete observation or falsifier |
| --- | --- |
| Pin intent, BASE and trust policy | Read actual committed Git and target-owned acceptance rules; a candidate cannot approve its own policy. |
| Blob, tree, commit | Git content identities and mode bind preimages and materialized changes; read back the actual object and ancestry. |
| Record and replay | [git_snapshot.py](../src/cora/git_snapshot.py) reads committed trees/blobs; [evidence.py](../src/cora/evidence.py) records commit, path, mode, Git OID, byte size and SHA-256. Domain-prefixed canonical hashes distinguish record and ledger contexts. Replay rejects altered or cross-commit records; see [Git snapshot and evidence oracles](https://github.com/Luke883i/cora/blob/6e22d7d0f75829d4fceed442416cd2bf532f22b5/tests/test_evidence_contract_and_git_snapshot.py) for tampering, cross-commit mismatch and dirty-worktree independence. Symlinks, LFS pointers and oversized blobs can remain unresolved; content identity is not evidence that every dependency was observed. |
| Derive AND obligations and mutate | [reticulum.py](../src/cora/reticulum.py) binds scoped assessment and invalidation records; test a separate expected-result rule and real disposable mutations. Finite masks are not physical mutations. The [reticulum regression oracles](https://github.com/Luke883i/cora/blob/6e22d7d0f75829d4fceed442416cd2bf532f22b5/tests/test_reticular_convergence.py) explicitly check the 1,024-node depth, legacy order, duplicate dependencies and external non-promotion. |
| Continue and approve | [chat_bundle.py](../src/cora/chat_bundle.py) uses digest-linked iteration manifests; keep a digest outside the archive. A rewritten chain is not independently authenticated. A matching receipt hash binds bytes, not the truth of a caller-supplied runtime observation; the [source-only snapshot contract](https://github.com/Luke883i/cora/blob/6e22d7d0f75829d4fceed442416cd2bf532f22b5/src/cora/git_snapshot.py) deliberately distinguishes unresolved objects from observed blobs. The [continuity and replay oracles](https://github.com/Luke883i/cora/blob/6e22d7d0f75829d4fceed442416cd2bf532f22b5/tests/test_chat_bundle_portability.py) cover changed receipts, nonsequential rounds, false certification and invalidation on source change. Target tests, reviewer and merge/deployment authority remain separate. |

**Author-reported workflow.** One non-programmer, reported as one FTE, opens ChatGPT Edu Projects, installs the pinned CORA prompt and source ZIP, selects iKant-EDU as a separate target, expresses the result in ordinary language and guides study, acceptance criteria, reversible changes and native tests. An authorized coding agent writes actual Git objects; an approved runner executes target tests and optional CORA-ENGINE. The operator examines the PR, survivors and exact-HEAD CI, separately authorizes integration and runtime operation, observes effects and replans. The [initial public integration](https://github.com/Luke883i/iKant-EDU/commit/ed9f1db6ea81c66e4510c5aea9dc553cc590c7de), [Host-language relay](https://github.com/Luke883i/iKant-EDU/commit/d55a92def44a12a3023e18b6d2349a1cc847a96a) and [semantic-hardening baseline](https://github.com/Luke883i/iKant-EDU/blob/1ece6d3147c53e83e62b5e3df3d4cb603597f0b6/README.md) make a real source trajectory inspectable. The [repository-maintainability consolidation](https://github.com/Luke883i/iKant-EDU/commit/0cb45f518cafa2d3901d8092757008d74600c268) retains the prior core and writer while reorganizing research, packaging and documentation; the [maintainer guide](https://github.com/Luke883i/iKant-EDU/blob/0cb45f518cafa2d3901d8092757008d74600c268/docs/MCP_FIRST_DEVELOPER.md) separates runtime distribution from historical verification. They do not measure staffing, time saved, every agent's authorship or causal human productivity. Prompt and ZIP alone are not a runner, native dispatcher or installation. See [adoption](AGENT_ADOPTION.md) and the [manual iKant handoff](https://github.com/Luke883i/iKant-EDU/blob/1ece6d3147c53e83e62b5e3df3d4cb603597f0b6/project/INSTALL_SESSION_CHAT.md).

**Target example — cryptographically governed cognitive communication.** iKant-EDU is an experimental Node.js system with one cognitive core, a replaceable language provider (not required for every bounded task, but needed for open linguistic generation) and a StateVault writer. Functional responsibilities exchange structured data, not neural activations. The JSONL carrier transmits a request and cognitive contributions to a Host language generator and receives a candidate for local admission. The following mechanisms belong to distinct target-owned routes, not to the CORA engine:

| Source-bound mechanism | Property and boundary |
| --- | --- |
| [Session bootstrap](https://github.com/Luke883i/iKant-EDU/blob/1ece6d3147c53e83e62b5e3df3d4cb603597f0b6/src/session-bootstrap.mjs) | Git blob identity and SHA-256 source lock qualify the local software image; not native ChatGPT installation. |
| [Host-language carrier](https://github.com/Luke883i/iKant-EDU/blob/1ece6d3147c53e83e62b5e3df3d4cb603597f0b6/src/session-chat.mjs) | Request ID, random 128-bit challenge and prompt SHA-256 correlate a completion. A random 256-bit process-local key supplies HMAC-SHA-256 of received answer bytes. Neither authenticates the model nor encrypts the channel; the HMAC is not an issuer signature or durable independent witness. |
| [Governed session](https://github.com/Luke883i/iKant-EDU/blob/1ece6d3147c53e83e62b5e3df3d4cb603597f0b6/src/governed-session.mjs) | Opt-in Ed25519 operator-signed canonical policy under `IKANT_LOCAL_POLICY_V1`, pinned key and revision; separates provider proposal from authorization. |
| [Witness fence](https://github.com/Luke883i/iKant-EDU/blob/1ece6d3147c53e83e62b5e3df3d4cb603597f0b6/src/witness-fence.mjs) | Ed25519 checkpoint under `IKANT_WITNESS_V1` binds previous checkpoint, before/after state, decision, index and scope before permitted commit. A valid signature is not global anti-rollback or truth. |
| [Focus trust policy](https://github.com/Luke883i/iKant-EDU/blob/1ece6d3147c53e83e62b5e3df3d4cb603597f0b6/src/focus-trust-policy.mjs) | Signed ticket, consent and release bind issuer, audience, session, claim, state/request, expiry, nonce reservation and revocation. No blanket authority. |
| [Optional identity adapter](https://github.com/Luke883i/iKant-EDU/blob/1ece6d3147c53e83e62b5e3df3d4cb603597f0b6/src/m2-workos-identity.mjs) | RS256 JWT verification and bounded JWKS acquisition from a pinned HTTPS issuer; not proof of actual OAuth deployment or customer key custody. |

Developing such a protocol means defining its threat boundary and canonical data first, selecting established primitives, isolating private keys from generator text, separating correlation from authentication and authorization, then falsifying wrong-key, wrong-scope, altered-byte, expired, replayed and forked-state cases on the target. [Host relay tests](https://github.com/Luke883i/iKant-EDU/blob/1ece6d3147c53e83e62b5e3df3d4cb603597f0b6/test/session-host-language.test.mjs) and [governance tests](https://github.com/Luke883i/iKant-EDU/blob/1ece6d3147c53e83e62b5e3df3d4cb603597f0b6/test/governance.test.mjs) are named source oracles; reading them is not a fresh execution. The named GOV S4/W2/W3/W5/F1 cases in [governance tests](https://github.com/Luke883i/iKant-EDU/blob/1ece6d3147c53e83e62b5e3df3d4cb603597f0b6/test/governance.test.mjs) specify wrong-key denial, unavailable witness, fork/replay rejection, failed-commit availability stop and writer fencing. The [Host P0 tests](https://github.com/Luke883i/iKant-EDU/blob/1ece6d3147c53e83e62b5e3df3d4cb603597f0b6/test/session-host-language.test.mjs) specify forged, missing or late completion refusal. An unavailable witness must deny the fenced write; a mismatched completion must not become an admitted response. [Source-lock tests](https://github.com/Luke883i/iKant-EDU/blob/0cb45f518cafa2d3901d8092757008d74600c268/test/pr3-source-lock.test.mjs) reject altered bytes without a Git checkout; [continuity tests](https://github.com/Luke883i/iKant-EDU/blob/0cb45f518cafa2d3901d8092757008d74600c268/test/pr3-continuity.test.mjs) require operator and per-turn persistence opt-ins and exercise two Node processes. [GOV F8](https://github.com/Luke883i/iKant-EDU/blob/0cb45f518cafa2d3901d8092757008d74600c268/test/governance.test.mjs) refuses a signed permit for a different proposed state: authentication of an issuer is not authorization of arbitrary content. The neural black box remains opaque, internal cognition is not generally encrypted, and a valid signature does not establish semantic truth. Independent threat assessment, key custody, real Host integration and deployment assurance remain open.

**Epistemic transition, not just secure transport.** The [K22 forecast tests](https://github.com/Luke883i/iKant-EDU/blob/1ece6d3147c53e83e62b5e3df3d4cb603597f0b6/test/k2-precommit.test.mjs) reject post-hoc commitment and reconciliation on revoked basis; the [K23 revision tests](https://github.com/Luke883i/iKant-EDU/blob/1ece6d3147c53e83e62b5e3df3d4cb603597f0b6/test/k2-cognitive-delta.test.mjs) specify application and compensating undo without altering original claim truth; the [K24 same-state decision tests](https://github.com/Luke883i/iKant-EDU/blob/1ece6d3147c53e83e62b5e3df3d4cb603597f0b6/test/k2-cognitive-consumer.test.mjs) specify VERIFY rather than ANSWER for a scoped mismatch, with same-state selective ablation and withdrawal restoring baseline control. The [decision-control admission](https://github.com/Luke883i/iKant-EDU/blob/1ece6d3147c53e83e62b5e3df3d4cb603597f0b6/src/decision-control-admission.mjs) preserves baseline selection in OFF and SHADOW, with observations in SHADOW and gated CANARY. These are source definitions of target-native oracles, not a new run, authenticated world truth, neural retraining or measured cognitive benefit. A digest-bound local transition may be valid even when the underlying observation is false.

**Claim and counterclaim.** iKant adds explicit admission, provenance, refusal and revision mechanisms relative to the same unwrapped LLM without equivalent controls. This structural difference is not measured incremental utility, reliability, truthfulness or general cognitive superiority. A stronger conventional baseline may match or exceed it. CORA's contribution is inspectable engineering discipline, not autonomous programming, human learning or economic efficiency already demonstrated. An adverse module comparison or equivalent lower-cost implementation can defeat a necessity or benefit claim; preserve such counterevidence. The author's exploratory manuscript reports 42/72 versus 72/72 on constructed YAML cases (24 false negatives and six false positives) for the lexical classifier ([gold_effects.py](https://github.com/Luke883i/cora/blob/9faedcfc2fd7bfa1f735c0c169ce94cbf4de6a9f/src/cora/gold_effects.py)) versus a structured parser, and a 40/40 tie for full, ablated and elementary iKant arithmetic. These results are author-reported, not replicated here, and do not estimate general performance; the YAML endpoint is explicit write-permission classification, not actual effects or authorization. The classifier remains read-only. [iKant's same-model protocol](https://github.com/Luke883i/iKant-EDU/blob/0cb45f518cafa2d3901d8092757008d74600c268/docs/V6_SAME_LLM_COORDINATION.md) proposes a different, still-open experiment. The [claim ledger C03-C05/C10-C12](https://github.com/Luke883i/cora/blob/6e22d7d0f75829d4fceed442416cd2bf532f22b5/research/decision-ready-assurance/CLAIM_LEDGER.json) records the selected 16/16 decision tie and unmeasured human utility; the [seven-repository R5 study](https://github.com/Luke883i/cora/blob/6e22d7d0f75829d4fceed442416cd2bf532f22b5/research/decision-ready-assurance/aosp-r5/R5_SEMANTIC_SCIENCE.markdown) distinguishes 149 source references from executions. The [Claim Admissibility (PDF)](https://raw.githubusercontent.com/Luke883i/ROA/519a85bb15e8a964ce2f4d2cb6fdba44ab2382e7/%28IV%29%20Computational%20Semantics%20of%20Claim%20Admissibility.pdf) and [Epistemic Debt (PDF)](https://raw.githubusercontent.com/Luke883i/ROA/519a85bb15e8a964ce2f4d2cb6fdba44ab2382e7/%28V%29%20Epistemi%20Debt%20-%20The%20Accounting%20Layer%20of%20Computational%20Semantics.pdf) explain why warrant and authority are distinct; [Annex B: full bryophyte study (PDF)](https://raw.githubusercontent.com/Luke883i/ROA/519a85bb15e8a964ce2f4d2cb6fdba44ab2382e7/Reticular%20Local%20Abstraction%20RLA-CRC-ECNN/Annex%20B%20-%20RLA%20biological%20Case%20Bryophyte.pdf) and its [bryophyte simulator specification](https://github.com/Luke883i/ROA/blob/519a85bb15e8a964ce2f4d2cb6fdba44ab2382e7/Reticular%20Local%20Abstraction%20RLA-CRC-ECNN/ROA%20Bryophyte%20Epistemic%20Lab/ROA_Bryophyte_Epistemic_Lab_README.md) supply the analogous model-versus-world boundary: [equation 12 source text](https://github.com/Luke883i/ROA/blob/519a85bb15e8a964ce2f4d2cb6fdba44ab2382e7/Operation/corpus/text/annex-b-rla-biological-case-bryophyte.md) gives `0.6 + 0.4 P35 = 0.6` at zero surface water, not proof of 60% physiological activity. A [replayable HTML model](https://github.com/Luke883i/ROA/blob/519a85bb15e8a964ce2f4d2cb6fdba44ab2382e7/Reticular%20Local%20Abstraction%20RLA-CRC-ECNN/ROA%20Bryophyte%20Epistemic%20Lab/ROA_Bryophyte_Epistemic_Lab_v9.html) cannot settle that empirical question. Neither biology nor theory validates CORA. [ROA](https://github.com/Luke883i/ROA/blob/519a85bb15e8a964ce2f4d2cb6fdba44ab2382e7/README.md) frames informational sufficiency for later queries and revisions; [academics](https://github.com/Luke883i/academics/blob/672bb9502ae7ec3c9062c7b1510f1a07392a8c5b/README.md) owns the broader research trajectory. These systems do not require a shared runtime.

**High-leverage contexts** are regulated financial services (audit, model and ICT risk evidence), healthcare/pharmaceutical controlled-document changes, cybersecurity/critical-infrastructure change assurance, and procurement/professional compliance. The archived [ICTC UI/UX absorption contract](https://github.com/Luke883i/ictc/blob/e641526114a508e24f86e8554c027d8cd6bbe715/v3/uiux-656-absorption-contract.json) and [ICTC physical product-mutant driver](https://github.com/Luke883i/ictc/blob/e641526114a508e24f86e8554c027d8cd6bbe715/v3/release-readiness-e2-product-mutants.mjs) provide a concrete compliance/UX learning case: distinguishing documented obligations from observable behavior and physical negative tests; neither is an audit opinion or production witness. [iKant sector contracts](https://github.com/Luke883i/iKant-EDU/blob/0cb45f518cafa2d3901d8092757008d74600c268/docs/INDUSTRIAL_ASSURANCE.md) propose duplicate-attestation, withdrawn-guideline and missing-annex falsifiers, not approved field deployments. Evidence and authorization must remain sector-specific; no audit opinion, medical decision, certification, procurement award or production readiness is conferred by CORA or iKant.

## Exact Git and context workflow

Run `cora convergence-plan --goal G_R1_R4_COMPLETE` for source/external cuts. Run `cora dev-premerge TARGET --base BASE_SHA --head PR_SHA --contextual --intent "The scoped change and its acceptance criteria" --convergence-contract PROFILE --output /tmp/cora-context.json`; replay with `cora verify-contextual-gate /tmp/cora-context.json --repo TARGET --intent "The scoped change and its acceptance criteria" --convergence-contract PROFILE`. After integration, run `cora dev-postmerge TARGET --previous REAL_PREMERGE_MAIN --head ACTUAL_MERGE_MAIN --contextual --intent "The scoped change and its acceptance criteria" --convergence-contract PROFILE --output /tmp/post.json`. The legacy commands without `--contextual` remain unchanged. The contextual gate is DEBT_BLOCKED without an explicit change intent; replay requires the same intent. See [agent adoption](AGENT_ADOPTION.md) for the complete workflow.

### End-user value cut (local PoC planning)

The optional value-route flags are documented here rather than changing the frozen legacy `--help` output used by the 77-observation compatibility oracle.

For a target with a committed source baseline, `convergence-plan --value-contract`
uses the same AND kernel and committed-source ledger. The caller or coding agent
translates the user's intent into actor, observable journey, exclusions, a local
`TARGET_RUNTIME` PoC root, and a separate `EXTERNAL` enterprise root. Every node
has a declared scope, prerequisites, outcome, positive oracle, distinct falsifier,
rollback and committed owner paths (required for SOURCE leaves). A local PoC must
contain source and native leaves and cannot conceal an external prerequisite;
choose a smaller honest local PoC if external services are unavailable.

Example `contract.json` (replace the revision and owner path with actual committed
Git values; these oracles are proposals, not commands CORA executes):

```json
{
  "schema": "cora-value-cut/1",
  "revision": "REPLACE_WITH_EXACT_COMMIT_SHA",
  "intent": "Understand my change before asking for review",
  "actor": "Non-programmer with an authorized local agent",
  "journey": "Request a plan; observe its next necessary obligation and limits",
  "exclusions": "No merge, deployment or independent approval",
  "goal": "enterprise", "poc": "poc",
  "nodes": [
    {"id":"enterprise","scope":"EXTERNAL","depends_on":["poc","review"],"outcome":"Candidate reviewed","oracle":"Independent acceptance","falsifier":"Unreviewed candidate","rollback":"Withhold release","paths":[]},
    {"id":"review","scope":"EXTERNAL","depends_on":[],"outcome":"Human decision","oracle":"Reviewer readback","falsifier":"Self-approved review","rollback":"Withdraw request","paths":[]},
    {"id":"poc","scope":"TARGET_RUNTIME","depends_on":["source","native"],"outcome":"Usable plan","oracle":"Observe actual local journey","falsifier":"Missing required obligation","rollback":"Revert feature","paths":[]},
    {"id":"source","scope":"SOURCE","depends_on":[],"outcome":"Committed owner","oracle":"Read exact Git blob","falsifier":"Missing owner","rollback":"Restore owner","paths":["src/cora/reticulum.py"]},
    {"id":"native","scope":"TARGET_RUNTIME","depends_on":["source"],"outcome":"Planning behavior","oracle":"Run target-native positive test","falsifier":"Break dependency edge and reject","rollback":"Revert change","paths":[]}
  ]
}
```

```sh
cora convergence-plan --repo . --value-contract contract.json --output /tmp/value-plan.json
cora convergence-plan --repo . --value-contract contract.json --verify-value-plan /tmp/value-plan.json
```

A successful command computes or replays a **plan**, not a product PASS. The route
lists the necessary declared PoC prerequisites first and shared nodes once;
`goal_status` is `BLOCKED_EXTERNAL`, `poc_status` is `NOT_RUN`. Owner evidence
identifies committed regular bytes, not causal coverage; symlinks, LFS pointers,
Git links and unresolved bytes are rejected. The plan makes no global optimality,
automatic intent inference, actual test, authority or external acceptance claim.
Run target-owned tests separately and retain their real results with the exact
revision. Legacy convergence profiles and One-Run retain their original scope.


### Forensic value route: compare before changing code

The same `--value-contract` and `--verify-value-plan` accept `cora-value-cut/2`.
Wrap the complete preceding v1 contract as `value`. A coding agent translates the
end-user goal into explicit hard requirements; CORA does not infer a user's answer
from prose or authenticate a caller's claim. For example, with the preceding
`contract.json`, construct a comparison (choose real tracked paths on the target):

```sh
python - <<'PYTHON'
import json
from pathlib import Path
value = json.loads(Path('contract.json').read_text())
requirements = [{'id':'local', 'question':'Must private data stay local?', 'state':'REQUIRED'}]
alternatives = [
    {'id':'A', 'approach':'Reuse the existing local planner', 'effort':2,
     'effort_basis':'Illustrative estimate of two edits', 'change_paths':['src/cora/reticulum.py'],
     'claims':{'local':'SATISFIES'}, 'external':[]},
    {'id':'B', 'approach':'Adapt an external service', 'effort':1,
     'effort_basis':'Illustrative estimate of one edit', 'change_paths':['src/cora/cli.py'],
     'claims':{'local':'CONTRADICTS'}, 'external':[]},
]
Path('route.json').write_text(json.dumps({'schema':'cora-value-cut/2','value':value,
    'requirements':requirements,'priority':'REVIEW_SURFACE_FIRST','alternatives':alternatives}))
PYTHON
cora convergence-plan --repo . --value-contract route.json --output /tmp/route-plan.json
cora convergence-plan --repo . --value-contract route.json --verify-value-plan /tmp/route-plan.json
```

A requirement is `REQUIRED`, `OPTIONAL` or `UNDECIDED`; alternatives declare
`SATISFIES`, `CONTRADICTS` or `UNKNOWN` for every requirement. An undecided user
requirement yields one question; an unresolved competing claim, equal score,
missing analyzer or incomplete workflow scan prevents a preferred candidate.
A contradiction is not compensated by cheaper effort. An alternative may
explicitly declare independent `external` gates with `when` (`POC` or
`ENTERPRISE`), `outcome`, `oracle`, `falsifier` and `rollback`. A POC gate
blocks a local plan; enterprise gates remain independent AND leaves.

CORA reads the existing consumer hypergraph and declared product/software graph
on the exact Git commit, derives transitive candidate consumers and prerequisites,
and inserts a native `FORENSIC_REVIEW` obligation into the local PoC cut.
`REVIEW_SURFACE_FIRST` minimizes the number of distinct observed review paths,
then caller-estimated effort; `DECLARED_EFFORT_FIRST` reverses these criteria.
Both are explicit lexicographic comparisons of bounded alternatives, not measured
cost, risk, equivalent behavior or a global optimum. Dynamic/relative imports,
non-Python source, unknown external consumers and runtime causality remain open.
The preferred candidate is **for investigation only**; freeze and execute native
checks, test every affected contract and rollback on failure. No plan is an
execution permission; independent acceptance remains open.

### Value route inside the existing One-Run

Use the same original contract (v1 or v2), with its exact Git revision. The
existing process owner now consumes the value plan, returns one next action
and its named oracle/falsifier/rollback, and embeds the plan in the receipt.
A blocked source method prevents implementation advice; an undecided hard
requirement still produces the question. No native test or change is authorized
by this projection.

```sh
cora process-run . --one-run --process source --value-contract route.json --output /tmp/run.json --atlas-html /tmp/run.html
cora verify-process /tmp/run.json --repo . --one-run --value-contract route.json --atlas-html /tmp/run.html
```

The original caller contract is required at CLI and Python API replay, not reconstructed from
the potentially altered report. Supply it even if a report claims no value
route; removal of the requested route is rejected. Without the independently
retained contract, a newly rewritten report cannot establish the original
intent. Python callers pass `value_contract` to `verify_one` or `verify_integrated`
from their separately retained input, never from the receipt. The same opt-in
is accepted by `--profile comprehensive`, which retains
the route inside its existing baseline and evidence manifest. Comprehensive
still requires authentic, non-shallow Git history and all existing checks;
this extension does not promote source, local tests or external acceptance.
The optional flags are documented here without changing historical CLI-help
transcripts. Previous runs without a value contract retain their receipt shape.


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
