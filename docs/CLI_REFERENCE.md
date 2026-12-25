# CORA CLI reference — current parser inventory

**Document status:** CURRENT
**Current scope:** Parser-checked command interface of the single existing cora CLI.
**Operational use:** Select an implemented command and read its parameters and output contract.
**Evidence:** src/cora/cli.py parser, command atlas and CI coverage receipts.
**Limits:** 71 declared commands are not 71 independently qualified product behaviors.


This is the complete inventory of the single `cora` CLI from `src/cora/cli.py`, maintained against its real `argparse` parser. Use `cora COMMAND --help` for exact flags and inputs; this is not evidence of test execution or a guarantee of behavioral correctness. Start with [Getting started](GETTING_STARTED.md) or [Agent adoption](AGENT_ADOPTION.md).

**One-Run 81-capability routing (non-authoritative):** `cora process-list --intent "security scan SARIF"` for discovery, then `cora process-run REPO --one-run --profile comprehensive --chat-step STEP.json --chat-bundle /tmp/session.zip --atlas-json /tmp/cora-81.json` to use the caller-authored `chat-step.intent` within the existing process retains the 71 original CORA CLI declarations and the 10 independent upstream catalog candidates. Each owner is selected, blocked or not selected by a bounded lexical planner; only the existing three bounded read-only native CLI owners execute automatically. When relevant, six other owners can reference already observed, digest-pinned internal source-method outcomes (not individually executed CLI commands or independent target tests). Without the explicit operational request described below, no upstream scanner/agent, target test, network, package installation or approval is invoked. The `universal_capability_plan` contains 81 rows, original-Git commit, output digests for reused native receipts and scoped AI handoff. `verify-process --one-run` replays source identity and refusals; it is **not** an independent runtime attestation. The backward reticular DoD is in [post94-cli-behavior-dod.json](../.cora/contracts/dod/post94-cli-behavior-dod.json).


### Third-party native Python pilot (scoped, opt-in)

The **separate foreign-target source mode** of the original `process-run --one-run`
uses `--foreign-request /outside/request.json --execute-foreign --evidence-dir /outside/logs`.
The target must be a real local Git checkout; the request pins its exact HEAD
and tree, identifies 1-4 committed `tests/test_*.py` files, expected dotted case IDs,
owner obligations, and `trusted_local_execution=true`. Without the flag, code is
not executed. Run `verify-process REPORT --repo TARGET --one-run --evidence-dir DIR`
to reconcile the original One-Run source receipt and retained test logs without
rerunning them. The qualified adapters are Python `unittest` and optional
`pytest`; both use the same bounded execution/evidence path. Unknown adapters
remain blocked. The established `--profile comprehensive --capability-request`
with Semgrep is **unchanged**; this foreign-target pilot is **not** its 81-owner
execution engine or a replacement for the comprehensive capability operation.

This pilot has **no OS sandbox**: a disposable copy, stripped environment, 30s
time bound, 512KiB output limit and process-group cleanup even after parent exit
mitigate but do not
confine malicious code. Use only a runner authorized for the target. The
third-party sample reproduces original Git *blobs*, not the upstream Git tree.
Its [27-node AND DoD](../.cora/contracts/dod/pr97-foreign-hardening.json)
keeps the comprehensive operational integration, an original full upstream clone,
independent sandbox and reviewer acceptance blocked. No second CORA analysis
engine, new CLI command, automatic installer, merge or release authority is added.

### Correlate verified external tests with the comprehensive 81-owner plan

A separately authorized source-native test pilot can provide retained Git-bound
test evidence to the **same original** comprehensive One-Run. First execute and
replay the target-owned `process-run TARGET --one-run --foreign-request
REQUEST.json --execute-foreign --evidence-dir /outside/target-logs`. Keep the
original target source HEAD/tree, receipt JSON and logs unchanged.

Prepare an operator-authored JSON `cora-portable-link-request/1` with exactly
`schema`, absolute `target_repo`, the complete original `target_receipt`,
absolute `target_evidence_dir`, and 1–12 `bindings`. Each binding has exactly
`owner_id` (`cora:process-run`), `obligation`, `adapter`, `path` and
`test_id` from the target's already observed native test report. Run
`cora process-run CORA_CHECKOUT --one-run --profile comprehensive
--portable-link /outside/link-request.json --evidence-dir /outside/cora-proof
--atlas-json /outside/comprehensive.json`, then use
`cora verify-process /outside/comprehensive.json --repo CORA_CHECKOUT
--one-run --portable-link /outside/link-request.json --evidence-dir
/outside/cora-proof` to independently recompute the source-to-target projection
from the **original** local Git objects and retained target bytes, without
rerunning the target's test code.

The added `portable_link` section retains the original 81-row plan's
`selected`, `BLOCKED`, `NOT_SELECTED` and existing source-reuse states. It
adds scoped native test-ID observations and explicit provenance, **not** 81
new executions or generalized autonomous selection. Only the existing
`process-run` owner may correlate this pilot's target tests. Any missing,
altered, skipped, stale or unauthorized witness is blocked. Process bounds
do not establish OS sandboxing, and no generated receipt grants review,
merge or release authority. The original comprehensive and operational
capability paths are unchanged when `--portable-link` is absent.

### Optional operational capability request

Derive the committed requirement cut with the existing command:

```sh
cora convergence-plan --contract .cora/contracts/dod/optimal-tool-acquisition.json
```

The same comprehensive One-Run accepts `--capability-request /outside/request.json`.
The agent selects exact catalog IDs and records a reason, obligation and expected
native test IDs. Its judgment overrides keyword suggestions; it grants no execution
consent. Without `--execute-capabilities`, the dossier records choices and gaps only.
The catalog remains 71 CORA commands plus ten upstream candidates.
The integrated profile requires CORA's committed catalog; this slice does not
extend the separate portable profile to arbitrary foreign-target execution.

This first operational slice reuses existing same-SHA analysis receipts. With
explicit execution opt-in it runs local Python Semgrep pattern rules and selected
committed Python unittest files in a disposable copy of the exact Git bytes.
Semgrep must already be installed; CORA does not install it or fetch registry rules.
The copy and filtered child environment are not an OS sandbox. Use an authorized
runner for the target's code. Independent target acceptance stays `BLOCKED_EXTERNAL`.

A request has exactly these fields (replace the SHA/tree and selected test with
values read from the actual target):

```json
{
  "schema": "cora-capability-request/1",
  "commit": "EXACT_HEAD_SHA",
  "tree": "EXACT_HEAD_TREE",
  "decisions": [{
    "id": "cora:archaeology",
    "reason": "Review source history relevant to the change",
    "obligation": "HISTORY_AND_REGRESSION",
    "test_ids": ["test_bounded_process.C04BoundedSubprocess.test_timeout_and_nonzero_do_not_become_success"]
  }],
  "tests": [{
    "path": "tests/test_bounded_process.py",
    "ids": ["test_bounded_process.C04BoundedSubprocess.test_timeout_and_nonzero_do_not_become_success"]
  }],
  "semgrep": null,
  "timeout": 30
}
```

To select Semgrep, add an `external:semgrep` decision linked to expected test IDs
and replace `semgrep: null` with `{"targets": ["src/example.py"], "rules":
{"rules": [{"id": "no-eval", "pattern": "eval(...)", "message": "Review eval",
"languages": ["python"], "severity": "ERROR"}]}}`. Targets must be regular
files in the exact commit. This slice accepts only bounded local Python pattern
rules; remote configs, arbitrary commands and unknown capability IDs are rejected.

```sh
cora process-run . --one-run --profile comprehensive \
  --capability-request /outside/request.json --execute-capabilities \
  --evidence-dir /outside/fresh-evidence --output /outside/run.json \
  --atlas-html /outside/run.html
cora verify-process /outside/run.json --repo . --one-run \
  --evidence-dir /outside/fresh-evidence --atlas-html /outside/run.html
```

Replay reads retained bytes and rederives source links and test events without
rerunning tools. Local logs can establish consistency, not independent runner
identity. Findings, scanner errors, missing test IDs, empty/skipped/failed tests or
unsupported selected adapters keep the scoped runtime goal `DEBT_BLOCKED` and the
CLI returns 2. Successful scoped observations remain locally reported. The dossier
includes all 81 owners and `agent_handoff.next_unresolved`; extending the qualified
adapter set requires a demonstrated obligation and positive/negative target tests.
The [operational contract](../.cora/contracts/dod/optimal-tool-acquisition.json)
derives 22 AND-linked DoD nodes with named test oracles. Existing source-only
commands and receipts retain their original path when no request is supplied.


The [complete capability atlas](../.cora/assurance/capability-atlas.json) enumerates all **71 parser commands** with eight method families, implementation and test-source paths, classified side effects and non-CLI repository surfaces. This reference explains command entrypoints; the atlas describes source witnesses. Neither proves 71 independently qualified features, executed tests or real-target behavior. See the [capability DoD](../.cora/contracts/dod/capability-dod.json) for source-versus-external obligations.

## Git identity and source evidence

- `version` — see `cora version --help` for the supported inputs and scope.
- `audit` — see `cora audit --help` for the supported inputs and scope.
- `snapshot` — see `cora snapshot --help` for the supported inputs and scope.
- `verify-ledger` — see `cora verify-ledger --help` for the supported inputs and scope.
- `graph` — see `cora graph --help` for the supported inputs and scope.
- `explain` — see `cora explain --help` for the supported inputs and scope.
- `adapter-audit` — see `cora adapter-audit --help` for the supported inputs and scope.
- `verify-adapters` — see `cora verify-adapters --help` for the supported inputs and scope.
- `artifact-audit` — see `cora artifact-audit --help` for the supported inputs and scope.
- `verify-artifacts` — see `cora verify-artifacts --help` for the supported inputs and scope.
- `closure` — see `cora closure --help` for the supported inputs and scope.
- `verify-certificate` — see `cora verify-certificate --help` for the supported inputs and scope.

## CI/CD workflow discovery and governance

- `workflow-audit` — source-bound workflow inventory, reusable callers, risks and conservative adjustment/retirement candidates; run `cora workflow-audit REPO --revision HEAD --base BASE_SHA --output /tmp/workflows.json`. Never edits workflow files or attests external consumers.
- `verify-workflows` — rederive the exact source report: `cora verify-workflows /tmp/workflows.json --repo REPO`. See [continuous development](CONTINUOUS_DEVELOPMENT.md) for the review-only DoD and the host prerequisites.

### Optional AoA/1 declared diagnostic observation

Use the existing workflow owner, not a second runner. Supply an independently retained expectation JSON and original flat Node TAP log (each input at most 256,000 bytes):

```sh
cora workflow-audit REPO --revision COMMIT --observation-contract expected.json --observation-log native.tap --output observation.json
cora verify-workflows observation.json --repo REPO --observation-contract expected.json --observation-log native.tap
```

The expectation object has exactly these keys: schema (`cora-workflow-observation-input/1`), commit, tree, workflow (tracked YAML path), workflow_blob, run_id, run_attempt, job_id, recipe_sha256, exit_code (integer or null), registry (mapping independently declared exact test names to distinct public IDs matching `[A-Z][A-Z0-9_]{0,31}`). Git resolves commit/tree/blob; run IDs, recipe digest, exit code and observer are declarations, not authenticated native evidence. Construct the expected registry independently of the observed log. Preserve the native exit status outside CORA: the command exit 0 means collection/replay succeeded, NOT that the target tests passed.

The report retains named approved results, known negatives, missing public IDs, unregistered counts, summary/plan/exit contradictions and raw-byte digest. It does not publish raw diagnostic text, and never grants PASS or authority. Nested TAP, duplicate results, missing summaries, unsupported directives or inconsistent totals cannot claim complete flat observation; oversized inputs are rejected. Omit the log for an explicit no-observation record. Keep the original inputs separately and authorized for replay. This separate receipt is not a replacement for the static workflow report consumed by method-synthesize. No automatic test execution, Git write, release or workflow policy change. Use `python -m unittest discover -s tests -p 'test_workflow_rationalization.py'` to falsify the adapter. Independent target observation and full Node case-kind coverage remain open. Experimental options are documented here and intentionally absent from historical default help output, whose byte identity is a voting compatibility obligation.

A second declared input schema, `cora-workflow-observation-input/2`, accepts bounded Node 22 terminal-event JSONL (4 MiB, at most 16,384 lines; original contract remains at most 256,000 bytes). Each result has exactly type (pass/fail), file (tracked repository-relative path), line, column, nesting, number, name, kind (test/suite), skip and todo booleans. A single terminal summary has exactly type=summary, counts (tests, failed, passed, cancelled, skipped, todo, suites, topLevel) and success. Do not copy stack traces, errors or diagnostic output into this projection. Registry keys are compact ASCII-escaped JSON arrays [file,line,column,nesting,number,name,kind]; values are separately approved public IDs. These coordinates distinguish repeated names within a run, not stable semantic identities across revisions. An empty registry is allowed for partial census, not completeness. The report preserves recognized adverse results and unregistered failure counts; never exports arbitrary test titles. Completeness is restricted to regular nested tests and skips with a matching expected registry and summary; suites, TODOs, cancellations, untracked locations and unsupported events remain explicitly incomplete. Capture from the same native invocation using an additional reporter and preserve its original exit independently. The source path check is not attestation of the executed worktree.

A third input schema, `cora-workflow-observation-input/3`, supports CORA's own verbose Python unittest trace, with the same 4 MiB log bound. It replaces numeric `job_id` with a declared workflow `job_key`, since the runner's job-name variable is not an authenticated numeric job ID. Use `self_unittest_context` from the existing workflow owner to derive the expected public-ID registry from committed `tests/test_*.py` using the canonical AST case enumerator, independently of the trace. Replay re-derives that registry. Split test descriptions, regular failures, errors and skips are supported; unrecognized subtests, setup errors, duplicate events, incomplete counts and unsupported expectation outcomes stay incomplete. The core workflow collects this sidecar from its already retained trace after the native vote, with no second suite invocation or change to the original voting gate. The optional diagnostic step is non-voting; absence/failure is not a successful observation. Replay the original trace and context with `verify-workflows`. The registry maps source declarations, not independently witnessed execution.

Structured formats /2 and /3 include a deterministic `continuation` projection: public failing/skipped/missing IDs, next observation/review action and declared direct-path witnesses usable with the existing contextual gate's `--witnesses` input. The witnesses preserve TARGET_RUNTIME scope and exact revision; a changed direct path invalidates them and no-hit still requires revalidation. They do not prove complete dependency coverage, independent agent identity, authority, or a permission to act.

The same opt-in inputs can be carried into the canonical comprehensive dossier (same target Git commit only):
```sh
cora process-run REPO --revision COMMIT --one-run --profile comprehensive --observation-contract expected.json --observation-log native.tap --output dossier.json
cora verify-process dossier.json --repo REPO --one-run --observation-contract expected.json --observation-log native.tap
```
The optional `aoa_observation` is part of the dossier digest and evidence manifest. It is not a native self-test result, does not alter existing DoD states or votes, and requires the original separate inputs on replay. Raw TAP and expectation files are not copied into the public dossier. Chat bundle and foreign modes are not enabled for this opt-in. Portable One-Run also supports the same input pair, as described below. The reader can recover the approved failing and missing IDs without private agent history; independent observer identity and real agent substitution still require external evidence.

### AoA Bound Capture & Portable Gold Continuation (experimental)

Four named capabilities share the existing workflow/portable owners and existing CLI (default help unchanged):
- **Bound Capture:** consume a retained, fixed-name capture directory and a separately retained JSON pin contract (`cora-aoa-capture-pins/1`, exact keys schema, commit, files). Files maps context.json, native.tap, manifest.json and optionally the pair physical-context.json + physical.json to lowercase SHA-256. Directory also contains READY, the ASCII SHA-256 of manifest.json without newline. Manifest exact keys schema=ikant-aoa-capture/1, native_exit, native_vote=UNCHANGED, files (each retained file maps to bytes and sha256). Context is the original /1, /2 or /3 expectation. Pins must originate separately; a producer choosing all new pins can manufacture a new declared observation, not authenticate it. Read-only regular files, bounded context 256,000 bytes, trace/report at most 4 MiB (legacy /1 trace remains 256,000 bytes). Reject extra/missing files, symlinks, invalid JSON, inconsistent exits, digests and Git scope. On nofollow-capable hosts the observation contract is opened once without following a final symlink; the bound reader rejects nonregular, oversized or detectably changing files. Legacy log semantics are unchanged. This is not a trusted-filesystem or parent-directory isolation guarantee. Preserve the originals outside the public dossier.
- **Negative Continuation:** for bound captures, qualify the stricter Node 22 flat TAP footer or structured terminal-event profile on top of the original parser; preserve all reported negatives, including unregistered ones, and prefer their review to missing-result acquisition. Unsupported forms remain incomplete (Python /3 continues to use its original profile; the strict Node claim is not applicable). Legacy /1-/2-/3 reports replay unchanged. A missing capture is unavailable, not PASS.
- **Physical Evidence Link:** optional retained iKant physical report (ikant-local-physical-mutation/1) and independent context (cora-physical-expectation/1; exact keys schema, commit, tree, workflow, workflow_blob, run_id, run_attempt, job_id, recipe_sha256, exit_code, available, expected_ids). Same native job identity, separate recipe/exit/selected IDs. Verify selected denominator and counts, preserve reported survivors and invalid baseline; all selected killed is a report, not independent proof, not all available mutations unless the selected set covers them. /3 job-key physical pairing is not supported. No mutation execution by CORA.
- **Portable Gold Continuation:** the existing target-owned Gold bridge retains its states and digest. Exact declared public ID plus observed source path can be correlated with an oracle; ID alone is explicitly weaker. Neither proves semantic equivalence, execution authenticity or acceptance. Stable public IDs are supplied by reviewed target declarations; changed ordinal/title/coordinates require new context, never auto-match by similarity. For flat TAP, reuse the existing Gold claim's declared oracle and owner paths to seed potential impact for matching public IDs; the relation remains ID-only, not an observed file identity. Use existing parsed ESM candidate edges for potential dependency witnesses (512 paths per witness, overflow retains direct paths); missing/dynamic edges and no-hit require revalidation. The existing reticulum witness bound applies; an oversized index is explicitly partial with no witness list rather than silently truncating it. No new Gold registry, parser, voting gate or runner.

```sh
cora workflow-audit REPO --revision COMMIT --observation-contract pins.json --observation-log CAPTURE_DIR --output observation.json
cora verify-workflows observation.json --repo REPO --observation-contract pins.json --observation-log CAPTURE_DIR
cora process-run REPO --revision COMMIT --one-run --portable-profile profile.json --portable-parse-js --observation-contract pins.json --observation-log CAPTURE_DIR --output dossier.json
cora verify-process dossier.json --repo REPO --one-run --portable-profile profile.json --portable-parse-js --observation-contract pins.json --observation-log CAPTURE_DIR
```
For comprehensive One-Run replace the portable flags by `--profile comprehensive` on collection and omit them on replay. Existing input pair expected.json/native.tap remains supported. Optional observation, Gold links and dependency index are part of the portable canonical receipt digest and HTML/replay. No observation option means the historical receipt shape. CLI exit denotes collection/source replay, never target test vote. A source change requires fresh evidence or explicit historical replay; no automatic equivalence or rerun. Keep the separately retained inputs and authorization to read them. New format support requires a native trace, independent registry, adversarial cases and historical replay; curate Gold in the target profile, not in CORA. Rollback by omitting the new opt-in; no voting workflow change. Sharding and an active reporter are conditional future work, not installed. Full target capture, independent observer, measured cost and two-agent continuation remain external/unqualified.

**DoDa / acceptance boundary.** Install each of these named capabilities in the existing One-Run, not a second runtime. Derived AND obligations: (D1) replay exact legacy receipts and preserve CLI help; (D2) check bound inputs against separate pins, deny malformed/mismatched captures and 10,000 finite adverse transactions; (D3) retain unregistered negatives and reconcile the reported physical selected denominator; (D4) carry AoA into both comprehensive and portable canonical digests and require original input pair on replay; (D5) reuse the Gold bridge and conservative dependency graph, with no claim promotion; (D6) exercise native CLI/replay and inherited voting CI; (D7) document format, limits, rollback and upkeep. Native target producer deployment, independent authentic observer, all target case kinds, partitioning if needed and independent agent substitution are separate unresolved obligations, not implied by D1-D7. The 10k campaign is a finite data/reference fault model, not 10k physical source mutants. See the existing workflow rationalization and Gold evidence bridge tests. No new required dependency or command.

**Full Git change range:** `cora process-run . --revision HEAD --change-base BASE_SHA` also works with existing `--one-run --profile comprehensive`. BASE must be a full, original-Git ancestor of HEAD. `verify-process` replays the pinned report. By default, the change range is the first-parent single commit; an explicit `--change-base` adds rename paths and actual tracked documents. Neither provides authenticated PR metadata, runtime behavior or release authority.

## Cross-method inference and source case

- `method-synthesize` — correlate source-verifiable role, workflow and optional process receipts on one Git commit. Use `cora method-synthesize REPO --revision HEAD --output /tmp/cora-method-case.json --analyst-request /tmp/cora-questions.json`. Optional `--artifacts`, `--workflows`, `--process` and `--hypotheses` retain original provenance and are revalidated; hypotheses never authorize actions.
- `verify-method-synthesis` — recompute from source and identical optional original inputs: `cora verify-method-synthesis /tmp/cora-method-case.json --repo REPO`. Replay is a source join, not an independent security/quality certification.

## Forensic analysis and debt

- `file-lab` — see `cora file-lab --help` for the supported inputs and scope.
- `verify-file-lab` — see `cora verify-file-lab --help` for the supported inputs and scope.
- `file-decision` — see `cora file-decision --help` for the supported inputs and scope.
- `select-file` — see `cora select-file --help` for the supported inputs and scope.
- `verify-selection` — see `cora verify-selection --help` for the supported inputs and scope.
- `holistic-audit` — see `cora holistic-audit --help` for the supported inputs and scope.
- `verify-holistic` — see `cora verify-holistic --help` for the supported inputs and scope.
- `archaeology` — see `cora archaeology --help` for the supported inputs and scope.
- `verify-archaeology` — see `cora verify-archaeology --help` for the supported inputs and scope.
- `annotate-groups` — see `cora annotate-groups --help` for the supported inputs and scope.
- `debt-scan` — see `cora debt-scan --help` for the supported inputs and scope.
- `verify-debt` — see `cora verify-debt --help` for the supported inputs and scope.
- `debt-diff` — see `cora debt-diff --help` for the supported inputs and scope.
- `process-list` — see `cora process-list --help` for the supported inputs and scope.
- `process-run` — see `cora process-run --help` for the supported inputs and scope.
- `verify-process` — see `cora verify-process --help` for the supported inputs and scope.

External tool candidates use the same read-only catalog: `cora process-list --intent "security scan SARIF"`. Suggestions are lexical candidates, not installations or execution. `cora process-list --probe-tool semgrep --authorize-probe` opt-in launches only a bounded upstream `--version` probe when installed; it never scans a target. Upstream tools own their output, which remains untrusted until independently verified. ChatGPT Project instructions alone cannot execute tools. See [optimal tool acquisition DoD](../.cora/contracts/dod/optimal-tool-acquisition.json).


## Controlled maintenance

- `plan-rename-doc` — see `cora plan-rename-doc --help` for the supported inputs and scope.
- `apply-rename-doc` — see `cora apply-rename-doc --help` for the supported inputs and scope.
- `guard-install` — see `cora guard-install --help` for the supported inputs and scope.
- `guard-check` — see `cora guard-check --help` for the supported inputs and scope.

## AI agent and contextual governance

- `dev-premerge` — see `cora dev-premerge --help` for the supported inputs and scope.
- `dev-postmerge` — see `cora dev-postmerge --help` for the supported inputs and scope.
- `verify-dev-gate` — see `cora verify-dev-gate --help` for the supported inputs and scope.
- `agent-check` — see `cora agent-check --help` for the supported inputs and scope.
- `dod-plan` — see `cora dod-plan --help` for the supported inputs and scope.
- `dod-assess` — see `cora dod-assess --help` for the supported inputs and scope.
- `verify-dod` — see `cora verify-dod --help` for the supported inputs and scope.
- `convergence-plan` — see `cora convergence-plan --help` for the supported inputs and scope.
- `verify-contextual-gate` — see `cora verify-contextual-gate --help` for the supported inputs and scope.
- `gold-plan` — see `cora gold-plan --help` for the supported inputs and scope.
- `gold-pilot` — see `cora gold-pilot --help` for the supported inputs and scope.
- `gold-mutate` — see `cora gold-mutate --help` for the supported inputs and scope.
- `gold-effects` — see `cora gold-effects --help` for the supported inputs and scope.

## ZIP and optional runtime

- `zip-intake` — see `cora zip-intake --help` for the supported inputs and scope.
- `verify-zip-intake` — see `cora verify-zip-intake --help` for the supported inputs and scope.
- `runtime-observe` — see `cora runtime-observe --help` for the supported inputs and scope.
- `fuse-evidence` — see `cora fuse-evidence --help` for the supported inputs and scope.
- `verify-fusion` — see `cora verify-fusion --help` for the supported inputs and scope.
- `lattice-audit` — see `cora lattice-audit --help` for the supported inputs and scope.
- `verify-lattice` — see `cora verify-lattice --help` for the supported inputs and scope.

## Synthetic finite models

- `stress` — see `cora stress --help` for the supported inputs and scope.
- `stress-evidence` — see `cora stress-evidence --help` for the supported inputs and scope.
- `stress-graph` — see `cora stress-graph --help` for the supported inputs and scope.
- `stress-adapters` — see `cora stress-adapters --help` for the supported inputs and scope.
- `stress-closure` — see `cora stress-closure --help` for the supported inputs and scope.
- `stress-transform` — see `cora stress-transform --help` for the supported inputs and scope.
- `stress-file-lab` — see `cora stress-file-lab --help` for the supported inputs and scope.
- `stress-artifact-semantics` — see `cora stress-artifact-semantics --help` for the supported inputs and scope.
- `stress-selection` — see `cora stress-selection --help` for the supported inputs and scope.
- `stress-archaeology` — see `cora stress-archaeology --help` for the supported inputs and scope.
- `stress-debt` — see `cora stress-debt --help` for the supported inputs and scope.
- `stress-continuous` — see `cora stress-continuous --help` for the supported inputs and scope.
- `stress-agent-dod` — see `cora stress-agent-dod --help` for the supported inputs and scope.
- `stress-gold` — see `cora stress-gold --help` for the supported inputs and scope.
- `stress-convergence` — see `cora stress-convergence --help` for the supported inputs and scope.

## Evidence-oriented examples

Source-bound source snapshot: `cora snapshot TARGET --revision HEAD --output REPORT`, then `cora verify-ledger REPORT --repo TARGET`.

Contextual premerge: `cora dev-premerge TARGET --base BASE_SHA --head HEAD_SHA --contextual --intent "The bounded change and acceptance criteria" --convergence-contract /path/to/cora/.cora/contracts/dod/convergence-dod.json --output REPORT`.

Replay with **the same intent**: `cora verify-contextual-gate REPORT --repo TARGET --intent "The bounded change and acceptance criteria" --convergence-contract /path/to/cora/.cora/contracts/dod/convergence-dod.json`.

A target must have its own committed ontology and BASE-committed continuous policy for a complete contextual review. An absent intent is debt-blocked. Real tests, security scanners, reviewers and hosting controls remain independently governed. The README intentionally explains product value, rather than listing every command.

## Integrated semantic service (same 71 CLI commands)

`cora method-synthesize . --integrated --revision HEAD --output /tmp/cora-case.json --ai-request-output /tmp/cora-ai-request.json` correlates the **original method-synthesis receipts** with the committed documentation registry, 18 claim/evidence traces, the typed atlas and the reticular source/external gate. Replay using `cora verify-method-synthesis /tmp/cora-case.json --repo . --integrated`. To re-ingest an external AI response, pass `--ai-observations /tmp/response.json` to both synthesis and replay; observations must match the original source commit and case digest and always remain UNVERIFIED. The command does not contact an LLM or export repository bytes to one. Passing `--integrated` does not execute 71 target behaviors.

`cora stress-convergence --integrated --require-full --output /tmp/cora-stress.json` exercises **10 million seeded finite semantic cases** spanning 32 explicitly bounded scenario families and positive controls. It performs zero physical target mutations. The unmodified `stress-convergence` behavior and all existing CLI commands remain available.


## Five synergic goals — one existing CORA service

No new CLI command is required. From a full CORA Git checkout:

```sh
BASE=$(git rev-parse HEAD^)
cora method-synthesize . --synergic --revision HEAD --base-sha "$BASE" --execute-source-probes --output /tmp/cora-five.json --ai-request-output /tmp/cora-five-ai.json
cora verify-method-synthesis /tmp/cora-five.json --repo . --synergic
cora stress-convergence --synergic --repo . --revision HEAD --sessions 10 --cases-per-session 100000 --require-full --output /tmp/cora-five-mutations.json
```

The five-goal report binds the original 18 README claim/source/test traces, opt-in no-target-execution Git source probes, a safe AI case with support/counterexample rules, BASE-policy premerge document/change impact, and the exact 29-node reticulum. No provider connection is made. A model can be invoked explicitly only through a caller-owned `invoke_reasoner(case, truth, provider_callback, authorize=True)` adapter; tests use a fake provider and never attest a live LLM. The model answer must carry the original commit/case digest, cited source refs, disjoint support/counterexample refs, adversarial scenario, positive control and an allowed review-only action. The operator remains responsible for outbound provider security.

`--execute-source-probes` runs **three safe CORA source operations** (Git snapshot, original method-synthesis replay and integrated report replay). It does not execute arbitrary target code, attest a deployed application or test all 71 behaviors. Without the flag, behavior remains NOT_RUN. The preseeded million-case stress suite is a deterministic **finite semantic model** (two positive controls and thirty negative fault classes repeated); **zero physical code mutations** are performed by that stress command. Original physical Git mutants are in the separate source test suite. `G_GOVERNED` is always `BLOCKED_EXTERNAL` until independently observed.

<a id="unified-maturity-and-html-atlas-pr31"></a>
## Unified maturity and HTML atlas

The canonical original-owner command is `cora method-synthesize REPO --synergic`, not a new parallel scanner. Use `--base-sha SHA` to include source-diff context; `--atlas-html PATH` writes a self-contained responsive offline HTML atlas and `--atlas-json PATH` writes the exact-commit machine-readable version. `--ai-request-output PATH` remains a source-grounded AI question plan, **not a provider invocation**. Supply `--output PATH` for the original unified source report, then replay with `cora verify-method-synthesis REPORT --repo REPO --synergic --atlas-json PATH --atlas-html PATH`.

The atlas maps all **71 declared commands** to original source and test file witnesses, eight families, 14 method owners, workflow/document/test inventories and the [six-gate maturity DoD](../.cora/contracts/dod/maturity-dod.json). It is a Git source viewer: test paths are not test execution, independently demonstrated usability or an authorization decision. The release, host, human reviewer, maintained target and longitudinal gates remain `BLOCKED_EXTERNAL`. Report output must live outside the checkout. The CLI does **not** execute target tests or AI automatically.

<a id="one-run-assurance--one-existing-command-executed-results-pr36"></a>
## One-Run execution and result interpretation

From a complete authorized CORA Git checkout, generate one **actual execution dossier**, not merely the 71-command index:

```bash
cora process-run . --revision HEAD --process full --one-run \
  --output /tmp/cora-one-run.json \
  --atlas-html /tmp/cora-one-run.html --atlas-json /tmp/cora-one-run-machine.json
cora verify-process /tmp/cora-one-run.json --repo . --one-run \
  --atlas-html /tmp/cora-one-run.html --atlas-json /tmp/cora-one-run-machine.json
```

The existing `process-run` runs or reuses eight safe source methods. On CORA Git revisions containing the committed CLI behavior DoD, One-Run additionally invokes **three bounded read-only CLI routes** (`version`, `process-list`, `snapshot`) and records the other **68 routes as `BLOCKED`**, without running their effects. This is **not** all 71 commands being operationally executed. In one-run mode it records each method as `EXECUTED_SCOPED`, `REUSED_SCOPED`, `BLOCKED` or `NOT_RUN`, with a measured duration or an explicit shared-reuse/unmeasured reason; unsafe actions remain `NOT_RUN`. The 71-command catalog and six maturity gates remain available underneath the visible execution summary. Local CLI success has state `RUN_REPORTED_UNATTESTED`, not independent target acceptance; the [reticular CLI DoD](../.cora/contracts/dod/post94-cli-behavior-dod.json) retains all external gates. JSON and HTML are derived from the same receipt and compared against original Git source; **timing and optional runtime exits are not independently attestable by source replay**.

To explicitly execute CORA's own Python unittest suite on an exact CORA checkout, add `--execute-self-tests --test-timeout 240`; this executes local code and must never be used on untrusted code or without authorization. Its result remains `RUN_REPORTED_UNATTESTED` on exit zero and requires an independent test operator. The command never starts arbitrary provider/LLM calls, external network scanners, Docker, target repository tests, transforms, merge or release.

Physical committed DoD mutants and other anti-tamper tests are in `tests/test_one_run_orchestration.py`. The separate `python -m cora.one_run_stress --cases 100000 --seed 883 --output /tmp/cora-one-run-100k.json` command performs deterministic **preseeded finite-model semantic mutations of the *receipt grammar***, not 100,000 real source changes. The 32 families include 30 negative cases and 2 positive controls; CI runs the campaign twice and compares full output bytes. See [the DoD and metrics](../.cora/contracts/dod/one-run-dod.json) and [implementation guidance](CONTINUOUS_DEVELOPMENT.md).

The same **one-run** command can add `--model-stress-cases 100000` to run and display the preseeded semantic receipt benchmark inside the HTML execution results. The report and the replay then verify the 100k model digest and 32 fault-family counts. This opt-in is safe model testing, not external application testing or 100k real Git mutations.

<a id="integrated-one-run-source-candidate-pr37"></a>
## Comprehensive One-Run source dossier

`cora process-run . --revision HEAD --process full --one-run --profile comprehensive --output /tmp/cora-run.json --atlas-html /tmp/cora-run.html --evidence-dir /tmp/cora-evidence` uses the existing `process-run` command; no second orchestrator or CLI entry is created. The integrated JSON/HTML reports every discovered activity, including tests, tools, workflow calls and 71 declared parser commands, but only eight bounded source methods and three read-only CLI probes are run by default when the original Git revision contains the committed CLI behavior DoD. The 68 other CLI routes remain blocked pending qualified adapters. It records why every other activity is NOT_RUN, BLOCKED or unobserved. Verify original-Git portions and evidence bytes with `cora verify-process /tmp/cora-run.json --repo . --one-run --atlas-html /tmp/cora-run.html --evidence-dir /tmp/cora-evidence`. Optional local unittest subprocesses require both `--execute-self-tests` and an `--authorization-file` containing schema `cora-explicit-execution-consent/1`, exact commit, tree, operation `CORA_LOCAL_SELF_TESTS`, and absolute checkout path. No self-issued consent authenticates the user, provisions a sandbox, attests the runtime or authorizes a release. The integrated [source/EXTERNAL DoD](../.cora/contracts/dod/integrated-one-run-dod.json) is a source candidate with open gates.

<a id="pr38-historical-and-adaptive-evidence-in-the-existing-one-run-atlante"></a>
## Git history and adaptive obligations in One-Run

`cora process-run . --revision HEAD --process full --one-run --profile comprehensive --output /tmp/run.json --atlas-html /tmp/atlas.html --evidence-dir /tmp/evidence` now includes the original-Git genealogy when the inspected commit contains the [versioned original-Git history corpus](../.cora/assurance/history/pr01-37-commit-diff-audit.json). It navigates 305 original-Git commit deltas, recorded closed/unmerged exceptions, 28 old/relocated paths and future feature-registration obligations. `cora verify-process /tmp/run.json --repo . --one-run --atlas-html /tmp/atlas.html --evidence-dir /tmp/evidence` rechecks the genealogy against committed Git and verifies content-addressed evidence including genealogy.json. Receipts at earlier Git revisions remain in their original provenance scope. This capability neither executes every catalogued command nor certifies a removed source module as safe to delete. See the [history source/external DoD](../.cora/contracts/dod/history-convergence-dod.json).


<a id="pr39-source-reference-and-host-readback-auxiliary-tools-not-new-cli-commands"></a>
## Native Git oracle and optional host readback

The existing cora process-run . --revision HEAD --process full --one-run --profile comprehensive --output /tmp/run.json --atlas-html /tmp/atlas.html --evidence-dir /tmp/evidence attaches a read-only qualification receipt when the candidate Git commit has the source qualification contract. Verify it using cora verify-process /tmp/run.json --repo . --one-run --atlas-html /tmp/atlas.html --evidence-dir /tmp/evidence. The evidence manifest includes qualification.json with four BLOCKED_EXTERNAL product gates.

Independent-implementation source comparison: python tools/independent_git_oracle.py --output /tmp/native-reference.json. Host observation, with an optional environment-scoped read-only GITHUB_TOKEN: python tools/governance_readback.py --repo Luke883i/cora --branch main --output /tmp/host.json. Both require explicit separate invocation. Neither authenticates external witnesses or grants a release. See [product qualification acceptance](../.cora/contracts/dod/independent-qualification-dod.json) and [operator protocol](RELEASE.md).

## ChatGPT session continuity: one portable iteration per One-Run invocation

`process-run` has two optional paired flags for `--one-run --profile comprehensive`: `--chat-step STEP.json` (caller-authored, strict JSON) and `--chat-bundle PATH.zip` (outside the inspected Git checkout). It runs the existing source methods, writes the usual One-Run receipt and atomically appends an iteration to a portable ZIP. `verify-process --one-run --chat-bundle PATH.zip` checks both exact Git source replay and the ZIP's latest receipt/hash-chain agreement.

Use [the full novice walkthrough](GETTING_STARTED.md) and [the example step](../examples/chat-step.example.json). The required step keys are `schema`, `session_id`, `iteration`, `intent`, `actions`, `roadmap`, `falsifiers`, `dod`, `gaps`, `next_step`. Roadmap entries must reference falsifiers and DoD nodes; unresolved leaf obligations must have explicitly linked gaps. The DoD is topologically ordered using CORA's existing reticular kernel and conservatively assessed; caller evidence never authenticates runtime, reviewer identity, merge or release.

ZIP layout: `meta/session.json`, followed by `iterations/000001/{step.json,source-receipt.json,dod.json,handoff.md,manifest.json}`, `iterations/000002/...` and so on. Each manifest hashes its own round content and links the previous round's manifest SHA-256. The archive is logically append-only, with a bounded size/round count, duplicate-name and path checks, no implicit execution of its contents and an exclusive writer lock. It is **not** a WORM store or digital signature: a malicious holder can rebuild the chain unless the previous manifest digest is retained independently.

CORA cannot automatically observe every ChatGPT message. No assistant should claim that a round was recorded if the host never ran the command.


#<a id="pr52-native-gold-receipts-in-existing-one-run"></a>
## Optional native Gold receipts

With explicit permission, generate one original target native execution receipt outside the target using cora.native_gold.capture_native. Then pass --portable-native-probe PATH to the existing process-run --one-run --portable-profile PROFILE-v2.json; verify-process uses the same flag for exact Git and retained-byte replay. This is a local subprocess outcome, not authenticated host identity, independent browser/remote proof or release approval. See [Gold assurance](GOLD_ASSURANCE.md).
