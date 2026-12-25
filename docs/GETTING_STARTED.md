# Getting started with CORA

**Document status:** CURRENT
**Current scope:** Minimal local installation, source replay and first-read interpretation.
**Operational use:** Install from an authorized checkout and verify one exact Git snapshot.
**Evidence:** Actual cora CLI and readback reports with pinned revision.
**Limits:** A ChatGPT conversation alone is not executed CORA or target-runtime proof.


CORA is a local, read-only-by-default **source assurance** framework, not an autonomous
coding agent, a sandbox attestation, a merge approver or a product certificate.
Start from an authorized checkout with Python 3.11+ and Git. Use an output
directory outside the repository (`/tmp` below is a Unix example).

## Choose your path before installing anything

**Try before trusting:** [100 full seven-document alternatives](DOCUMENTATION_DOD.md#bounded-local-value-demonstration) show what a semantic source gate can catch that a link-only checker does not. That comparison is synthetic; it does not run your product.

**First check: which of these can you actually do?** If you only have this chat, start with Path A and ask for an A0 outcome, negative tests and the smallest reversible next action; it is useful planning, **not an installation or execution**. If you can run Git and Python on a checkout you are authorized to inspect, choose Path B. A local command does not authorize a change to the target, and a GitHub connector does not automatically give a runner.

**First successful evidence, for Path B:** after the two `snapshot` and `verify-ledger` commands in the [README](../README.md#first-five-minutes--choose-your-path), check both exit codes and the revision in the generated ledger. That verifies **source identity only**; to claim target behavior, explicitly run the target's own positive and negative tests and record their distinct outcomes at the same SHA. If no checkout/runner exists, mark `NOT_RUN` rather than substituting a ZIP or chat answer.

**Path A — ChatGPT Project / no runner:** create a Project, paste the [single canonical method prompt](AGENT_ADOPTION.md#chatgpt-project-beta-adapter) into its instructions, and attach CORA's source ZIP and an authorized target source snapshot if needed. Ask for an A0 goal, backward AND-DoD conditions, counterexamples and the next reversible choice. ChatGPT may explain, plan or draft a task packet; without connected and authorized execution tools, **no code, test, commit or verified cockpit has been executed**. Report `METHOD_ONLY` / `NOT_RUN`.

**Path B — authorized coding and verification:** use separate target and CORA Git checkouts, Python 3.11+, Git and a runner. For example: `git clone https://github.com/Luke883i/cora.git`, `cd cora`, `python -m pip install -e .`. A separately authorized coding agent can change *the target*; CORA-ENGINE, if actually executed, inspects its exact Git SHA. Run target-native tests separately, then replay CORA receipts. Do not paste secrets into Project files; on Windows replace Unix `/tmp` examples with a writable directory. A GitHub read connection alone cannot commit, run target tests or approve a PR.

**Vocabulary:** a *repository* is a Git-tracked project folder; a *commit SHA* names its exact revision; a *pull request* is a proposed change requiring review; a *DoD* lists acceptance obligations; a *falsifier* is a test designed to uncover failure; `PASS_SCOPED` is a bounded observation, not approval.

**From Intent to Evidence — a research interpretation, not an additional product contract.** A non-specialist may coordinate requirements, competing models, falsifiers and small reversible changes with an AI assistant. That is a hypothesis about the *coordination* burden, not demonstrated substitution for expert validation. Keep distinct: (1) the requested human outcome, (2) a requirements/architecture proposal, (3) actually executed native tests or observations, and (4) an accountable human decision. One-Run and the verified cockpit do not merge those evidence levels. Comparative benefit over a strong checklist and equally capable agent remains unmeasured.

## GitHub and ChatGPT Project from zero

[![Create Project](../assets/cora-project-quickstart.svg)](https://chatgpt.com/) [![Copy prompt](../assets/cora-copy-prompt.svg)](AGENT_ADOPTION.md#chatgpt-project-beta-adapter) [![Connect GitHub](../assets/cora-connect-github.svg)](https://help.openai.com/en/articles/11145903-connecting-github-to-chatgpt)

These action cards are original instructional artwork, not a current UI screenshot. Each opens the next relevant destination; the same actions are available as text links. On the web use Projects → New project, then (…) → Project settings → Instructions. Copy only the canonical prompt text fence, upload the source ZIP from that same CORA revision, and use Settings → Plugins (or Apps) → GitHub to authorize the selected repositories. The [official Projects guide](https://help.openai.com/en/articles/10169521-projects-in-chatgpt) and [GitHub guide](https://help.openai.com/en/articles/11145903-connecting-github-to-chatgpt) describe supported routes; labels and availability vary. Pro is a suggested starting environment, not evidence of access. Ask for the target README and exact commit in the Project; if not readable, stop at a scoped source proposal. The standard GitHub connection is read-only. Use an independently authorized coding tool and approved runner for writes and tests. No password or blanket permission is needed by CORA.

**1. Create the target repository.** Open [GitHub](https://github.com), sign in, choose
**New repository**, provide an application name (for example `my-issues-webapp`),
choose private or public as appropriate, and initialize with a README. Keep
secrets, personal records and API keys out of public repositories. This
repository will contain **your product**, not CORA's source code. Record the
initial commit SHA; future changes must be reproducible from real Git history.

**Version coherence:** when reviewing a proposed CORA branch, use the prompt and source ZIP from that exact HEAD, not an older default-branch ZIP. See [the operational beginner/CLI diagram](AGENT_ADOPTION.md#operational-path-beginner-or-cli-source-contract-not-a-runtime-promise). A ZIP has no live runner, Git history or automatic permission transfer.

**2. Obtain CORA's instructions.** Open [the CORA repository](https://github.com/Luke883i/cora).
Read the [single canonical ChatGPT Project prompt](AGENT_ADOPTION.md#chatgpt-project-beta-adapter).
You may download a **source ZIP of main** as a reference and attach it to
your Project; that ZIP is a snapshot, not a Git clone and does **not** contain
original `.git` history. For Git-based execution use an authorized `git clone`
of CORA and of your target. A later `--chat-bundle` ZIP is a different,
operator-produced continuation artifact, not encrypted, signed or automatic chat memory.

**3. Set up ChatGPT Project.** In ChatGPT, create a Project for your app.
Paste the canonical text fence into **Project instructions**. Attach one CORA source ZIP
from the same revision. The Host reads the [method guide](AGENT_ADOPTION.md),
[OneShell storyboard](project/ONESHELL_PRESENTATION.md) and
[emblem](../assets/branding/cora-oneshell.png) from the ZIP as permitted; separate uploads
are optional. A link does not install a Source. Verify the pinned revision and use the
[bootstrap fallback](AGENT_ADOPTION.md#project-activation-and-runtime-routing) if needed.
Connect GitHub with scoped read permission to both
repositories. Pro or Edu can be an advanced-workflow recommendation, **not**
a universal minimum for Projects or proof of connector, runner or write access.
A separate permitted coding tool and real execution environment are required
for commits and test evidence; ChatGPT instructions do not transfer themselves
to an unrelated coding agent.

**4. Express the outcome before writing code.** Example: "Build an issue
webapp: a reporter submits an item; a reviewer sees the persisted item, may
close it, and an unauthorized user cannot close it." Translate this A0
outcome into observable acceptance tests, including reload/persistence,
authorization, data integrity, failure and rollback. This is **backward
requirements decomposition** (requirements traceability and verification/
validation): derive a noncompensatory AND graph from the desired result to
necessary source, unit, integration, HTTP/browser and independently reviewed
evidence. `UNKNOWN` or `NOT_RUN` does not satisfy a necessary condition.

**5. Develop in reversible vertical slices.** On an explicitly authorized
target branch, have a separate coding agent implement one testable workflow
(e.g. create issue -> persist SQLite -> GET returns same record) with positive
and negative oracles. Record the BASE and actual HEAD before/after; materialize
a Git blob, tree, commit and PR, then read them back. Falsify the change:
duplicate submissions, invalid input, unauthorized closure and failed
persistence must not be silently treated as PASS. Use target-native tests and
real browser checks where relevant. Run CORA on the **same committed SHA**
and inspect its receipt, counters and unclosed obligations. Each new commit
invalidates the preceding SHA-bound candidate proof.

**6. Execute and replay the single CORA dossier.** From a trusted checkout
with Python 3.11+, Git and an installed CORA CLI, run the One-Run and
`verify-process` commands below. The comprehensive route automatically
records the **safe H-FORGE source stage** when its original-Git profile is
present and replays the original safe One-Run source. The 77 native comparison
cases and any target tests or effects are **not** run without distinct consent.
On other targets without the canonical H-FORGE profile, applicability and
missing prerequisites are reported; the default is not a product certificate.

**7. Close the roadmap deliberately.** For each iteration report what was
observed, what was falsified, what survived, evidence provenance, rollback,
and the first unresolved AND prerequisite. Use the opt-in
[chat-bundle continuation](#in-a-chatgpt-session-the-shortest-reproducible-path)
to carry numbered status and next steps. Do not preassign a final number of
iterations or treat a passing source CI as permission to merge or release.

**Public source examples (bounded):** [CORA #52](https://github.com/Luke883i/cora/pull/52)
documents native Teddy Node and ICTC HTTP/SQLite pilots;
[ICTC #274](https://github.com/Luke883i/ictc/pull/274) contains a
source-only intake-to-proof contract and [ICTC #275](https://github.com/Luke883i/ictc/pull/275)
adds owner/route hardening. These commits illustrate distinct types of
engineering evidence; they do not demonstrate that CORA autonomously wrote,
ran or approved a complete third-party webapp.



### Manage the temporary ZIP in ChatGPT Project

The **source ZIP** from GitHub `main` is an optional static reference for
reading CORA's method; it does not include Git history. The **temporary
`--chat-bundle` ZIP** is a different file: a real local CORA execution writes
numbered iteration records and a matching source receipt. Upload the *latest
verified copy* to a **chat inside your ChatGPT Project**; do not treat it as
automatic Project memory, a password-protected archive or an independent
approval. Keep its working copy outside the repository.

For round 1, copy `examples/chat-step.example.json` to
`/tmp/chat-step.json`, fill the actual `session_id`, `iteration: 1`,
observed actions, DoD nodes, falsifiers, open gaps and next step. Execute the
handoff commands [below](#in-a-chatgpt-session-the-shortest-reproducible-path)
from the authorized checkout; `verify-process --one-run --chat-bundle`
must accept the result before upload. Name the attached bundle's repository,
HEAD, session and iteration in the chat. Ask ChatGPT to read
`iterations/000001/handoff.md`, `dod.json`, and
`source-receipt.json`, and to propose the next falsifiable slice rather than
declare unfinished requirements PASS.

For round 2, **do not start a fresh unrelated ZIP**: keep the local
`/tmp/cora-session.zip`, set `iteration: 2` with the same session ID,
record the new exact SHA if it changed, append with the real CLI, and replay
again. Upload the new ZIP copy, identify it as the current iteration, and
avoid retaining multiple unlabelled stale attachments as competing current
truth. A missing runner means `NOT_RUN`; no file attachment can create a
Git execution or authenticate an external reviewer. Review secrets and
sharing permissions before transfer.

### Read the decision cockpit without surrendering control

A verified continuation bundle can expose a **derived cockpit** when the installed CORA revision supports that capability. Its status is an observation of **reported** work, not a verified user-interface study or an external certification. It should show: **what changed**, **why the roadmap was recalculated**, the **first unresolved DoD obligation**, and three non-executing choices — **explain**, **recalculate**, or **propose one next check**. Recalculation is warranted when the goal changes, the Git revision changes, an essential proof is missing, or repeated iterations produce no new evidence. The AI may simplify the explanation; it cannot rewrite the original receipt.

A count of *reported open DoD leaves* is **not** the number of remaining phases. CORA must not invent calendar durations or hours from an unmeasured dependency graph; expect an unknown estimate (`null`) until a real method and observations justify one. No button or suggested choice may silently approve a PR, commit code or execute target tests. If the runner is unavailable, there is no verified cockpit: request a clearly labeled planning-only summary instead.

**Sample questions to ask the chat:** “What did the verified ZIP actually prove?” “Why does the next slice differ from the previous plan?” “What is my single simplest choice now?” “What would disprove this proposed PASS?”

### Worked example: develop an issue webapp by evidence

Suppose you tell ChatGPT: "A reporter can submit a ticket. After refreshing
the page, a reviewer sees that same ticket. Only an authorized reviewer can
close it, and failure must never appear as success." This is the **A0
product outcome**, not a command to implement or approve everything at once.

Work **backward** from acceptance: the outcome requires a real HTTP write
endpoint; durable, versioned SQLite storage; a read endpoint that returns the
committed row after a restart; role checks for closure; error handling; and a
target-native browser or HTTP oracle. These form an **AND-dependency graph**:
a green unit test for POST cannot compensate for a missing persistence or
authorization test. The AI proposes the graph and a roadmap; the target
product owner confirms actual requirements and permissions.

Develop **incrementally**, with one reversible Git change per testable slice.
First implement `POST /issues` and the SQLite schema migration: test valid
input gives a new ID and invalid input creates *no row*. Next implement
`GET /issues/{id}` and test readback after reopening the database. Then
implement `PATCH /issues/{id}/close`: a reviewer succeeds and a reporter or
anonymous visitor gets a denial with no database state change. Finally
exercise a browser reload and a forced database error. Keep failed and
surviving counterexamples as open tasks, not reassuring summaries.

After **each authorized commit**, record the actual blob/tree/commit SHA and
run the target's native tests. Run CORA One-Run against **that exact HEAD**
and independently replay its receipt. The H-FORGE safe Git stage reports
source changes where applicable; neither it nor the ChatGPT Project
automatically runs this webapp, proves all runtime paths or approves a merge.
When the SHA changes, regenerate dependent receipts and append the next
verified temporary bundle iteration before continuing in the Project chat.

**Real public examples, with narrow claims:** [CORA source commit 094294a](https://github.com/Luke883i/cora/commit/094294a3c051fb0a63c4efe19c467845cbb9e393)
consolidated a mandatory native pilot suite; [ICTC source commit cc4d5dc](https://github.com/Luke883i/ictc/commit/cc4d5dc7209823c85cbf170bef27f09f506b3df1)
fixed a demo checkout-root regression after migration; [ICTC source commit
2aec423](https://github.com/Luke883i/ictc/commit/2aec4230a2f290089894a042fd900b6fa989f595)
regenerated derived route/owner material. They illustrate real source and CI
changes with provenance, **not** proof that this example issue webapp was
built, accepted or independently tested by CORA.

## One path to a reviewable conclusion

```sh
python -m pip install -e .
cora process-run . --revision HEAD --process full --one-run --profile comprehensive \
  --output /tmp/cora-run.json --atlas-html /tmp/cora-run.html
cora verify-process /tmp/cora-run.json --repo . --one-run \
  --atlas-html /tmp/cora-run.html
```

Open `/tmp/cora-run.html` and use **Review in three questions** before exploring
the existing activity inventory, gaps, tests and evidence manifest. The first
command produces a bounded dossier; the second replays it against original
Git. An exit status indicating unresolved source debt must not be reinterpreted
as a product failure or a PASS. The HTML and JSON express the same evidence
boundary; matching them does **not** authenticate an operator or certify runtime
behavior.

The safe default executes only eligible source methods. **71 declared commands
are not 71 executed commands.** Target tests are not executed implicitly.
Local CORA self-tests require explicit exact-commit consent and remain locally
reported observations. The optional `--model-stress-cases 100000` uses the
**existing** deterministic finite source model, not 100,000 physical Git
mutations or human reviews.

**Multi-commit review:** choose the intended Git ancestor BASE, then run `cora process-run . --revision HEAD --change-base BASE_SHA --one-run --profile comprehensive --output /tmp/cora-range.json --atlas-html /tmp/cora-range.html` and `cora verify-process /tmp/cora-range.json --repo . --one-run --atlas-html /tmp/cora-range.html`. Without BASE, obligations cover one commit, not necessarily the entire PR. The caller's BASE is not host-authenticated, and source inspection does not execute target tests.

## What to check before accepting any claim

1. **Conclusion:** What is actually observed, reused, blocked or not run?
   A `PASS_SCOPED` is bounded; `BLOCKED` and `DEBT_BLOCKED` mean evidence
   or necessary context is missing; `REFUTED` requires a counterexample.
2. **Evidence:** Find the pinned commit, relevant activity, source paths and
   retained artifact. A digest establishes a scoped byte relationship,
   not human approval or universal correctness.
3. **Challenge:** Separate technical gaps from optional external assurance.
   `BLOCKED_EXTERNAL` applies to **L3 external assurance**, not L1 source
   checks or L2 experimental use; no source result grants release.

For a particular PR, select its actual `BASE` and `HEAD` commits. To compare
**declared obligation occurrences** (not verified closures), use the existing
engineering-debt tool and the separate native-Git implementation:

```sh
python tools/verify_engineering_closure.py --repo . --closure-base BASE_SHA \
  --revision HEAD_SHA --output /tmp/cora-closure.json
python tools/independent_git_oracle.py --repo . \
  --closure-report /tmp/cora-closure.json --output /tmp/cora-native-check.json
```

This optional deeper comparison is not required to **read** the One-Run dossier.
The second comparator is implementation-independent, not a different human
reviewer. A removed or renamed DoD node is not a completed requirement;
equivalent wording is only a candidate for human reconciliation.


## In a ChatGPT session: the shortest reproducible path

**New to Projects?** Start with the [canonical CORA Project beta adapter and paste-ready prompt](AGENT_ADOPTION.md#chatgpt-project-beta-adapter): this recipe assumes Plus or Edu and authorized GitHub reading, but connector capabilities vary. **Read-only** access cannot push; editing or PR creation needs a separately authorized write-capable tool or write action, and source or target tests need a real runner. Do not infer permissions or execution from a subscription or connection.

A **conversation is not a CORA runtime**. A chat can draft a plan or read a ZIP, but a source observation only exists after the Python CLI runs against a repository the operator may access.

- **Chat-only / METHOD_ONLY:** connecting GitHub in read mode permits planning, evidence questions and a proposed DoD; no local checkout, write permission, installation or fictitious runtime execution is needed. Use the [Project walkthrough](../README.md#use-cora-in-a-chatgpt-project--beginner-walkthrough).
- **Engine / actual tests:** use a real, authorized local checkout of CORA and a target repository plus a Python runner. GitHub read permission alone is insufficient. Keep outputs outside the repository; no credentials, private chat transcripts or private source files belong in the portable ZIP by default.
- Copy `examples/chat-step.example.json` to `/tmp/chat-step.json`; edit `session_id`, `intent`, `actions`, `falsifiers`, `roadmap`, `dod` and `gaps`. The sample is intentionally blocked pending an independent runtime/reviewer oracle.
- From a shell with CORA-ENGINE installed, run against the **actual target checkout** (use `.` only if intentionally auditing CORA itself). This is a source dossier, not target-native test execution:

```sh
cora process-run /path/to/target --revision TARGET_HEAD --one-run --profile comprehensive \
  --output /tmp/round.json --atlas-html /tmp/round.html \
  --chat-step /tmp/chat-step.json --chat-bundle /tmp/cora-session.zip
cora verify-process /tmp/round.json --repo /path/to/target --one-run \
  --atlas-html /tmp/round.html --chat-bundle /tmp/cora-session.zip \
  --chat-cockpit-html /tmp/cora-cockpit.html
```

Open `/tmp/round.html` for the source dossier and `/tmp/cora-cockpit.html` for the **offline, read-only navigation** of the verified handoff. Its Overview, DoD, Roadmap, Blockers and three Choices are real local anchor links. EXPLAIN/REPLAN/PROPOSE_NEXT_CHECK show copyable prompts; they do not call ChatGPT or execute. Then attach `/tmp/cora-session.zip` to your next ChatGPT turn. Request a reading of the **latest** `iterations/000001/handoff.md` (or the highest six-digit iteration), the DoD and the missing evidence. For round 2 set `iteration: 2` in a new input JSON and run again with the *same* ZIP. The command rejects skipped, repeated or different-session rounds; prior records remain logically intact. The ZIP can be moved to another machine and verified there, but independent Git replay needs the original authorized checkout and exact revision.

**Status vocabulary:** `DONE_REPORTED` is a user's statement, not an executed test; `PASS_REPORTED` is not a certified pass; external DoD obligations cannot be self-promoted; `BLOCKED_EXTERNAL` is an honest open qualification gate. The SHA-256 chain detects inconsistent archive entries but is not a signature. There is no automatic chat capture or hosted service; each iteration requires a deliberate CORA execution or a human-assisted invocation.

## Where to go next

For a scoped architectural investigation use `cora graph` and
`cora artifact-audit`; for exact syntax see [CLI reference](CLI_REFERENCE.md).
For external adoption see [Agent adoption](AGENT_ADOPTION.md). The
[architecture](ARCHITECTURE.md) explains source, software and product boundaries;
[Release](RELEASE.md) describes the separately required independent reviewer,
maintained-target study, host controls, reproducible distribution and rollback.
**No newcomer usability success or independent release authorization is
claimed solely because this guide exists.**
