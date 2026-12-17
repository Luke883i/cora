# CORA — Continuous Ontological Repository Assurance: governed prerelease procedure

**Document status:** CURRENT
**Current scope:** Operator-only candidate validation and unpublished release conditions.
**Operational use:** Check candidate bytes, required reviews, hosting and rollback before any tag.
**Evidence:** Actual wheel/sdist receipts, CI, SCA limits and independently verified host state.
**Limits:** Current source is staged not published; no source verifier can authorize release.
**Applicable current DoD:** [release-readiness](DOD_RELEASE_READINESS.md) specifies scoped obligations and open evidence; its existence is not proof that any gate passed.


**Status: staged, not published. Current source:** `cora-audit 1.0.0a5` (Python 3.11+, one `cora` CLI). The authoritative candidate identity is the exact Git HEAD supplied to the current release verification; a previous PR or static SHA never qualifies a later checkout. Any source change invalidates earlier receipts. This is a source change, **not a stable API, supported production release or independently approved distribution**. No public candidate is published. **Release = BLOCKED_EXTERNAL** pending the separately accountable operator gates below.

**Decision boundary:** L1 Git/source CI and local tests are valuable engineering evidence; bounded L2 pilots do not prove broad product acceptance; L3 external qualification, when claimed, requires real people, host controls, reproducible artifacts and accountable decisions. A source report is **not a self-issued** approval, certificate, signed provenance or permission to publish. A PASS for one level cannot complete the others.

## Three-boundary closure and acceptance

The [single product/software/repository decision record](../GOVERNANCE.md#product-software-and-repository--bounded-closeout) and [release DoD](DOD_RELEASE_READINESS.md#three-boundary-closeout-interpretation-one-existing-release-dod) separate **source closure** from **adoption and publication**. Product scope is documented, the Python engine and release-verification tools are implemented within source/CI limits, and the repository holds reviewable Git/CI declarations. None authenticates a production environment, maintainer support commitment, required-host checks, independent reviewer or signed provenance.

**Operator decision:** permit authorized experimental source evaluation only; maintain `release_status=BLOCKED_EXTERNAL`, `release_authorized=false`, `authorization=NONE` until I6 and I7 have independently attributable evidence. Do not use merged PR counts, all-green source CI or 71 successful CLI help invocations as an enterprise product acceptance oracle.

## Release path — current operator runbook

1. **Freeze the intended commit.** Use a Draft PR with exact BASE/HEAD, source changes, code/contract tests, negative controls, risk owner and rollback plan. On an authorized checkout run `python -m unittest discover -s tests -v`, `python tools/verify_repository_contract.py --repo .`, `python tools/verify_artifact_roles.py --repo .` and `python tools/verify_release_readiness.py --repo .`. Use `cora process-run . --revision HEAD --change-base BASE_SHA --one-run --profile comprehensive --output /tmp/cora-release-run.json` and `cora verify-process /tmp/cora-release-run.json --repo . --one-run`. A caller-provided BASE is not authenticated GitHub PR metadata.
2. **Build and reconcile bytes.** The existing `CORA | Release artifact checks` checks out the exact PR HEAD, builds wheel and sdist twice, compares builds, validates archives, installs in separate Python 3.11/3.13 test environments, computes `SHA256SUMS` and emits scoped manifests. Review the **actual artifacts intended for publication**, not an unrelated prior-SHA run. An unsuccessful or inconclusive job is a blocker.
   The same `tools/make_experimental_bundle.py` owner now emits `CORA-v<version>.zip` in exact-HEAD candidate mode. After merge, manually run [Release artifact checks](../.github/workflows/ci-release-candidate.yml) on final main and review both Python jobs. Download one matrix artifact (3.13 by default), extract its single versioned ZIP and retain the other matrix evidence. Inside are wheel/sdist, license, selected documentation, checksums, scoped supply-chain receipts and a manifest of exact bytes. Run `sha256sum -c dist/SHA256SUMS` from the extracted root. The ZIP is review-only until independently authorized; never upload the outer Actions wrapper or mix files across runs. After authorization attach the inner ZIP to the existing GitHub pre-release; the separate wheel/sdist are optional convenience assets. For installation, extract the wheel or sdist first. Full documentation and Git history remain in the tagged repository.
3. **Verify host governance (G_GOVERNANCE).** An authorized GitHub administrator must demonstrate effective protected `main` branch rules, named required checks, no unauthorized bypass and an authenticated reviewer different from the author. A CODEOWNERS declaration, workflow YAML, CI success, Git hash or HTTP 403 ruleset response does **not** prove enforcement.
4. **Independently evaluate target behavior (G_BEHAVIOR).** For independently governed acceptance, assign real accountable operators to run an independent Git/source oracle against at least two actively maintained, different repositories with preregistered expected results and zero critical false PASS. Retain exact target commits, environment, failures, unknown dynamic consumers and independent review evidence. Controlled source fixtures and the Teddy/ICTC native Gold pilot are **not** independent maintained-target acceptance.
5. **Check user interpretation (G_USABILITY) and hostile execution (G_ISOLATION).** An independent usability observer should evaluate at least eight real participants (first-time developer and assurance reviewer roles), three tasks each, with at least 80% task completion and zero critical evidence-status misinterpretations. A qualified host operator must independently verify non-root isolated runtime, network/filesystem denial, resource bounds, no credentials, cleanup and actual timeout termination. Docker flags or simulated tests alone do not establish isolation. These are **external gates**: L3 remains optional for experimental use, not a prerequisite for ordinary authorized source inspection.
6. **Authorize separately.** Require accountable non-author review, release-manager acceptance, relevant vulnerability assessment, artifact/provenance verification, documented rollback/monitoring owner and CI on the **actual merged main SHA**. Only after all applicable gates may that operator create a protected version-matched tag, verify the remote ref, and publish a GitHub pre-release with matching wheel/sdist, hashes and release notes. PR creation, a draft release and a tag name are not publication. No automated CORA command may grant this authority.

**On failure:** retain original diagnostic evidence, mark the source or external gate `FAIL`, `NOT_RUN` or `BLOCKED_EXTERNAL`, and do not automatically merge, tag or publish. Restore from an authorized known-good commit and re-qualify the changed SHA. Existing build scripts do not create releases, publish to PyPI or sign statements.

## Supply-chain and procurement evaluation (source-scoped)

| Item | What currently exists | What is still required |
| --- | --- | --- |
| Package | MIT, Python 3.11+, `cora-audit 1.0.0a5`, zero declared mandatory runtime Python dependencies | Installer compatibility and adopter legal review |
| Reproducibility | Candidate wheel/sdist parity, install fixtures and `SHA256SUMS` in CI | Validate final intended uploaded bytes and frozen tag |
| **SBOM** | **CONFIGURED_IN_PR55_CANDIDATE_CI**: physical CycloneDX 1.6 for built wheel/sdist; strict structural validation and original-byte replay | Transitive/optional inventory, environment coverage and external review |
| **SCA** | `pip-audit==2.10.1` on direct installed build tools, raw scanner output; no blanket clean claim | Review actual scan, feed provenance, transitives, host, target tools and remediation |
| **SLSA/in-toto** | Unsigned local source/build observation; **NOT_ATTESTED** signature/SLSA statement | Independently trusted issuer, signatures, policy and digest verification |
| Runtime/security | Source-only default; authorized native pilots; no supported production security SLA | Independently validated isolation, incident handling, threat model and support commitment |
| Hosting/review | **BLOCKED_EXTERNAL**; source declarations are not enforced permissions | Protected branch, independent reviewer and authoritative host readback |
| Product acceptance | Bounded L1 and selected L2 observations; no independent enterprise decision | Maintained target, measured usability/cost, owner acceptance and rollback |

**Scope:** `tools/release_verify.py` owns original wheel/sdist verification; the candidate supply-chain pipeline produces `cora.cdx.json`, `cora-scoped-sca.json`, `cora-unsigned-build.json` and schema validation receipts. Their digest binding is not third-party identity, software completeness, a SOC 2/ISO 27001 certificate or authorization. Scanner failures must not be interpreted as vulnerability-free results.

## Release provenance and existing draft — non-authorizing

The release architecture and qualification gates are the current [governance](../GOVERNANCE.md), [architecture](ARCHITECTURE.md), [source DoD](../.cora/contracts/dod/independent-qualification-dod.json) and this operator procedure. Earlier implementation milestones are available in [CHANGELOG](../CHANGELOG.md) and original Git: a merged source change, test fixture or historic PR status cannot independently authenticate a release.

**Existing GitHub release draft:** `CORA v1.0.0a4 — First Alpha Release` (historical GitHub Release ID 435292303) was reported on 7 November 2026 as `draft=true`, `prerelease=true`, `published_at=null`, zero assets. A read-only request for `refs/tags/v1.0.0a4` returned 404 at that time. These are **dated host observations**, not evidence of the current tag state, public release or a signed artifact. The historical `1.0.0a4` procedure must **not** be copied to publish `1.0.0a5`. Reconcile any existing draft under the authorized release manager; do not create a duplicate.

**Dated draft readback (17 December 2026):** the release listing returned one draft, `v1.0.0a5` (ID 484668923), with `draft=true`, `prerelease=true`, `published_at=null` and zero assets; its tag ref returned 404. This is a draft observation, not publication or artifact acceptance. Read back the live release, tag and assets again before any authorized release operation.

**Current status:** publication and independently governed acceptance remain `BLOCKED_EXTERNAL`. [Governance](../GOVERNANCE.md) · [Security](../SECURITY.md) · [Documentation](INDEX.md).