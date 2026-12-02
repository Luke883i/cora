# CORA continuous development — pre-merge, post-merge, agent constraints

**Document status:** CURRENT
**Current scope:** Premerge, postmerge and controlled agent-review operations.
**Operational use:** Pin original Git BASE/HEAD, run relevant checks and verify actual merge revision.
**Evidence:** Source policies, continuous.py receipts, separately executed CI and tests.
**Limits:** A source PASS does not enforce GitHub branch protection or human decisions.
**Applicable current DoD:** [change-governance](DOD_CONTINUOUS.md) specifies scoped obligations and open evidence; its existence is not proof that any gate passed.


**Status:** v1.experimental, evidence and review framework, **not** a coding assistant or a GitHub administrator. The supported package remains `cora-audit` with one CLI, `cora`. The source of truth is a Git commit; CI and review attestations require separately trusted GitHub controls.


## CORA self-governing portable development (source contract, P0)

Canonical [machine contract](../.cora/contracts/dod/self-governing-portable-development-v1.json) is a *declared program*, not a new engine, external release gate, owner registry or approval. It pins CORA main 23034955f84257839ad83468a58234dbf81c51dc and observed iKant_EDU source epoch; neither ZIP comment nor Git hash proves real target behavior.

**A0:** govern CORA's own complexity, transfer its method to heterogeneous repositories and demonstrate independently that engineering quality is noninferior while total human and maintained-assurance cost is lower than a strong coding-agent control.

**G0 = AND(G1..G8):** G1 true baseline; G2 one canonical reticulum/owner; G3 manifest-neutral portability; G4 typed consumer/retirement closure; G5 original native and physical counterfactual falsification; G6 semantic responsibility and net-cost reduction; G7 SHA-exact receipts plus independent host/reviewer authority; G8 preregistered causal outcome. Each intermediate requires four explicitly scoped local leaves, L01..L32. All begin OPEN.

**Executable P0 entrypoint:** from the CORA checkout run `cora convergence-plan --contract .cora/contracts/dod/self-governing-portable-development-v1.json --output /tmp/cora-p0.json`; replay with `python -c "import json; from pathlib import Path; from cora.continuous import verify_self_development_plan; print(verify_self_development_plan(Path('.'), json.loads(Path('/tmp/cora-p0.json').read_text())))"`. The already-documented `--contract` flag preserves the original 71-command CLI help bytes; this remains source-only with no release or reviewer authority.

**Phases:** P0 contract + finite mutants; P1 foreign target configuration; P2 typed consumer graph reusing current owners; P3 native A/B test-ID and physical worktree ddmin; P4 first approved net contraction; P5 independent real host/reviewer/rollback; P6 blinded randomized three-arm experiment (agent+roadmap, agent+method, agent+method+engine) on >=2 heterogeneous targets with >=12 matched tasks per target. A 20% human effort reduction is a hypothesis, never an established outcome.

**iKant Gold:** hypergraph AND, physical ddmin, ownership-preserving quotient, temporal source succession, generated/dynamic consumers, native test identity, value/byte/trace/effects ladder, contradictory retention-policy diagnosis, denial+zero-write, manifest-neutral target, CI/expt status separation and cost-sensitive active probe. Cherry-pick semantics and negative oracles, **not** JavaScript runtime code or iKant authority.

Run existing convergence-suite discovery: `python -m unittest discover -s tests -p 'test_pr20_*.py' -v`. P0 injects 10,000 deterministic *contract-model* faults, checks 100 valid metamorphic controls and performs zero target runtime mutations. Passing the campaign cannot close G0, attest human labor, authorize file retirement or replace provider review.

## Target-neutral portability: bounded P1 source contract

This is a *source-portability* operation, not proof of the external product, host,
reviewer, or human-cost benefit. An external target may have its own root layout:
CORA must not fabricate `cora.ontology.json` or `cora.artifact-roles.json`
in the target, add adapter manifests to bypass its own root policy, or treat a
missing manifest as a passing configured method.

**Global P1 = AND(P1-G1,P1-G2,P1-G3,P1-G4).** All four intermediate
obligations are non-compensatory and remain independent of P0's global
scientific/external G0:

| Intermediate gate | Local falsifiable obligations | Owner and original oracle |
| --- | --- | --- |
| P1-G1 committed-source identity | L1 same exact SHA for profile, owner and Git ledger; L2 no target root writes, untracked manifests ignored; L3 two heterogeneous original Git source fixtures | `git_snapshot`, `portable_assurance`, existing portable tests |
| P1-G2 honest method classification | L4 absent committed root manifest means `NOT_CONFIGURED`, not PASS; L5 present-but-invalid manifest stays `DEBT_BLOCKED`; L6 all eight process slots accounted for and Git-valid partial work retained | `process_suite`, `holistic`, original process and portable tests |
| P1-G3 replayable portability | L7 caller-owned **external** portable profile bound to the target source; L8 replay of original commit rejects tampered report, source and false authority; L9 JS and Python source do not run unless a separately authorized native probe is selected | `portable_assurance`, `verify_portable`, original Gold/JS tests |
| P1-G4 compatibility and governance | L10 CORA strict process default preserved; L11 original CLI command/help remains stable, source partial returns nonzero status while the receipt is still written; L12 host/reviewer/behavior and global release are always blocked absent independent evidence | existing CLI and original CI/independent checks |

For a foreign repository, create an **external** caller-owned portable target
profile with an exact Git revision and an existing source owner; then run:

```sh
cora process-run /path/to/target --one-run \
  --portable-profile /path/outside/target/target-profile.json \
  --output /path/outside/target/portable-receipt.json
cora verify-process /path/outside/target/portable-receipt.json \
  --repo /path/to/target --one-run \
  --portable-profile /path/outside/target/target-profile.json
```

On a target whose pinned source lacks both CORA manifests, `source_status` is
`SOURCE_PARTIAL_NOT_CONFIGURED`, with the two missing obligations listed by
name and the available Git/history source evidence retained. The source-run CLI
returns **2**, rather than a false success; the verifier can still replay the
exact receipt and must reject forged `PASS` fields. If the target commits a
malformed manifest, the corresponding configured method is `DEBT_BLOCKED`.
Legacy `run_suite` defaults to `strict`, preserving the original meaning of its
outputs. Nothing in this section grants permission to modify a foreign target.

**Minimized execution dependency:** once P1 is source-qualified, combine the
former P2 hypergraph and P3 original/native counterexamples as one iterative
causal-oracle workstream (not two new engines). Carry the former P4 semantic
contraction as a per-slice *net-cost and effect-preservation gate*. Carry P5
independent review/host authority as an orthogonal, never waived external gate.
Run P6's three-arm causal labor study only on independently qualified target
slices. This is a reduction of scheduling overhead, **not** of DoD obligations.

## P2 original-source consumer hypergraph: one graph, four gates

The optional `cora.graph.consumer_hypergraph(repo, revision, ontology_path=...)` projects
**typed source candidates** from the existing `graph_from_commit`, original workflow
rationalization source scan, and canonical `reticulum.assess_cut`. It does not add
a second graph engine, target parser, CLI command or target-root manifest. P1's
Git-committed non-root ontology is accepted; an unconfigured ontology blocks
Python coverage instead of being presented as a PASS.

**P2_G0 = AND(P2_G1, P2_G2, P2_G3, P2_G4), twelve local leaves:**

| Gate | Local DoD leaves | Source boundary and explicit falsifier |
| --- | --- | --- |
| G1: Git provenance | L_GIT, L_OWNERS, L_BOUNDS | Exact commit, per-consumer OIDs and bounded source file census; never target execution |
| G2: typed consumers | L_PYTHON, L_TEST, L_WORKFLOW | Original Python import candidates, test consumers, original partial YAML workflow scan |
| G3: incompleteness | L_GENERATED, L_DYNAMIC, L_HYPEREDGES | Producer not inferred; dynamic/non-Python consumers UNKNOWN; per-dependency AND candidates are not runtime closure |
| G4: external proof | L_REPLAY, L_EXTERNAL, L_REVIEW | Exact Git replay rejects forged receipts; external consumers and independent reviewer BLOCKED_EXTERNAL |

Source use via the original Python API (without adding CLI help flags):

```python
from pathlib import Path
from cora.graph import consumer_hypergraph, verify_consumer_hypergraph
report = consumer_hypergraph(Path('/target'), 'HEAD',
                             ontology_path='contracts/ontology.json')
assert verify_consumer_hypergraph(Path('/target'), report)
assert report['global_status'] == 'BLOCKED_EXTERNAL'
```

Every observed edge is a typed **source candidate**, not a proven runtime dependency.
`safe_to_delete` always remains false, even for a file with no incoming candidates.
Original workflow parsing is partial YAML; JavaScript source needs the separately
opt-in packaged Node parser and is conservatively UNKNOWN in this projection.

Native falsifiers include real Git commits and one physical import mutation,
untracked-worktree independence, a rehashed authority forgery, 10,000 deterministic
**finite receipt-model** corruptions, a non-root ontology and an independent
original CORA checkout source replay in CI. The 10,000 count does not denote
10,000 physical or runtime source mutations.

**Next unit:** unify P3/P4 native base/candidate counterfactual, deletion effect
and net responsibility/assurance cost in one iteration; preserve P5 independent
host/reviewer controls and P6 prospective blinded human-cost experiment.

## P3 native counterfactuals: original-runner oracle, effects and 1-minimal witnesses

P3 is **Controfattuali nativi**; target-neutral portability was P1. The first
P3 implementation extends the existing `tools/verify_operational_equivalence.py`
without changing its original closed 77-case CLI behavior, adding a second
runner, modifying the target root, or silently executing untrusted targets.

**Canonical-contract alignment (not an invented new source of authority).**
The twelve P3 diagnostic leaves below refine, but do **not replace**, the
five P3 leaves in committed
`.cora/contracts/dod/self-governing-portable-development-v1.json`:

| Canonical leaf and original owner | Current source observation | Admission |
| --- | --- | --- |
| L18 – `src/cora/ci_repro.py`: same-identity test comparison | Original Git test OIDs checked by the existing operational-equivalence owner on synthetic Python targets | OPEN: no provider-independent cross-target attestation |
| L19 – `src/cora/native_gold.py`: isolated physical ddmin | Native fixture clones, un-memoized repeat probes, one physical 1-minimal counterexample | OPEN: canonical Gold owner and external target execution remain unqualified |
| L20 – `src/cora/independent_qualification.py`: denied effects and zero-write | Neither source-level refutation nor local fixture proves authenticated host denial | BLOCKED_EXTERNAL |
| L25 – `src/cora/one_run.py`: exact-SHA replay | The receipt replay verifies reported Git test blobs; not an independently issued One-Run runtime receipt | OPEN / source only |
| L26 – `src/cora/ci_repro.py`: distinguish CI from experiment | Native fixture FAIL stays FAIL even with green CI; machine AND never promotes external approval | OPEN: required exact HEAD CI and independent acceptance separate |

Each canonical status remains governed by the original contract and owner.
Neither a new P3 diagnostic label nor `PASS_SCOPED_FINITE_NATIVE` changes
the foundational P3 leaf state or the P0 global release decision.
**Global P3 = AND(G1,G2,G3,G4), with twelve noncompensatory local DoDs:**

| Gate | Local DoDs | Native falsifier or independent requirement |
| --- | --- | --- |
| G1 – original identity | L1 exact distinct ancestor commits; L2 identical Git blob of each test oracle; L3 enumerated, unique test identity and denominator | Missing/changed oracle yields UNKNOWN, never equivalence |
| G2 – native behavioral observation | L4 exit/stdout/stderr equality; L5 persisted-effect comparison and negative input; L6 missing native observations classified UNKNOWN | Equal stdout but different persisted receipt is FAIL; missing effect UNKNOWN |
| G3 – physical source causality | L7 at least one committed real source mutation; L8 same native probe twice per subset; L9 a 1-minimal failing subset with total probe budget | ddmin must retain one real fault and discard a harmless edit; flakiness/budget UNKNOWN |
| G4 – admissibility and recovery | L10 independently replayed original Git/observation receipts; L11 provider/reviewer authentication; L12 actual rollback and broader runtime effects | Local replay is not producer authentication; external leaves remain BLOCKED_EXTERNAL |

`native_counterfactual(repo, base, head, tests, baseline, candidate)` performs
read-only source-identity checks and classifies **caller-supplied** observations:
`FAIL_OBSERVED`, `UNKNOWN_INCOMPLETE`, or `PASS_SCOPED_FINITE_NATIVE`.
Each observation explicitly includes exit code, stdout, stderr and a nonempty
map of observed persisted-effect bytes. A changed original test, missing
observation, missing effect or failed baseline is UNKNOWN. A native difference
in a registered, stable test is FAIL. An observed finite PASS does not imply
absence of dynamic consumers, unregistered inputs or unobserved side effects.

`verify_native_counterfactual` recomputes the report from the actual Git
test blobs and the supplied observations, rejecting report-only forgeries
even when the attacker recomputes the digest. It does not authenticate the
operator or prove that those observations were really executed.

`minimize_native_failure` accepts an explicitly operator-governed native
probe returning PASS/FAIL/UNKNOWN for each subset of physical mutations.
It invokes each subset twice, seeks a 1-minimal failure, checks removals
including the empty set, and never promotes flaky, unobserved or
budget-exhausted tests into proof. ddmin returns **local 1-minimality** only;
not a universally minimal cause, a deployment guarantee or safe deletion.

`native_counterfactual_cut(native_receipt, ddmin_receipt)` now materializes
these exact four intermediate gates and twelve leaves using the original
`reticulum.assess_cut`. The reticular digest stays intact in a separate
`cora-p3-native-cut/1` envelope. Incomplete observations remain BLOCKED,
observed native regressions propagate REFUTED through every affected gate,
and independent reviewer/rollback remain BLOCKED_EXTERNAL. Source-change
labels supplied to ddmin never, by themselves, authenticate physical Git
provenance; L7 stays blocked until that linkage can be independently checked.
**Executed fixtures:** two real Git source revisions, unchanged original test
blob, a harmless source comment plus an independently failing behavioral
change, persisted receipt divergence with identical stdout/exit, source
mutation and oracle-identity drift, forged/rehashed outcome and missing
observations. These are executed *synthetic target* tests, not a production
runtime run on iKant_EDU or an independently signed provider receipt.

**Roadmap, minimized without waiving any leaf:** P3 and P4 share one
iterated native-counterfactual / responsibility-removal workstream.
Every P4 proposed removal must separately conserve consumer behavior
and persistent effects and show a net decrease in owner and assurance
cost; P5 independent authority and rollback remain distinct; P6 then
pre-registers A/B/C human-cost measures. Product authorization remains NONE.

## P4 first net source-owner contraction — original Git evidence and non-promotion

P4 is not complete merely because a smaller module or a green workflow exists.
The first candidate removes the private Git executor from `continuous.py`,
then retires the policy-read subprocess and finally the independent ancestry
process runner, preserving the ancestry truth table against Git merge-base.
`git_snapshot.git` remains the sole bounded Git stdout/readback owner for
those paths, with explicit 45-second limits and fail-closed output budgets. This is a **source-owner** contraction, not
proof that dynamic consumers or human maintenance costs disappeared.

**P4 scoped AND, no weighted compensation:** G1 exact original Git epochs,
immutable P3/P4 history and committed blob readback; G2 physically reduced
runtime source bytes **and** independently maintained executor responsibilities;
G3 equal native policy receipts, same denied unauthorized agent action and
physical persisted-effect mutant detected with unchanged process outputs;
G4 unchanged CLI, committed test-oracle identities, negative-case controls and
replay on the original Git repository, not a synthetic ZIP ancestry. Each gate
is necessary. Run existing lifecycle, engineering-closure and operational-
equivalence test owners, plus repository contracts and exact-HEAD Actions;
a locally re-created Git history is preflight only. A rehashed receipt is not
evidence-producer authentication.

**Measured source epochs:** P3 original two-owner Python source 35,508 bytes;
first P4 merged source 35,425 bytes (−83); subsequent bounded-policy source
35,334 bytes (−91 further); ancestry-hardened source 35,279 bytes (−55
further, −229 cumulatively). These figures exclude tests, docs and
other repository costs, which must be reported separately. No improvement in
human work, comprehensive maintenance or total PR size follows from these
source counts alone; the maintained-assurance cost remains unmeasured.

**Promotion boundary:** This establishes a *candidate* P4 source-scoped
contraction, not a self-approved P4 global result. Canonical L21–L23 require
source and native observations; L24 requires independent human/maintenance-cost
qualification and is **BLOCKED_EXTERNAL** without it. Independent reviewer,
protected host checks, operational rollback (P5) and causal tri-arm benefit
(P6) remain distinct. `authority=NONE`, `PRODUCT_GO=false` and `G0=HOLD`
regardless of local PASS or passing CI. Human approval and real external
consumer evidence cannot be fabricated from code or Git digests.

<a id="current-change-range-discipline-pr59"></a>
## Current change-range discipline

Record explicit original-Git BASE and HEAD for a multi-commit change, then run the **existing** `process-run --change-base BASE_SHA --one-run --profile comprehensive` and replay the receipt. Do not infer complete PR coverage from a single-commit diff; a supplied base is not authenticated GitHub metadata. Review obligations are path-triggered hypotheses and may require semantic/editorial evaluation, runtime oracles and human decisions. Historical v1 receipts stay source-bounded; no execution or release approval is implicit.

## Operating model

1. **Plan and change:** Human product/technical owners define desired behavior and blast radius. A coding agent may propose a patch but must read [AGENTS.md](../AGENTS.md) and may not approve it.
2. **Pre-merge:** `cora dev-premerge REPO --base BASE --head HEAD` inspects committed Git changes and the continuous policy read **from BASE**. It classifies review paths conservatively and issues an immutable, re-playable receipt. Even `OBSERVED_REVIEW_REQUIRED` **does not mean approved**. Bootstrap without a policy in BASE remains `BOOTSTRAP_REVIEW_REQUIRED`.
3. **Independent checks:** Run repository tests, security tools, self-audits, and CORA `process-run --process full` as separate checks with source SHA; human reviewers inspect results and deployment/data-retention obligations. Workflow files in an untrusted PR cannot themselves confer independence. An actual admin must configure mandatory branch rules/reviews and trusted checks outside PR-controlled code.
4. **Post-merge:** `cora dev-postmerge REPO --previous PREVIOUS --head HEAD --with-debt` records ancestry, changed paths, trusted-policy status and a source-bound change in **debt signals**. The delta is not an assertion that a defect was introduced, fixed, or that runtime is healthy. Deploy/runtime rollback, incident response, SLOs and telemetry require separately authenticated systems.
5. **Continuous improvement:** Track unresolved source, build, security, governance, data and runtime evidence, run periodic trend reviews, record remediation owners and verify after closure. Recalibrate thresholds from independent outcomes, not model fixture counts.

### Commands

```bash
cora dev-premerge . --base HEAD~1 --head HEAD --output /tmp/premerge.json
cora verify-dev-gate /tmp/premerge.json --repo .
cora dev-postmerge . --previous HEAD~1 --head HEAD --with-debt --output /tmp/postmerge.json
cora verify-dev-gate /tmp/postmerge.json --repo .
cora agent-check /tmp/agent-proposal.json --repo . --output /tmp/agent-review.json
cora stress-continuous --seed 883 --cases 1000000
```

Save receipts **outside** the target working tree. `--strict` on pre/post commands emits exit code 2 for **every outstanding blocker** (including bootstrap and high-risk paths needing independent review), not just a blocked status label; it **never upgrades** a report to authorized. This PR introduces the policy for the first time, so its own BASE does not contain it and the bootstrap cannot be declared independently approved.

### Agent proposal contract

`cora-agent-proposal/1` example (use actual Git SHAs and exact old/new changed-path set):

```json
{
  "schema": "cora-agent-proposal/1",
  "agent_id": "ikant-code-agent-identifier",
  "base_commit": "<BASE_SHA>",
  "head_commit": "<HEAD_SHA>",
  "intent": "Explain the smallest expected functional change",
  "changed_paths": ["src/cora/module.py"],
  "test_claims": ["UNVERIFIED: python -m unittest ..."],
  "unknowns": ["external consumers and runtime behavior"],
  "authorized_action": "NONE"
}
```

No direct GitHub identity authentication, independent reviewer proof, test execution attestation, production deploy evidence or signed SLSA provenance is implemented by `agent-check`. Test statements remain *agent assertions* even if a referenced source path exists. **An AI must never self-attest that an independent reviewer approved.**

## Normative crosswalk (inspiration, not certification)

- **NIST SSDF SP 800-218**: PO (prepare), PS (protect), PW (secure implementation), RV (response/learning): map to explicit human ownership, immutable evidence, tests/review, post-merge follow-up.
- **OpenSSF OSPS Baseline v2026.08.28**: branch/protected change/review controls; local workflow checks are insufficient to claim enforcement.
- **SLSA 1.2 Source and Build Tracks**: source provenance/authorized revisions distinct from build attestation; CORA only stores Git-bound local receipts, not signed SLSA source/build attestations.
- **DORA**: trend observability and post-deployment quality metrics; CORA does not infer change failure rate, lead time or deployment frequency from commit history alone.
- **GitHub Actions security**: use read-only `pull_request` workflows; **never** run untrusted PR code under `pull_request_target` with privileged secrets.

Official references: https://csrc.nist.gov/pubs/sp/800/218/final · https://baseline.openssf.org/ · https://slsa.dev/spec/v1.2/ · https://dora.dev/ · https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target

## Full-surface assessment lenses — source, execution and independent acceptance

The twenty lenses below are **ten established engineering practices (S01–S10) and ten frontier-style falsification lenses (F01–F10)**. They are review perspectives using existing CORA owners, **not twenty implemented engines, compliance attestations, or twenty independent product tests**. Each lens must preserve an exact Git revision, discriminate source observation from actual execution, and leave absent evidence `NOT_RUN` or `BLOCKED_EXTERNAL` rather than assigning a synthetic pass.

| Lens | Existing owner and discriminating falsifier | What remains outside its source evidence |
| --- | --- | --- |
| S01 Git object provenance | `git_snapshot.py` / `evidence.py`: wrong object, symlink, LFS pointer or worktree-only change | Runtime and actor authenticity |
| S02 Build and package reproducibility | `build_candidate.py` / `release_verify.py`: changed wheel/sdist bytes | Trusted build environment and publishing |
| S03 CLI contract testing | `cli.py` / `verify_capability_atlas.py`: parser/dispatch/implementation drift; 71 installed `--help` smoke | Actual behavior of every command |
| S04 Static compilation and input grammar | Exact-tree Python compilation and strict JSON readback: invalid syntax, duplicate or nonfinite JSON | Runtime semantics, alternative parsers |
| S05 Regression/CI | Existing original-Git unittest and matrix workflow: fail tests on exact HEAD | Independent target acceptance and flakiness bounds |
| S06 OpenSSF OSPS controls | `workflow_rationalization.py`: unsafe workflow or missing owned check | Effective protected branches and reviewer identities |
| S07 NIST SSDF secure SDLC | `continuous.py`: missing change intent, testing or accountable owner | Organization-wide secure-development operation |
| S08 SLSA Source/Build Tracks | `docs/RELEASE.md` and CI candidate receipts: forged source/build claim | Trusted signed provenance and source VSA |
| S09 OWASP ASVS-style negative controls | Target-owned authentication/authorization input cases and behavioral oracles | Web-service or application assessment not executed here |
| S10 ISO/IEC 25010 quality lenses | `independent_qualification.py`: measurable reliability/usability/cost criteria | Real user, workload and operating-environment measurements |
| F01 Physical mutation | `gold_mutations.py` and committed Git fixture tests: a deliberate source fault must be detected | Unsampled code paths |
| F02 Metamorphic invariants | `tests/test_cli_capability_atlas.py`: unchanged committed source with dirty worktree yields same ledger | Actual product correctness |
| F03 Differential source oracle | `independent_git_oracle.py`: independent Git readback disagrees with receipt | Runtime target equivalence |
| F04 Non-compensatory reticular DoD | `reticulum.py`: remove one required edge and global eligibility must fail | External evidence is not synthesized |
| F05 Model-based fault combinations | `*_stress.py`: prespecified masks and independently computed expected decisions | Open-world fault prevalence |
| F06 Semantic saturation falsification | Bounded model suites: novelty tail and incomplete scenario family | Universal semantic coverage |
| F07 Temporal/causal change invalidation | `practice_contract.py` / `genealogy.py`: change BASE or delete an upstream owner | Unknown dynamic and third-party consumers |
| F08 Cross-language consumer investigation | `portable_js_imports.mjs` / Python graph: dynamic import or parser error remains unknown | Browser/network runtime, all language grammars |
| F09 Opt-in native execution | `native_gold.py`: missing oracle, changed commit, invalid local runtime receipt | Trusted sandbox/runner identity |
| F10 Paired independent qualification | `independent_qualification.py`: identical reviewer/self-report cannot satisfy external cut | Real separate operator, maintained target and measured benefit |

**Measured source denominators must be dynamic:** all tracked Git files and their original blobs, every Python/JSON/Markdown/workflow/ESM surface, all declared CLI commands, and the existing test/source witnesses. `--help` is parser/bootstrap evidence only. A full `process-run` means the selected safe read-only source methods, never universal target-runtime coverage. GitHub Actions check-runs and optional Node/target probes are separately attributable to the **exact run SHA**, not to a static claim in this document.

**Backward acceptance:** source eligibility requires a complete pinned inventory, source parsing, 71/71 CLI bootstrap checks, positive Git source→replay probes, rejected negative mutations and final-HEAD CI. A product/release assertion additionally requires maintained-target behavioral oracles, a non-author reviewer, effective host controls, trusted supply-chain evidence and suitable user acceptance. All are AND obligations; the static atlas never grants release authority.

## Trust boundary and known debt

The policy and code live in the same repository that an agent can edit. Until protected GitHub branch rules, independent reviewer permissions and required trusted checks are configured by an administrator, **CORA cannot guarantee** a user or agent cannot bypass them. A GitHub ruleset readback returning 403, or unavailable for any reason, means **HOST_UNVERIFIED**, not proof that branch protection is enabled or absent. A new installation or changed host policy requires separate human administrative acceptance; neither an older review nor a green Git-source test establishes current enforcement.

Post-merge without real CI/deployment telemetry is not an end-to-end operational health gate. Any result that says `OBSERVED_REVIEW_REQUIRED` is an audit signal, not a merge authorization. No automated deletion, code rewrite, release or deployment is performed by these new tools.

### Review artifact retention

The PR workflow uploads only JSON review receipts and deterministic model reports for **14 days**; the post-merge job uploads its JSON drift receipt for **30 days**. These are expiring review artefacts, not authoritative durable records, signatures, SLSA attestations or a replacement for an approved record system. Output paths and CI artifacts can still disclose repository metadata, so use repository-appropriate access controls. The workflow never includes source files in these uploads.

<a id="current-pr-20-opt-in-contextual-workflow"></a>
## Contextual source gate and declared intent

When the target has its own committed ontology and a trusted BASE-committed `.cora/continuous-policy.json`, pass a bounded `--intent` to `cora dev-premerge TARGET --base BASE --head HEAD --contextual --intent "Specific change with acceptance tests" --convergence-contract PATH --output REPORT`. Verify with `cora verify-contextual-gate REPORT --repo TARGET --intent "Specific change with acceptance tests" --convergence-contract PATH`. Run the equivalent `dev-postmerge --contextual` against the **actual merged** revision, not the former PR SHA. The legacy gate remains available without `--contextual`.

Source candidates and witness invalidations are not authenticated consumer, host or runtime observations. Missing intent yields DEBT_BLOCKED, even if deterministic local source checks can otherwise run. See [agent adoption](AGENT_ADOPTION.md) and [convergent assurance](CONVERGENT_ASSURANCE.md).

## Current supporting operations (original owners, no parallel runner)

The following operations supplement the primary `process-run` / `verify-process` review path. They do not retire checks, execute unknown target code without consent, or certify enterprise readiness.

| Goal | Original command / source | Boundary |
| --- | --- | --- |
| Inspect workflow consumers | `cora workflow-audit . --revision HEAD --output /tmp/workflows.json` then `cora verify-workflows /tmp/workflows.json --repo .` | A duplicate-looking workflow is not safe to delete; callers and actual hosted enforcement must be reviewed. |
| Correlate method/agent hypotheses | `cora method-synthesize . --revision HEAD --output /tmp/cora-case.json` and `cora verify-method-synthesis /tmp/cora-case.json --repo .` | Typed observations remain separate from unauthenticated AI hypotheses and target runtime. |
| Diagnose repeatability | `python -m cora.ci_repro --repo . --sha "$(git rev-parse HEAD)" --repetitions 3 --output /tmp/cora-ci-repro.json` | All actual failures and timeouts count; a green repeat cannot prove root cause or eliminate flakiness. |
| Execute One-Run | `cora process-run . --revision HEAD --process full --one-run --profile comprehensive --output /tmp/one.json` | The 71-command atlas is a catalog; at most eight safe methods run, without automatic target tests or release authority. |

**Scope and iteration:** preserve original Git/test witnesses for every method, negative mutant, and new feature; record exact BASE/HEAD, actual execution or `NOT_RUN`, blockers and postmerge rechecks. The [method atlas](../.cora/contracts/profiles/method-atlas.json), [workflow DoD](../.cora/contracts/dod/workflow-dod.json) and [postmerge DoD](../.cora/contracts/dod/postmerge-repro-dod.json) retain formal owners. Earlier development events remain in the [changelog](../CHANGELOG.md) and original Git. They are not alternate instructions or proof of independent hosting.

<a id="level-contract-to-product-development-with-bounded-continuation-pr47-candidate"></a>
## LEVEL: contract-to-product development with bounded continuation

**One promise:** convert an expressive human goal into successive, testable software
changes while preserving provenance, negative controls and an honest stopping
decision. **CORA is the local assurance/control protocol, not an autonomous
software writer, build authority or independent reviewer.** A human-authorized
coding agent and Git/build/test tools make the actual source changes and PRs.

### The minimum evidence graph, derived backward

Start at the observable goal, then ask *what evidence must exist before this
goal may be accepted?* Write prerequisites as an AND-DAG, never as a checklist
whose sum or score can compensate for a missing obligation.

| Node | Acceptance condition / evidence | Class | When absent |
| --- | --- | --- | --- |
| L0 | Expressive versioned human contract: actors, behavior, data, UX, exclusions, permitted effects, expected negative tests | SOURCE + human intent declaration | Stop for a specific missing choice |
| L1 | Existing owners/consumers and protected originals reconstructed on exact BASE and HEAD; unknown dependencies remain UNKNOWN | SOURCE | Block unsafe deletion or parallel owner |
| L2 | Dependency-ordered, atomic acceptance conditions and falsification oracles; all required children are non-compensatory | SOURCE | Next unresolved leaf is the next candidate |
| L3 | Bounded, reversible vertical slice: code + test + docs in the authorized target; Git blob/tree/commit provenance | SOURCE | Do not promote a design to executed software |
| L4 | Predeclared positive and negative tests with observed outcomes: distinguish real source mutants from finite-model perturbations | SOURCE for report; EXTERNAL for independent behavior | Surviving or not-run tests block acceptance |
| L5 | Seeded finite scenario coverage, independent reference rule, normalized-failure novelty plateau under a declared budget | FINITE_MODEL | A zero-novelty tail proves only the declared model window |
| L6 | Each explicitly executed One-Run has a portable append-only logical ZIP round, unresolved gap, next action and replay receipt | SOURCE | No invisible background work or invented round |
| L7 | Final PR source HEAD, test commands, dependencies, environment and CI outcomes attributable to one immutable revision; reverify postmerge SHA | SOURCE + external CI/host | A new commit invalidates prior final-HEAD conclusions |
| L8 | A new user can actually play and finish LEVEL's game; UX and accessibility tested on target browser | EXTERNAL | Product remains unqualified regardless of source scores |
| L9 | Independent reviewer, authority, licensing, protected branch rules, rollback and release decision | EXTERNAL | Never self-authorize merge or deployment |

**Global acceptance = L0 AND L1 AND L2 AND L3 AND L4 AND L5 AND L6 AND
L7 AND L8 AND L9.** The graph itself is a **declared contract**, not a
measurement that all ten nodes are closed. It remains source-qualified or
\`BLOCKED_EXTERNAL\` while target, reviewer or host witnesses are absent.
The same obligations apply whether the target is a platform, a web game
or a documentation-only PR; inapplicable requirements require a human
decision and recorded justification, not silent deletion.

### Adaptive continuation, not an invented number N

The **existing** \`cora process-run --one-run --profile comprehensive
--chat-step ... --chat-bundle ...\` creates one verified-by-source-replay
portable ZIP round per explicit invocation. The additional *continuation*
projection of \`verify_chat_bundle\` reuses the existing \`ordered_cut\` and
\`assess_cut\` logic. It returns the first unresolved DoD, linked next
falsifiers, actual iteration count and a conservative next-step decision.
The ZIP schema and prior rounds are **unchanged**; the additional field
is a read-only projection, not a new agent, daemon, authority or
automatic Git operation.

| Observed bounded condition | Suggested decision | Important non-inference |
| --- | --- | --- |
| First unresolved EXTERNAL prerequisite | \`REQUEST_EXTERNAL_WITNESS\` | A caller cannot certify independence |
| New exact source revision | \`REVALIDATE_CHANGED_SOURCE\` | New Git SHA alone is not test proof |
| Contract/goal changed after a round | \`REVIEW_CHANGED_CONTRACT\` | Renaming requirements cannot launder closure |
| Three matching semantic evidence snapshots despite changed roadmap wording | \`REPLAN_STALLED_REPORTS\` | Rewording, DONE_REPORTED or a synthetic count is not progress |
| No unresolved leaf in a source-only model | \`REQUEST_INDEPENDENT_ACCEPTANCE\` | Not an enterprise/product PASS |
| An unblocked SOURCE leaf with a linked falsifier | \`PROPOSE_NEXT_SCOPED_STEP\` | Proposal is not execution permission |
| Portability bound (128 rounds) reached | \`PAUSE_CAPACITY_AND_REBASE\` | Exhaustion is not convergence |

The assistant's dynamic N is therefore the **eventual number of actually
executed rounds**, not an oracle that predicts how many future turns are
needed. No source-only heuristic can prove that the next round will work.
Do not convert any decision above into an automatic privileged action.
A new human authorization may be required at a phase edge. Keep archive
ZIPs outside the repository and retain prior manifest digests separately
if tamper-detection across untrusted transfers matters.

**Anti-entropy check:** prefer a single existing owner, existing
execution and reporting mechanisms, one portable ledger and one source
of truth for each policy. Do not build a second task orchestrator, error
bus, claims registry, source census or fake reviewer. Record unchanged
SHA, unchanged DoD and unchanged attributable evidence across three
rounds as a *replanning signal*. A pure textual paraphrase does not
create engineering progress; neither does increasing the mutation
counter without enlarging the declared fault coverage.

### Concrete three-repository method transfer (not shared runtime)

- **CORA:** \`src/cora/reticulum.py\` supplies topological AND assessment;
  \`src/cora/chat_bundle.py\` supplies strict receipt and ZIP verification;
  \`src/cora/cli.py\` owns the existing One-Run and replay path.
- **ICTC:** \`docs/PROCEDURE_INTENT_CONVERGENCE_DOD_2026-08-18.md\` uses
  seven non-collapsible process models and owner-aware negative
  requirements. Its \`v3/saturation.mjs\` explicitly *assigns* novelty
  from 12 declared primitives among 136 fixed scenarios. Its
  \`v3/release-readiness-e2-product-mutants.mjs\` instead changes real
  code in a disposable clone and runs an E2 gate. These are distinct
  levels of evidence; nothing here certifies ICTC runtime as a whole.
- **iKant_EDU:** \`docs/CORA_PR_A_BACKLOG.md\` keeps unknown dynamic or
  external consumers UNKNOWN while deriving a read-only review
  backlog. M3 original Git commit \`34750a2b2f192758b26919235922c4002ff040c0\`
  restored the byte-identical protected workflow and moved Git
  index/TREE/worktree source readback into
  \`scripts/project-review-callsites.mjs\`. Its
  \`governance/changes/m3-source-closure-20261108.json\` retains
  \`required_checks_verified=false\` and \`human_signoffs=0\`.
  **Protected owner/workflow invariants outrank a convenient new CI job.**

The **minimum interoperable interface** is an expressive A0 goal, an
immutable target BASE/HEAD, declared owners, a dependency-ordered
acceptance graph, named negative oracles, source/behavior distinction,
open gaps, a portable round reference, and separately governed
postmerge/release decisions. It does **not** require installing CORA
in ICTC or iKant_EDU, nor does it grant CORA the original products'
authority. A cross-repository method contract is not a shared
product/runtime contract.

### LEVEL demonstration: Local Evidence, Verifiable Engineering Lifecycle

A *proposed* new repository (not yet created or executed) will contain
the original 2D platform game **NILO — La Fabbrica delle Ore**.
One natural-language contract names story, characters, six levels,
three bosses, game-state transitions, checkpoint persistence,
accessibility and asset licenses. The first functional slice is not
six levels of untested code: it is one playable section with input,
camera, collision, checkpoint, HUD and a real browser replay test.
Then each later slice carries its own source SHA, positive and negative
tests, closed and open obligations, and rollback path.

**What would impress an external CTO:** run the game, select a visible
checkpoint behavior, inspect the actual test receipt, follow it to
the specific acceptance requirement and original intent, and return
to the exact source commit. Require the same proof chain for a mutant
that intentionally breaks persistence. A screenshot or a 10M finite
mask counter alone cannot deliver that outcome.

### Enterprise-candidate engineering controls: crosswalk, not certification

| Engineering goal | Concrete CORA/source surface | Gate not automatically satisfied |
| --- | --- | --- |
| Controlled software development; NIST SSDF SP 800-218 v1.1 PO/PS/PW/RV | Agent intent and scope, pinned Git artifacts, premerge guard, negative tests and postmerge source audit | Organization-wide secure SDLC, credential isolation, actual vulnerability response |
| Web-application security; OWASP ASVS v5.0.0 | Negative access/authorization and input cases can be declared and traced for a target | Actual security test of the game's HTTP/web surface; no claim of ASVS conformity |
| Build provenance; SLSA v1.2 | Pinned Git SHA, explicit build/test receipts and replay boundaries | Authenticated provenance, ephemeral isolation and independent trusted builder |
| Quality characteristics; ISO/IEC 25010:2023 | Explicit performance, usability, reliability, compatibility and accessibility requirements in product DoD | Observed behavior with real users/devices; no ISO certification |

Official normative references: [NIST SSDF](https://csrc.nist.gov/pubs/sp/800/218/final),
[OWASP ASVS](https://asvs.owasp.org/),
[SLSA build requirements](https://slsa.dev/spec/v1.2/build-requirements),
[ISO/IEC 25010](https://www.iso.org/standard/78176.html).
All mappings are **engineering analogies/requirements inspirations**,
not scope-specific conformity assessments.

### Minimal local falsification and qualification

The paired unit tests in \`tests/test_chat_bundle_portability.py\` reject
false progress from reworded plans, fabricated independent
acceptance, changed policy/goal, changed exact source revision and
self-reported evidence. The original ZIP duplicate/path/size/hash
tests remain in force. \`tools/verify_documentation.py\` continues
to bind reader-facing claims to source. Before promoting the PR,
require its final-HEAD CI and real source replay, not merely an
assistant-generated PASS. Original host/workflow protections remain
unaltered. Independent gameplay, accessibility, reviewers and
license review remain \`BLOCKED_EXTERNAL\`.


## Example contract and evidence ladder — portable corrective-action app

**Hypothetical design example (not a shipped product),
not an executed build.** The user asks for a local corrective-action
tracker where reporters create actions, owners implement them, and only
reviewers may verify closure. Progress must survive restart; concurrent
edits must not silently overwrite state; external effects require consent.

Minimum expressive contract: a local browser UI and JSON API;
authenticated reporter/owner/reviewer roles; SQLite with versioned schema migrations; record `{id, title, owner, status, evidence_ref, revision}`;
workflow `OPEN → IN_PROGRESS → VERIFIED`; optimistic concurrency and
persistent readback; no cloud or deployment; test, usage guide and rollback
included in a PR. An essential unknown is a blocking question, not
permission to guess.

**Backward engineering:** verify-only-by-reviewer → deny an unauthorized
transition → persist/reload state → reject stale versions → test restart →
inspect role permissions → require actual test receipts on the final PR
HEAD and independent reviewer decision. Each leaf is mandatory and
noncompensatory; a graph or a green simulation does not close it.

**Source/materialization:** the authorized coding agent writes app,
migrations, tests and docs → Git records exact blob bytes, directory
tree, commit and proposed PR → CI and target tests run on the same
candidate SHA → physical source mutants challenge permission/persistence
oracles → PR documents actual receipts, survivors, gaps and rollback.
New commits invalidate prior final-HEAD test conclusions; merged main
requires its own reinspection. SHA equality never authenticates a test
host or human.

**Portable round:** an explicitly executed
`cora process-run --one-run --chat-step ... --chat-bundle ...`
adds source-scoped ZIP lineage. The read-only continuation projection
suggests REVALIDATE_CHANGED_SOURCE, REVIEW_CHANGED_CONTRACT or
REPLAN_STALLED_REPORTS when three consecutive source/evidence
snapshots are unchanged. This is a replanning signal, not a universal
semantic convergence theorem, autonomous execution or a product PASS.


<a id="cross-repository-sourceevidence-convergence-pr50--candidate"></a>
## Cross-repository source and evidence convergence

**Abstract goal:** on two independently owned maintained codebases, an engineer
must be able to reconstruct intent -> accountable owner -> bounded source change
-> falsifier -> observed outcome -> unresolved blocker -> decision, from exact
Git objects, with *less combined work* than a controlled alternative. This is
a product hypothesis, not an established efficiency or usability result.

The canonical machine-readable reticulum is
[\`crossrepo-convergence-dod.json\`](../.cora/contracts/dod/crossrepo-convergence-dod.json):
18 typed local obligations, five intermediate AND cuts and two globals.
\`G_SOURCE_CANDIDATE = I_S0 AND I_S1 AND I_S2 AND I_S3\`;
\`G_GOVERNED_PORTABILITY = G_SOURCE_CANDIDATE AND I_S4\`.
The \`I_S2\` and \`I_S3\` cuts include external obligations, so all-source CI
cannot silently declare \`G_SOURCE_CANDIDATE\` accepted. The current
target-repository/source-method observations remain independent of user or
provider validity; the source reticulum and an acceptance receipt are
different types of artifact.

| Cut | Minimal observable obligation | Metric / falsifier |
| --- | --- | --- |
| S0, CI repair | Existing source and claims tests recognize current README and preserve negative mutants | Original exact-head 11-run baseline reconciled; 0 weakened checks; post-merge separately rerun |
| S1, portable source | Own profile/owner/path identities; source methods on distinct real Git targets; replay | >=2 target Git fixtures, 0 forged SHA/owner/replay acceptance; JS/dynamic UNKNOWN |
| S2, evidence | Bytes, SHA and named oracle; no caller JSON promoted to execution | 0 tamper/path/false-PASS acceptance; real behavior independently observed later |
| S3, transfer | Typed method links, original source and target SHAs, provenance and invalidation | 0 stale-source reuse; actual upstream object and adoption readback external |
| S4, qualification | Independent maintained-target behavior, novice tasks, guarded release, measured efficiency | >=2 live maintained targets; >=8 new-user sessions, >=80% task success, 0 critical false promotions; preregistered time comparison |

**Permitted source-side result:** source paths, Git SHA, declared profile and
byte-digest replay can be checked locally. Imported HTTP/browser/log evidence
proves only byte integrity unless the original executor is independently
attested. No target tests, models or remote URLs execute implicitly. Missing
source, incomplete dependencies, mismatched SHA, blocked external review or
insufficient usability data remain explicit blockers.

**Cross-repository roles:** \`teddy\` and \`NILO\` are candidate target
examples, not CORA-owned products. A repository-local ontology or existing
consumer map outranks a CORA convenience default. \`LUMEN -> Teddy\` is a
candidate documented transfer of Render deployment method, while
\`CORA -> NILO\` is a candidate transfer of engineering discipline;
both require separate source/adaptation readback for an execution claim.
Neither relation proves shared runtime or authority.

**Staging / checklist:** first preserve repository and documentation checks;
then run portable source profiles in a clean, committed checkout; challenge
paths, owner, SHA, negative-oracle and source mutations; compare exact source
receipts with independent readback; finally obtain independent studies,
governed host review and real evidence of effort reduction. If a source gate
fails, stop and correct that owner. If an external gate is absent, retain
\`BLOCKED_EXTERNAL\`, not an invented PASS. Recompute after actual merge SHA.

## Engineering contract reconciliation

The existing chat-bundle continuation derives contract differences from replayed
iteration bytes: intent, goal, DoD fields, roadmap ordering and references, and
falsifier claim/method/oracle. Caller statuses do not count as contract progress.
The current plan is compared with both the preceding round and the initial
session benchmark. Repeating or reverting a materially changed plan does not
acknowledge the outstanding review. Reconcile with the owner, revalidate the
necessary evidence and explicitly start a new session when rebasing; retain the
original archive and its independently held digest. No automatic rebase or
acknowledgment is inferred. A repeated unchanged source revision is a source
progress warning, not proof that no external work occurred.

The narrow controlled grammar recognizes exact English/Italian preservation and
change-permission clauses for one named subject. Other changed prose requires
review, not an inferred semantic equivalence. Reticular impact follows declared
prerequisites and dependent conclusions, including removed obligations in the
old plan. It does not establish dynamic runtime causality. Runtime witnesses in
the contextual gate must identify the exact BASE and remain runtime witnesses;
not invalidated still means revalidation required.

For a repository that explicitly stores compatible `cora-chat-iteration/1`
plans at the same path in two commits, the existing continuous owner provides a
read-only Python API (no new CLI command):

```python
from cora.continuous import reconcile_committed_contract, verify_committed_contract
report = reconcile_committed_contract(repo, base, head, path="plan.json", session=proposal)
assert verify_committed_contract(repo, report, session=proposal)
```

This opens exact ancestor/descendant Git blobs, rejects mismatches and ignores
working-tree edits. The caller must supply the target's compatible plan and
chat proposal; no arbitrary target roadmap translation or automatic chat access
is claimed. A changed contract withholds ordinary next-check advice until human
reconciliation. Old ZIP entries and DoD receipt bytes remain unchanged; the
current continuation and HTML are derived views, not independent evidence.
The existing native suite exercises the transition oracles and twelve physical
source lesions with the same disposable-source mutation runner. No source
report, test count, comparator or hash establishes independent human acceptance,
open-domain semantics, general causal benefit or net product contraction.
