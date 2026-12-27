"""Portable CORA source-only One-Run over a caller-supplied target profile.

The target owns its ontology. A profile/record/log is not an executor, reviewer,
independent behavioral oracle or authorization. Source readback is Git-pinned;
non-Python and dynamic consumers remain explicitly unknown.
"""
from __future__ import annotations

import hashlib
import html
import json
import re
import subprocess
from importlib.resources import as_file, files as package_files
from pathlib import Path

from .evidence import domain_hash, valid_path
from .gold_bridge import bridge_gold
from .native_gold import replay_native
from .git_snapshot import git, snapshot
from .process_suite import run_suite

SCHEMA = "cora-portable-one-run/1"
PROFILE = "cora-portable-target/1"
SHA = re.compile(r"[0-9a-f]{40}|[0-9a-f]{64}\Z")
TARGET = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+\Z")
ID = re.compile(r"[A-Za-z][A-Za-z0-9_.-]{1,63}\Z")
KINDS = {"TEST_LOG", "HTTP", "BROWSER", "SCREENSHOT"}
LINKS = {"METHOD_TRANSFER", "METHODOLOGY_REFERENCE"}
OUTCOMES = {"PASS_REPORTED_UNATTESTED", "FAIL_REPORTED_UNATTESTED",
            "SKIPPED_REPORTED_UNATTESTED", "NOT_RUN_REPORTED_UNATTESTED"}


def _sha(value: object) -> bool:
    return isinstance(value, str) and SHA.fullmatch(value) is not None


def _path(value: object) -> bool:
    return isinstance(value, str) and valid_path(value) and value not in (".", "..")


def _reject(message: str) -> None:
    raise ValueError("portable: " + message)


def _profile(data: object, commit: str) -> dict:
    if not isinstance(data, dict):
        _reject("invalid target-owned identity contract")
    keys = {"schema", "target_repo", "revision", "owners", "witnesses", "method_links"}
    schema = data.get("schema")
    if schema == "cora-portable-target/2":
        keys |= {"goal", "claims"}
    if schema == "cora-portable-target/3":
        keys |= {"source_manifests"}
    if set(data) != keys or schema not in (PROFILE, "cora-portable-target/2", "cora-portable-target/3"):
        _reject("invalid target-owned identity contract")
    if not isinstance(data["target_repo"], str) or not TARGET.fullmatch(data["target_repo"]):
        _reject("invalid target repo")
    if not _sha(data["revision"]) or data["revision"] != commit:
        _reject("stale source revision")
    if schema == "cora-portable-target/3":
        manifests = data["source_manifests"]
        if not isinstance(manifests,dict) or set(manifests) != {"artifact_roles","ontology"}:
            _reject("missing typed source manifest paths")
        if any(not _path(p) for p in manifests.values()):
            _reject("unsafe manifest path")
    owners = data["owners"]
    if not isinstance(owners, list) or not owners or len(owners) > 64:
        _reject("missing or oversized source owner list")
    owner_ids = set()
    for owner in owners:
        if not isinstance(owner, dict) or set(owner) != {"id", "path"}:
            _reject("invalid owner")
        if not isinstance(owner["id"], str) or not ID.fullmatch(owner["id"]) or not _path(owner["path"]):
            _reject("invalid owner path")
        if owner["id"] in owner_ids:
            _reject("duplicate source owner")
        owner_ids.add(owner["id"])
    witnesses = data["witnesses"]
    if not isinstance(witnesses, list) or len(witnesses) > 128:
        _reject("invalid witness list")
    seen = set()
    for witness in witnesses:
        if not isinstance(witness, dict) or set(witness) != {
            "id", "category", "path", "sha256", "source_commit",
            "oracle_id", "reported_outcome"
        }:
            _reject("invalid witness envelope")
        if (not isinstance(witness["id"], str) or not ID.fullmatch(witness["id"])
                or witness["id"] in seen or witness["category"] not in KINDS
                or not _path(witness["path"]) or not isinstance(witness["sha256"], str)
                or re.fullmatch(r"[a-f0-9]{64}", witness["sha256"]) is None
                or witness["source_commit"] != commit
                or not isinstance(witness["oracle_id"], str)
                or not ID.fullmatch(witness["oracle_id"])
                or witness["reported_outcome"] not in OUTCOMES):
            _reject("invalid, unbound or forged witness")
        seen.add(witness["id"])
    links = data["method_links"]
    if not isinstance(links, list) or len(links) > 64:
        _reject("invalid method transfer list")
    seen = set()
    for link in links:
        if not isinstance(link, dict) or set(link) != {
            "id", "kind", "source_repo", "source_commit", "target_owner",
            "target_commit", "source_reference"
        }:
            _reject("invalid typed transfer")
        if (not isinstance(link["id"], str) or not ID.fullmatch(link["id"])
                or link["id"] in seen or link["kind"] not in LINKS
                or not isinstance(link["source_repo"], str)
                or not TARGET.fullmatch(link["source_repo"])
                or not _sha(link["source_commit"])
                or link["target_owner"] not in owner_ids
                or link["target_commit"] != commit
                or not isinstance(link["source_reference"], str)
                or not link["source_reference"].startswith(
                    "https://github.com/" + link["source_repo"] + "/")
                or len(link["source_reference"]) > 700):
            _reject("stale/ambiguous upstream method link")
        seen.add(link["id"])
    return data


def _source_owners(repo: Path, commit: str, owners: list[dict]) -> None:
    for owner in owners:
        try:
            row = git(repo, "ls-tree", commit, "--", owner["path"], max_output=4096)
            rows = [line for line in row.decode("utf-8").splitlines() if line.endswith("\t" + owner["path"])]
            if len(rows) != 1 or not rows[0].startswith(("100644 blob ", "100755 blob ")):
                _reject("owner is absent or non-regular committed source: " + owner["id"])
        except (ValueError, OSError):
            _reject("owner not qualified as original Git source: " + owner["id"])


def _bytes(root: Path, rel: str, target_repo: Path) -> bytes:
    if root.is_symlink() or not root.is_dir():
        _reject("evidence root must be a normal directory")
    base = root.resolve(strict=True)
    source = (base / rel)
    if target_repo == base or target_repo in base.parents:
        _reject("evidence root must be outside inspected repository")
    for node in [source] + list(source.parents)[:len(Path(rel).parts)]:
        if node.is_symlink():
            _reject("evidence symlink prohibited")
    path = source.resolve(strict=True)
    if base not in path.parents or not path.is_file():
        _reject("evidence escapes approved directory")
    if path.stat().st_size > 8 * 1024 * 1024:
        _reject("evidence exceeds bounded size")
    return path.read_bytes()


def parse_upstream_paths(items: list[str]) -> dict[str, Path]:
    result: dict[str, Path] = {}
    for item in items:
        key, sep, root = item.partition("=")
        if not sep or not TARGET.fullmatch(key) or not root or key in result:
            _reject("invalid or duplicate upstream checkout")
        result[key] = Path(root)
    return result


def run_portable(repo: Path, revision: str, profile: Path, *,
                 evidence_dir: Path | None = None, parse_js: bool = False,
                 upstream_paths: dict[str, Path] | None = None,
                 native_probe: Path | None = None,
                 observation: tuple[dict, bytes | None] | None = None) -> dict:
    """Read-only source dossier. No arbitrary target code or target test execution."""
    repo = Path(repo).resolve(strict=True)
    provenance = snapshot(repo, revision)
    commit = provenance["commit"]
    doc = json.loads(Path(profile).read_text(encoding="utf-8"))
    _profile(doc, commit)
    _source_owners(repo, commit, doc["owners"])
    if evidence_dir is not None:
        evidence_dir = Path(evidence_dir)
    evidence = []
    for w in doc["witnesses"]:
        if evidence_dir is None:
            state = "NOT_RUN"
        else:
            observed = hashlib.sha256(_bytes(evidence_dir, w["path"], repo)).hexdigest()
            if observed != w["sha256"]:
                _reject("evidence tamper: " + w["id"])
            state = "INTEGRITY_VERIFIED_EXECUTION_UNATTESTED"
        evidence.append({
            "id": w["id"], "category": w["category"], "source_commit": commit,
            "oracle_id": w["oracle_id"], "sha256": w["sha256"],
            "reported_outcome": w["reported_outcome"], "state": state
        })
    manifest_paths = doc.get("source_manifests", {})
    suite = run_suite(repo, commit, process="full", max_commits=64,
                      source_mode="target_neutral",
                      role_manifest=manifest_paths.get("artifact_roles","cora.artifact-roles.json"),
                      ontology_manifest=manifest_paths.get("ontology","cora.ontology.json"))
    js_candidates = "NOT_OBSERVED_NONPYTHON_CONSUMERS_UNKNOWN"
    if parse_js:
        parser_resource = package_files("cora").joinpath("portable_js_imports.mjs")
        if not parser_resource.is_file():
            _reject("packaged JS source parser not available; source unknown")
        # Resolve package resource inside the installed wheel, never relative to
        # an arbitrary checkout or writable target repository.
        with as_file(parser_resource) as parser:
            proc = subprocess.run(
                ["node", "--experimental-vm-modules", str(parser), str(repo), commit],
                capture_output=True, text=True, timeout=120, check=False)
        if proc.returncode:
            _reject("bounded JS parser failed: " + proc.stderr[-160:])
        parsed = json.loads(proc.stdout)
        if (parsed.get("schema") != "cora-js-static-source/1"
                or parsed.get("commit") != commit
                or parsed.get("authority") != "NONE"
                or parsed.get("runtimeObserved") is not False
                or not isinstance(parsed.get("syntaxErrors"), list)
                or not isinstance(parsed.get("imports"), list)
                or not isinstance(parsed.get("unknown"), list)
                or parsed.get("scope") != "PARSED_ESM_ONLY_DYNAMIC_AND_RUNTIME_UNKNOWN"):
            _reject("invalid bounded JS source parser output")
        js_candidates = parsed
    upstream_paths = upstream_paths or {}
    if any(name not in {x["source_repo"] for x in doc["method_links"]} for name in upstream_paths):
        _reject("unbound upstream checkout")
    transfer = []
    for link in doc["method_links"]:
        status = "FOREIGN_GIT_SOURCE_UNVERIFIED"
        if link["source_repo"] in upstream_paths:
            upstream = Path(upstream_paths[link["source_repo"]]).resolve(strict=True)
            if not upstream.is_dir():
                _reject("missing upstream Git checkout")
            try:
                observed_type = git(upstream, "cat-file", "-t", link["source_commit"],
                                    max_output=128).decode().strip()
            except (ValueError, OSError):
                _reject("upstream source commit not read back")
            if observed_type != "commit":
                _reject("upstream source is not original commit object")
            status = "FOREIGN_COMMIT_READ_BACK_METHOD_ADOPTION_UNATTESTED"
        transfer.append({
        "id": link["id"], "kind": link["kind"],
        "source_repo": link["source_repo"], "source_commit": link["source_commit"],
        "target_owner": link["target_owner"], "target_commit": commit,
        "source_reference": link["source_reference"],
        "state": status
    })
    result = {
        "schema": SCHEMA, "commit": commit, "tree": git(repo, "rev-parse", commit + "^{tree}").decode().strip(),
        "target_repo": doc["target_repo"],
        "target_name_scope": "CALLER_DECLARED_UNAUTHENTICATED",
        "profile_sha256": hashlib.sha256(
            Path(profile).read_bytes()).hexdigest(),
        "owners": doc["owners"], "source_process": suite,
        "evidence": evidence, "method_links": transfer,
        "js_import_graph": js_candidates,
        "source_status": ("DEBT_BLOCKED" if (
            suite["status"] == "DEBT_BLOCKED" or
            (isinstance(js_candidates, dict) and js_candidates["syntaxErrors"]))
            else "SOURCE_PARTIAL_NOT_CONFIGURED" if
            suite["status"] == "SOURCE_PARTIAL_NOT_CONFIGURED"
            else "PASS_SCOPED_GIT_SOURCE_ONLY"),
        "behavior_status": "BLOCKED_EXTERNAL",
        "crossrepo_runtime_status": "BLOCKED_EXTERNAL",
        "governed_status": "BLOCKED_EXTERNAL",
        "authorization": "NONE",
        "excluded": ["target execution", "host rights", "reviewer identity",
                     "dynamic callers", "real user acceptance", "release permission"]
    }
    if doc["schema"] == "cora-portable-target/2":
        # R1-R4 remains target-owned with no authority of its own.
        result["gold"] = bridge_gold(repo, commit, doc, evidence)
        if native_probe is not None:
            native = replay_native(repo, native_probe)
            if native["commit"] != commit or native["target_repo"] != doc["target_repo"]:
                _reject("native runner receipt does not match exact target identity")
            matches = [x for x in result["gold"]["claims"]
                       if (x["id"] == native["claim_id"]
                           and x["oracle_path"] == native["oracle_path"]
                           and x["oracle_sha256"] == native["oracle_sha256"])]
            if len(matches) != 1 or matches[0]["scope"] != "BEHAVIOR":
                _reject("native subprocess does not bind to one behavioral claim")
            # Runtime claim comes from an opt-in local subprocess. Archived
            # logs and hashes alone cannot independently authenticate the host.
            matches[0]["local_runner"] = native
            result["gold"]["native_local_runner_probes"] = 1
            result["gold"]["digest"] = domain_hash(
                "CORA:portable-gold-bridge:1",
                {k: v for k, v in result["gold"].items() if k != "digest"})
            result["native_gold"] = native
    elif native_probe is not None:
        _reject("native runner correlation requires v2 target-owned Gold profile")
    if observation is not None:
        from .workflow_rationalization import observe_workflow
        result["aoa_observation"] = observe_workflow(repo, commit, *observation)
        result["aoa_gold_links"] = _aoa_gold_links(result)
        result["aoa_dependency_index"] = _aoa_dependency_index(result)
    result["receipt_digest"] = domain_hash("CORA:portable-one-run:1", result)
    return result



def _aoa_gold_links(result):
    """Reuse the already verified target-owned Gold bridge; never promote claims."""
    observation = result["aoa_observation"]
    witnesses = {w["id"]: w for w in observation.get("continuation", {}).get("witnesses", [])}
    approved = observation["approved_results"]
    links = []
    for claim in result.get("gold", {}).get("claims", []):
        ident = claim["oracle_id"]
        observed = approved.get(ident)
        exact_path = (claim["oracle_path"] in witnesses.get(ident, {}).get("dependencies", [])
                      and claim["oracle_path"] != observation["context"]["workflow"])
        state = ("NO_APPROVED_EVENT" if observed is None else
                 "DECLARED_ID_AND_ORACLE_PATH_MATCH_UNATTESTED" if exact_path else
                 "DECLARED_ID_ONLY_NO_SOURCE_EVENT")
        links.append({"claim_id": claim["id"], "oracle_id": ident, "relation": state,
                      "reported_result": observed, "claim_proven": False})
    return {"schema": "cora-aoa-gold-link/1", "links": links,
            "gold_digest": result.get("gold", {}).get("digest"),
            "observation_receipt_sha256": observation["receipt_sha256"],
            "scope": "DECLARED_CORRELATION_NOT_ORACLE_EQUIVALENCE", "authorization": "NONE"}


def _aoa_dependency_index(result):
    """Conservative potential edges from the existing parsed ESM source graph."""
    observation = result["aoa_observation"]
    graph = result["js_import_graph"]
    edges = {}
    if isinstance(graph, dict):
        for edge in graph.get("candidateEdges", []):
            if (edge.get("status") == "RESOLVED_EXACT_COMMITTED_GIT_PATH"
                    and valid_path(edge.get("path")) and valid_path(edge.get("candidate"))):
                edges.setdefault(edge["path"], set()).add(edge["candidate"])
    from .reticulum import MAX_WITNESSES
    by_id = {w["id"]: dict(w, dependencies=list(w["dependencies"]))
             for w in observation.get("continuation", {}).get("witnesses", [])}
    # Flat TAP has no event source path. Reuse the already validated target
    # Gold oracle/owner declarations, not title matching or another registry.
    declared_gold_ids = set()
    for claim in result.get("gold", {}).get("claims", []):
        ident = claim["oracle_id"]
        if claim["scope"] == "EXTERNAL" or ident not in observation.get("approved_results", {}):
            continue
        paths = {claim["oracle_path"], claim["source_path"], observation["context"]["workflow"]}
        witness = by_id.setdefault(ident, {"id": ident, "dependencies": [],
            "revision": observation["context"]["commit"], "scope": "TARGET_RUNTIME"})
        witness["dependencies"] = sorted(set(witness["dependencies"]) | paths)
        declared_gold_ids.add(ident)
    witnesses = [by_id[k] for k in sorted(by_id)]
    rows, partial = [], len(witnesses) > MAX_WITNESSES
    for witness in ([] if partial else witnesses):
        reached = set(witness["dependencies"])
        pending = list(sorted(reached))
        exceeded = False
        while pending and not exceeded:
            for path in sorted(edges.get(pending.pop(), ())):
                if path not in reached:
                    if len(reached) >= 512:
                        exceeded = True
                        break
                    reached.add(path)
                    pending.append(path)
        # A partial cut cannot justify reuse; retain direct paths on overflow.
        partial |= exceeded
        rows.append(dict(witness, dependencies=sorted(set(witness["dependencies"]) if exceeded else reached)))
    return {"schema": "cora-aoa-dependency-index/1", "witnesses": rows,
            "scope": "DECLARED_GOLD_AND_POTENTIAL_STATIC_PATHS_NOT_RUNTIME_CAUSALITY",
            "declared_gold_ids": sorted(declared_gold_ids),
            "static_graph_observed": isinstance(graph, dict), "bound_exceeded": partial,
            "no_hit": "REQUIRES_REVALIDATION", "authorization": "NONE"}


def render_portable_html(result: dict) -> str:
    """Deterministic, escaped, offline and read-first, not an approval surface."""
    def esc(v: object) -> str:
        return html.escape(str(v), quote=True)
    lines = ["<!doctype html><html lang='en'><meta charset='utf-8'>",
             "<meta name='viewport' content='width=device-width'>",
             "<title>CORA portable source dossier</title>",
             "<style>body{font:16px system-ui;max-width:850px;margin:3em auto;padding:1em}"
             "li{margin:.55em 0}code{overflow-wrap:anywhere}</style>",
             "<main><h1>CORA portable source dossier</h1>",
             "<p>Source evidence only; independent product acceptance BLOCKED_EXTERNAL.</p>",
             "<h2>Target and revision</h2><p><code>",
             esc(result["target_repo"]), " @ ", esc(result["commit"]), "</code></p>",
             "<h2>What ran</h2><ul>"]
    for method in result["source_process"]["results"]:
        lines.append("<li>" + esc(method["method"]) + ": " + esc(method["status"]) + "</li>")
    lines += ["</ul><h2>Retained evidence (not execution proof)</h2><ul>"]
    for item in result["evidence"]:
        lines.append("<li>" + esc(item["id"]) + ": " + esc(item["state"]) + "</li>")
    lines += ["</ul><h2>External method relations</h2><ul>"]
    for item in result["method_links"]:
        lines.append("<li>" + esc(item["id"]) + ": " + esc(item["state"]) + "</li>")
    if "gold" in result:
        bridge = result["gold"]
        lines += ["</ul><h2>Gold R1-R4 claim-to-native-witness trace</h2>",
                  "<p>Git/oracle and retained bytes only; no verified native execution.</p>",
                  "<ul>"]
        for claim in bridge["claims"]:
            lines.append("<li><strong>" + esc(claim["id"]) + "</strong> "
                         + esc(claim["claim"]) + " | " + esc(claim["scope"])
                         + " | owner " + esc(claim["owner_id"])
                         + " | oracle " + esc(claim["oracle_path"])
                         + " | " + esc(claim["status"]) + "</li>")
        if "native_gold" in result:
            run = result["native_gold"]
            lines.append("<li>Native local run / " + esc(run["claim_id"])
                         + " / " + esc(run["report_status"])
                         + " / " + esc(run["commit"])
                         + " / Host identity UNATTESTED</li>")
        lines += ["</ul><p>Goal: " + esc(bridge["goal"]) + " — "
                  + esc(bridge["goal_status"]) + "</p>",
                  "<p>Bound witnesses: " + esc(bridge["native_witnesses_bound"])
                  + "; verified retained bytes: "
                  + esc(bridge["native_witness_bytes_verified"]) + "</p>",
                  "<ul>"]
    if "aoa_observation" in result:
        aoa = result["aoa_observation"]
        lines += ["</ul><h2>AoA retained observation (not a vote)</h2><ul>",
                  "<li>Observed failures: " + esc(aoa["observed_failure_count"]) + "</li>",
                  "<li>Status: " + esc(aoa["status"]) + "</li>",
                  "<li>Observer: " + esc(aoa["observer"]) + "</li>"]
        for link in result["aoa_gold_links"]["links"]:
            lines.append("<li>" + esc(link["claim_id"]) + ": " + esc(link["relation"]) + "</li>")
    lines += ["</ul><h2>Unclosed gates</h2><p>Browser, human acceptance, host,",
              "foreign source readback and release remain BLOCKED_EXTERNAL.</p>",
              "<p>Authorization: NONE. Dynamic and non-Python callers: UNKNOWN.</p>",
              "</main></html>\n"]
    return "".join(lines)


def verify_portable(repo: Path, receipt: dict, profile: Path, *,
                    evidence_dir: Path | None = None,
                    html_page: str | None = None, parse_js: bool = False,
                    upstream_paths: dict[str, Path] | None = None,
                    native_probe: Path | None = None,
                    observation: tuple[dict, bytes | None] | None = None) -> bool:
    if not isinstance(receipt, dict) or receipt.get("schema") != SCHEMA:
        _reject("wrong report schema")
    fresh = run_portable(repo, receipt.get("commit", ""), profile,
                         evidence_dir=evidence_dir, parse_js=parse_js,
                         upstream_paths=upstream_paths,
                         native_probe=native_probe, observation=observation)
    if (fresh != receipt or ("aoa_observation" in fresh and
            domain_hash("CORA:portable-one-run:1", fresh) != domain_hash("CORA:portable-one-run:1", receipt))):
        _reject("Git/source/profile/receipt replay mismatch")
    if html_page is not None and render_portable_html(fresh) != html_page:
        _reject("HTML mismatch")
    return True


def verify_coordination_gate(receipt: dict, expected: dict, *, stage: str) -> dict:
    """Optional coordinator readback binding, not a write gate installed in a host.

    The caller must independently obtain expected from trusted Git/host reads, not
    derive it from receipt. No new permission, test, merge, or acceptance follows.
    A coordinator is a target-owned programme service, not a CORA dependency.
    """
    fields = {'schema', 'authority', 'coordinator', 'coordinator_head', 'target',
              'operation', 'base', 'ref', 'tree', 'effect', 'stage', 'external',
              'method_head', 'prompt_sha256', 'plan_sha256'}
    if type(receipt) is not dict or type(expected) is not dict or set(receipt) != fields or set(expected) != fields:
        _reject('coordination envelope fields')
    if receipt != expected or type(receipt['authority']) is not int or receipt['authority'] != 0:
        _reject('coordination independent readback mismatch')
    if receipt['schema'] != 'cora-coordination/1' or receipt['external'] != 'BLOCKED_EXTERNAL':
        _reject('coordination boundary')
    if stage not in ('PREPARED', 'RECONCILED') or receipt['stage'] != stage:
        _reject('coordination stage')
    if any(not isinstance(receipt[k], str) or not TARGET.fullmatch(receipt[k]) for k in ('coordinator', 'target')) or receipt['coordinator'] == receipt['target']:
        _reject('coordination identity')
    if not isinstance(receipt['operation'], str) or not re.fullmatch(r'[0-9a-f]{32}', receipt['operation']):
        _reject('coordination operation')
    if not isinstance(receipt['ref'], str) or not receipt['ref'].startswith('refs/heads/') or not receipt['ref'].endswith('/' + receipt['operation']) or not re.fullmatch(r'refs/heads/[A-Za-z0-9_/-]+',receipt['ref']) or '//' in receipt['ref']:
        _reject('coordination ref')
    if not all(_sha(receipt[k]) for k in ('coordinator_head','method_head','base','tree')) or len(receipt['base']) != len(receipt['tree']):
        _reject('coordination Git identity')
    if not all(isinstance(receipt[k],str) and re.fullmatch(r'[0-9a-f]{64}', receipt[k]) for k in ('prompt_sha256','plan_sha256')):
        _reject('coordination digest')
    if (stage == 'PREPARED' and receipt['effect'] is not None) or (stage == 'RECONCILED' and (not _sha(receipt['effect']) or len(receipt['effect']) != len(receipt['base']))):
        _reject('coordination effect')
    return {'status':'PASS_SCOPED_BINDING','stage':stage,'authority':0,'external':'BLOCKED_EXTERNAL'}


def verify_project_prompt(canonical: bytes, installed: bytes, *, canonical_sha256: str, composed_sha256: str) -> dict:
    """Bind exact prompt bytes to independently obtained owner digests, not authority.

    The caller owns provenance and semantic review; never derive expected digests
    from installed bytes. No adapter content is returned or required by CORA.
    """
    if type(canonical) is not bytes or type(installed) is not bytes or not canonical:
        _reject('project prompt bytes')
    if hashlib.sha256(canonical).hexdigest() != canonical_sha256:
        _reject('canonical prompt digest')
    if hashlib.sha256(installed).hexdigest() != composed_sha256:
        _reject('composed prompt digest')
    if installed != canonical:
        prefix = canonical + b'\n\n'
        if not installed.startswith(prefix) or not installed[len(prefix):].strip():
            _reject('project prompt prefix')
    return {'status': 'PASS_SCOPED_BINDING', 'canonical_sha256': canonical_sha256,
            'composed_sha256': composed_sha256, 'authority': 0, 'external': 'BLOCKED_EXTERNAL'}
