"""Single-run CORA source assurance + honest execution HTML.

The existing process-run is the only owner of source method execution.
The original maturity_atlas is the only owner of CORA's 71-command catalog.
Neither a source method receipt nor an opt-in unittest exit authenticates product
behavior, a third-party review, or a release.
"""
from __future__ import annotations

import ast
import copy
import inspect
import hashlib
import html
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

from .evidence import domain_hash
from . import __version__
from .process_bounds import run_bounded
from .git_snapshot import git, snapshot
from .maturity_atlas import build_atlas, render_html
from .process_suite import (run_suite, verify_suite, IMPLEMENTED, process_catalog,
                            universal_capability_plan, verify_universal_capability_plan)
from .reticulum import assess_cut, ordered_cut, value_cut, EXTERNAL, MODEL
from .synergy import unified_assurance

SCHEMA = "cora-one-run/1"
DOD = ".cora/contracts/dod/one-run-dod.json"
HTML_MARKER = "CORA ONE-RUN | EXECUTION-BOUNDED"
SHA = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})\Z")
STATUS_MAP = {
    "EXECUTED_SCOPED": "EXECUTED_SCOPED",
    "REUSED_SCOPED_FROM_HOLISTIC": "REUSED_SCOPED",
    "DEBT_BLOCKED": "BLOCKED",
    "NOT_RUN_REQUIRES_FOCUS": "NOT_RUN",
}
OUTCOMES = {"EXECUTED_SCOPED", "REUSED_SCOPED", "FAIL", "BLOCKED",
            "NOT_RUN", "RUN_REPORTED_UNATTESTED"}
# Static AST attribution is deliberately narrow: a dynamic dispatch refactor
# must fail closed, not silently produce an apparently complete owner inventory.
# The actual dispatch remains the single source; no duplicate method-owner list.
def _method_files() -> dict[str, str]:
    """Single source of owner identity: actual run_suite callable dispatch."""
    tables = [n.value for n in ast.walk(ast.parse(inspect.getsource(run_suite)))
              if isinstance(n, ast.Assign) and any(
                  isinstance(t, ast.Name) and t.id == "sources" for t in n.targets)]
    if len(tables) != 1 or not isinstance(tables[0], ast.Dict):
        raise ValueError("source method dispatch not statically attributable")
    try:
        owners = {k.value: "src/" + run_suite.__globals__[v.body.func.id].__module__.replace(".", "/") + ".py"
                  for k, v in zip(tables[0].keys, tables[0].values)}
    except (AttributeError, KeyError, TypeError) as exc:
        raise ValueError("unattributable source executor") from exc
    if (set(owners) != set(IMPLEMENTED['full']) or len(owners) != len(tables[0].keys)
            or any(not p.startswith('src/cora/') or p.count('/') != 2 for p in owners.values())):
        raise ValueError("missing or non-CORA source method owner")
    return owners


METHOD_FILES = _method_files()
# Pinned topology commitment to the canonical Git DoD; no second graph owner.
ONE_RUN_DOD_GRAPH = "427a0fd1404765be6fe39b62b03584ed0d6955209dc6af6c724f91c987c1cc80"

# A bounded, exact-source allowlist: no target scripts, scanners, model calls,
# installations or effectful CLI routes are eligible for default execution.
# Other routes are still represented in the 71-row noncompensatory census.
_SAFE_CLI = ("version", "process-list", "snapshot")
_CLI_PROBE_BUDGET = 2 * 1024 * 1024
_CLI_PROBE_TIMEOUT = 15


def _cli_frontier_at_revision(repo: Path, sha: str) -> bool:
    """Old Git histories and receipts retain their pre-frontier source semantics."""
    return bool(git(repo, "ls-tree", "--name-only", sha,
                    ".cora/contracts/dod/post94-cli-behavior-dod.json").strip())


def _universal_at_revision(repo: Path, sha: str) -> bool:
    """Historical receipts without the new contract retain original semantics."""
    try:
        raw = git(repo, "show", sha + ":.cora/contracts/dod/post94-cli-behavior-dod.json",
                  max_output=128 * 1024)
    except subprocess.CalledProcessError:
        return False
    doc = json.loads(raw)
    contract = doc.get("universal_orchestration")
    if contract is None:
        return False
    if (not isinstance(contract, dict) or
            contract.get("schema") != "cora-universal-capability-orchestrator-dod/1" or
            contract.get("authority") != "NONE" or
            contract.get("source_counts") != {
                "native_cli_declarations": 71,
                "external_candidates": 10,
                "addressable_capabilities": 81}):
        raise ValueError("original Git universal orchestration contract drift")
    return True


def _cli_expected_output(command: str, repo: Path, sha: str) -> bytes:
    """Independent direct owner oracle, not a claim of external runtime proof."""
    if command == "version":
        return (__version__ + "\n").encode("ascii")
    if command == "process-list":
        value = process_catalog()  # PR94 default must NOT probe upstream tools.
    elif command == "snapshot":
        value = snapshot(repo, sha)
    else:
        raise ValueError("unsafe or unregistered operational CLI oracle")
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=True) + "\n").encode("ascii")


def run_cli_capabilities(repo: Path, sha: str, capabilities: list[dict]) -> list[dict]:
    """Record every command, execute only three read-only owner operations.

    All effects are scoped to an already executing local CORA Python runtime.
    Local process execution/exit cannot authenticate an external host or owner.
    """
    if (not isinstance(capabilities, list) or len(capabilities) != 71
            or len({x.get("command") for x in capabilities if isinstance(x, dict)}) != 71):
        raise ValueError("CORA CLI census is not exactly 71 unique routes")
    names = {x["command"] for x in capabilities}
    if not set(_SAFE_CLI) <= names:
        raise ValueError("bounded operational owner missing from CLI catalog")
    src = Path(__file__).resolve().parents[1]
    # No inherited host tokens, arbitrary PYTHONPATH, caller cwd or shell.
    env = {"PATH": os.environ.get("PATH", ""), "PYTHONPATH": str(src),
           "PYTHONNOUSERSITE": "1", "PYTHONDONTWRITEBYTECODE": "1"}
    records = []
    for name in sorted(names):
        row = {"command": name, "commit": sha, "state": "BLOCKED",
               "reason": "NO_DECLARED_BOUNDED_OPERATIONAL_ADAPTER",
               "returncode": None, "stdout_sha256": None,
               "scope": "LOCAL_SOURCE_CLI_EXIT_NOT_INDEPENDENT_RUNTIME",
               "authority": "NONE"}
        if name in _SAFE_CLI:
            args = [name] + ([str(repo), "--revision", sha] if name == "snapshot" else [])
            try:
                run = run_bounded([sys.executable, "-m", "cora.cli", *args],
                                  cwd=src, env=env, timeout=_CLI_PROBE_TIMEOUT,
                                  max_output=_CLI_PROBE_BUDGET)
                expected = _cli_expected_output(name, repo, sha)
                if run.returncode == 0 and run.stdout == expected:
                    row.update(state="RUN_REPORTED_UNATTESTED", reason="BOUNDED_READ_ONLY_EXIT_ZERO",
                               returncode=0, stdout_sha256=hashlib.sha256(run.stdout).hexdigest())
                else:
                    row.update(state="FAIL", reason="EXIT_OR_OUTPUT_ORACLE_MISMATCH",
                               returncode=run.returncode)
            except (OSError, ValueError, subprocess.TimeoutExpired):
                row["reason"] = "BOUNDED_PROCESS_UNAVAILABLE_OVERFLOW_OR_TIMEOUT"
        records.append(row)
    verify_cli_capabilities(repo, sha, capabilities, records)
    return records


def verify_cli_capabilities(repo: Path, sha: str, capabilities: list[dict],
                            rows: list[dict]) -> bool:
    if (not isinstance(rows, list) or len(rows) != 71
            or not isinstance(capabilities, list) or len(capabilities) != 71):
        raise ValueError("missing or surplus per-command operational rows")
    names = sorted(x["command"] for x in capabilities)
    if (len(set(names)) != 71 or set(_SAFE_CLI) - set(names)
            or [x.get("command") for x in rows if isinstance(x, dict)] != names):
        raise ValueError("CLI census diverged from canonical catalog")
    required = {"command", "commit", "state", "reason", "returncode",
                "stdout_sha256", "scope", "authority"}
    for row in rows:
        if (not isinstance(row, dict) or set(row) != required or row["commit"] != sha
                or row["authority"] != "NONE" or
                row["scope"] != "LOCAL_SOURCE_CLI_EXIT_NOT_INDEPENDENT_RUNTIME"):
            raise ValueError("CLI row malformed or source/authority forged")
        name = row["command"]
        if name not in _SAFE_CLI:
            if (row["state"] != "BLOCKED" or
                    row["reason"] != "NO_DECLARED_BOUNDED_OPERATIONAL_ADAPTER" or
                    row["returncode"] is not None or row["stdout_sha256"] is not None):
                raise ValueError("unexecuted CLI or effectful route promoted to PASS")
        elif row["state"] == "RUN_REPORTED_UNATTESTED":
            expected = hashlib.sha256(_cli_expected_output(name, repo, sha)).hexdigest()
            if (row["reason"] != "BOUNDED_READ_ONLY_EXIT_ZERO" or
                    row["returncode"] != 0 or row["stdout_sha256"] != expected):
                raise ValueError("bounded operational result differs from source oracle")
        elif (row["state"] == "FAIL" and
              row["reason"] == "EXIT_OR_OUTPUT_ORACLE_MISMATCH" and
              type(row["returncode"]) is int and row["stdout_sha256"] is None):
            pass  # A failed observation cannot establish operational PASS.
        elif (row["state"] == "BLOCKED" and
              row["reason"] == "BOUNDED_PROCESS_UNAVAILABLE_OVERFLOW_OR_TIMEOUT" and
              row["returncode"] is None and row["stdout_sha256"] is None):
            pass
        else:
            raise ValueError("unknown operational CLI state or forged PASS")
    return True


def _original_dod(repo: Path, sha: str) -> dict:
    data = json.loads(git(repo, "show", sha + ":" + DOD, max_output=128 * 1024))
    nodes = data.get("nodes")
    if (data.get("schema") != "cora-one-run-dod/1"
            or data.get("authority") != "NONE"
            or data.get("source_goal") != "G_ONE_RUN_SOURCE"
            or data.get("global_goal") != "G_ONE_RUN_PRODUCT"
            or not isinstance(nodes, list) or len(nodes) != 27
            or len({n.get("id") for n in nodes}) != len(nodes)):
        raise ValueError("one-run original Git DoD identity drift")
    topology = sorted((n["id"], n["scope"], n["depends_on"]) for n in nodes)
    if domain_hash("CORA:one-run-dod-graph:1", topology) != ONE_RUN_DOD_GRAPH:
        raise ValueError("one-run mandatory DoD edge/scope drift")
    if any(n["id"].startswith("E_") and n.get("witness_paths") for n in nodes):
        raise ValueError("external DoD promoted from source")
    if len(ordered_cut(nodes, "G_ONE_RUN_PRODUCT")) != len(nodes):
        raise ValueError("orphan one-run DoD nodes")
    m = data.get("metrics", {})
    if (m.get("commands_declared") != 71 or m.get("safe_source_method_count") != 8
            or m.get("min_seeded_cases") != 100000
            or m.get("positive_control_families") != 2
            or m.get("negative_fault_families") != 30
            or m.get("max_oracle_disagreements") != 0
            or m.get("max_unsafe_promotions") != 0
            or m.get("publication_authorized") is not False):
        raise ValueError("one-run quantitative DoD drift")
    assessed = assess_cut(nodes, "G_ONE_RUN_PRODUCT",
                          {n["id"]: MODEL for n in nodes if n["id"].startswith("L_")})
    if (assessed["states"]["G_ONE_RUN_SOURCE"] != MODEL
            or assessed["status"] != EXTERNAL
            or assessed["authorization"] != "NONE"):
        raise ValueError("one-run DoD cannot become external PASS")
    return {"nodes": len(nodes), "gates": {
        "G_EXECUTION": assessed["states"]["G_EXECUTION"],
        "G_PRESENTATION": assessed["states"]["G_PRESENTATION"],
        "G_SOURCE_REPLAY": assessed["states"]["G_SOURCE_REPLAY"],
        "G_ONE_RUN_SOURCE": assessed["states"]["G_ONE_RUN_SOURCE"],
        "G_GOVERNED_ONE_RUN": assessed["states"]["G_GOVERNED_ONE_RUN"],
        "G_ONE_RUN_PRODUCT": assessed["states"]["G_ONE_RUN_PRODUCT"]},
        "checklist": data["checklist"], "goal": assessed["status"],
        "authority": "NONE", "source_level": "SOURCE_MODEL_NOT_EXECUTION_PROOF"}


def _is_cora(repo: Path, sha: str) -> bool:
    try:
        raw = git(repo, "show", sha + ":cora.ontology.json", max_output=64 * 1024)
        ontology = json.loads(raw)
        return isinstance(ontology, dict) and "cora" in str(ontology).lower() and (
            git(repo, "cat-file", "-e", sha + ":" + DOD, max_output=1024) == b"")
    except (ValueError, KeyError, subprocess.CalledProcessError):
        return False


ROW_FIELDS = {"id", "state", "source_state", "source", "commit",
              "source_digest", "reason", "elapsed_ms", "timing_basis",
              "proof_scope", "authority"}


def validate_execution_row(row: dict) -> bool:
    """Bounded semantic grammar also used by the 100k mutation verifier.

    Structural validity is not execution provenance; verify_one additionally
    compares these fields to an independently recomputed original-Git report.
    """
    if not isinstance(row, dict) or set(row) != ROW_FIELDS:
        raise ValueError("execution row missing, duplicate or unknown fields")
    name = row["id"]
    raw = row["source_state"]
    state = row["state"]
    elapsed = row["elapsed_ms"]
    timing = row["timing_basis"]
    digest = row["source_digest"]
    if (METHOD_FILES != _method_files() or name not in METHOD_FILES
            or row["source"] != METHOD_FILES[name]
            or not isinstance(row["commit"], str) or not SHA.fullmatch(row["commit"])
            or raw not in STATUS_MAP or state != STATUS_MAP[raw]
            or state not in OUTCOMES
            or row["proof_scope"] != "GIT_SOURCE_METHOD_NOT_PRODUCT_BEHAVIOR"
            or row["authority"] != "NONE"
            or (digest is not None and (
                not isinstance(digest, str) or
                not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", digest)))
            or (elapsed is not None and (
                type(elapsed) is not int or not 0 <= elapsed <= 3600000))
            or timing not in ("DIRECT_METHOD_EXECUTION",
                              "SHARED_HOLISTIC_INVOCATION",
                              "REUSED_NOT_INDEPENDENTLY_TIMED",
                              "SOURCE_METHOD_UNAVAILABLE", "NOT_INVOKED")):
        raise ValueError("invalid execution row or unauthorized status promotion")
    if (state == "EXECUTED_SCOPED" and (
            elapsed is None or timing != "DIRECT_METHOD_EXECUTION"
            or row["reason"] is not None)
            or state == "REUSED_SCOPED" and (
                timing not in ("SHARED_HOLISTIC_INVOCATION", "REUSED_NOT_INDEPENDENTLY_TIMED")
                or (timing == "REUSED_NOT_INDEPENDENTLY_TIMED" and elapsed is not None)
                or (timing == "SHARED_HOLISTIC_INVOCATION" and elapsed is None)
                or row["reason"] is not None)
            or state == "NOT_RUN" and (
                elapsed is not None or timing != "NOT_INVOKED" or digest is not None)
            or state == "BLOCKED" and (
                not isinstance(row["reason"], str) or not row["reason"]
                or timing != "SOURCE_METHOD_UNAVAILABLE"
                and timing != "DIRECT_METHOD_EXECUTION")):
        raise ValueError("execution timing or error cannot be laundered")
    return True


def validate_execution_rows(rows: list[dict], *, expected_commit: str | None = None) -> bool:
    if not isinstance(rows, list) or len(rows) > 8:
        raise ValueError("bounded one-run source methods only")
    if len({x.get("id") for x in rows if isinstance(x, dict)}) != len(rows):
        raise ValueError("duplicate source method observation")
    if not all(validate_execution_row(x) for x in rows):
        raise ValueError("unverifiable execution rows")
    if expected_commit is not None and (
            not SHA.fullmatch(expected_commit) or
            any(row["commit"] != expected_commit for row in rows)):
        raise ValueError("cross-commit execution evidence rejected")
    return True


def _row(method: dict, commit: str) -> dict:
    raw = method["status"]
    if raw not in STATUS_MAP or method["method"] not in METHOD_FILES:
        raise ValueError("unknown or unclassifiable source method")
    status = STATUS_MAP[raw]
    elapsed = method.get("elapsed_ms")
    timing = method.get("timing_basis")
    if (elapsed is not None and (type(elapsed) is not int or not 0 <= elapsed <= 3600000)
            or timing not in ("DIRECT_METHOD_EXECUTION",
                              "SHARED_HOLISTIC_INVOCATION",
                              "REUSED_NOT_INDEPENDENTLY_TIMED",
                              "SOURCE_METHOD_UNAVAILABLE", "NOT_INVOKED")
            or (raw == "REUSED_SCOPED_FROM_HOLISTIC" and
                timing not in ("SHARED_HOLISTIC_INVOCATION",
                               "REUSED_NOT_INDEPENDENTLY_TIMED"))
            or (status == "NOT_RUN" and elapsed is not None)
            or (status == "EXECUTED_SCOPED" and elapsed is None)
            or (status == "BLOCKED" and method.get("reason") is None)):
        raise ValueError("missing, forged or misleading activity measurement")
    row = {
        "id": method["method"], "state": status, "source_state": raw,
        "source": METHOD_FILES[method["method"]], "commit": commit,
        "source_digest": method.get("source_digest"),
        "reason": method.get("reason"),
        "elapsed_ms": elapsed,
        "timing_basis": timing,
        "proof_scope": "GIT_SOURCE_METHOD_NOT_PRODUCT_BEHAVIOR",
        "authority": "NONE",
    }
    validate_execution_row(row)
    return row


def _self_tests(repo: Path, *, enabled: bool, timeout: int) -> dict:
    record = {
        "id": "cora_unittest_suite", "state": "NOT_RUN",
        "reason": "EXPLICIT_OPT_IN_REQUIRED",
        "returncode": None, "elapsed_ms": None, "test_count": None,
        "log_sha256": None, "proof_scope": "TEST_EXECUTION_UNAUTHENTICATED",
        "authority": "NONE",
    }
    if not enabled:
        return record
    start = time.monotonic()
    # Never pass CI API/identity tokens to opt-in executing test code.
    protected = {"GITHUB_TOKEN", "GH_TOKEN", "ACTIONS_RUNTIME_TOKEN",
                 "ACTIONS_ID_TOKEN_REQUEST_TOKEN", "GITHUB_APP_TOKEN"}
    child_env = {k: v for k, v in os.environ.items()
                 if k not in protected and not k.startswith("ACTIONS_ID_TOKEN_REQUEST_")}
    try:
        proc = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-q"],
            cwd=repo, capture_output=True, timeout=timeout, check=False,
            env=child_env)
        out = (proc.stdout + b"\n" + proc.stderr)[-200_000:]
        code = proc.returncode
        reason = "EXIT_ZERO_NOT_INDEPENDENTLY_ATTESTED" if code == 0 else "TEST_EXIT_NONZERO"
    except subprocess.TimeoutExpired as exc:
        out = ((exc.stdout or b"") + b"\n" + (exc.stderr or b""))[-200_000:]
        code, reason = 124, "TEST_TIMEOUT"
    count_match = re.search(rb"(?m)^Ran ([0-9]{1,6}) tests?\b", out)
    count = int(count_match.group(1)) if count_match else None
    record.update({
        "test_count": count,
        "state": "RUN_REPORTED_UNATTESTED" if code == 0 else "FAIL",
        "reason": reason, "returncode": code,
        "elapsed_ms": max(0, int((time.monotonic()-start)*1000)),
        "log_sha256": hashlib.sha256(out).hexdigest(),
    })
    return record


def _metrics(rows: list[dict], test: dict) -> dict:
    totals = {k: sum(x["state"] == k for x in rows) for k in OUTCOMES}
    totals["NOT_RUN"] += int(test["state"] == "NOT_RUN")
    totals["FAIL"] += int(test["state"] == "FAIL")
    totals["RUN_REPORTED_UNATTESTED"] += int(test["state"] == "RUN_REPORTED_UNATTESTED")
    return dict(sorted(totals.items()))


def _plain_receipt(report: dict) -> dict:
    result = copy.deepcopy(report)
    for row in result["results"]:
        row.pop("elapsed_ms", None)
        row.pop("timing_basis", None)
    result.pop("timing", None)
    result.pop("run_digest", None)
    result["run_digest"] = domain_hash("CORA:process-run:1", result)
    return result


def _value_next(plan: dict, source_status: str) -> dict:
    choice = plan.get('next_choice', 'REVIEW_DECLARED_OBLIGATION')
    next_id = plan['next_unresolved']
    question = plan.get('next_question')
    if source_status == 'DEBT_BLOCKED' and question is None:
        choice, next_id = 'INVESTIGATE_SOURCE_DEBT_BEFORE_IMPLEMENTATION', None
    selected = (next((r['plan'] for r in plan['alternatives']
                      if r['id'] == plan['preferred_for_investigation']), None)
                if 'alternatives' in plan else plan)
    obligation = next((r for r in selected['obligations'] if r['id'] == next_id), None) if selected else None
    instructions = {
        'REVIEW_DECLARED_OBLIGATION': 'Review the next necessary obligation before implementation.',
        'REVIEW_PREFERRED_CANDIDATE_BEFORE_IMPLEMENTATION': 'Ask the authorized coding agent to investigate the preferred route, freeze its positive and negative checks, and report unknowns before editing.',
        'CONFIRM_USER_REQUIREMENT': 'Ask the user this one unresolved requirement.',
        'INVESTIGATE_UNKNOWN_REQUIREMENTS': 'Investigate the unresolved compatibility claims before choosing a route.',
        'NO_COMPATIBLE_DECLARED_ALTERNATIVE': 'Replan the alternatives without weakening required outcomes.',
        'INCOMPLETE_WORKFLOW_SCAN': 'Resolve incomplete workflow evidence before selecting a route.',
        'MISSING_SOURCE_ANALYZER': 'Resolve the missing source analyzer before selecting a route.',
        'CHOOSE_BETWEEN_EQUAL_BOUNDED_SCORES': 'Ask the user or reviewer to resolve the tie; do not choose arbitrarily.',
        'INVESTIGATE_SOURCE_DEBT_BEFORE_IMPLEMENTATION': 'Resolve the blocked source observations in this One-Run before implementation.',
    }
    return {'choice': choice, 'obligation': next_id, 'question': question,
            'action': instructions[choice],
            'oracle': ({k: obligation[k] for k in ('outcome', 'oracle', 'falsifier', 'rollback')}
                       if obligation is not None else None)}


def _value_route(repo: Path, sha: str, contract: dict, source_status: str) -> dict:
    """Use the existing planner; project one safe next choice, never execution."""
    if not isinstance(contract, dict) or len(json.dumps(contract, ensure_ascii=True).encode()) > 2 * 1024 * 1024:
        raise ValueError("bounded value contract required")
    plan = value_cut(repo, contract)
    if plan['revision'] != sha:
        raise ValueError("value contract and One-Run revision differ")
    return {'contract': copy.deepcopy(contract), 'plan': plan,
            'next': _value_next(plan, source_status),
            'status': 'PLANNING_ONLY', 'authorization': 'NONE'}


def run_one(repo: Path, revision: str = "HEAD", *,
            process: str = "full", max_commits: int = 64,
            focus: str | None = None, execute_self_tests: bool = False,
            test_timeout: int = 240, model_stress_cases: int = 0,
            change_base: str | None = None,
            capability_intent: str | None = None,
            value_contract: dict | None = None) -> dict:
    if (type(execute_self_tests) is not bool or not 30 <= test_timeout <= 900
            or type(model_stress_cases) is not int or model_stress_cases not in (0, 100000)):
        raise ValueError("bounded and explicitly authorized test operation required")
    repo = Path(repo).resolve(strict=True)
    commit = snapshot(repo, revision)["commit"]
    tree = git(repo, "rev-parse", commit + "^{tree}").decode("ascii").strip()
    route = _value_route(repo, commit, value_contract, "PENDING") if value_contract is not None else None
    cora = _is_cora(repo, commit)
    if execute_self_tests and (not cora or
                               git(repo, "rev-parse", "HEAD").decode().strip() != commit):
        raise ValueError("opt-in self-tests require exact CORA checkout HEAD")
    proc = run_suite(repo, commit, process=process,
                     max_commits=max_commits, focus=focus, measure=True,
                     change_base=change_base)
    activities = [_row(row, commit) for row in proc["results"]]
    validate_execution_rows(activities, expected_commit=commit)
    catalog = build_atlas(repo, unified_assurance(repo, commit)) if cora else None
    dod = _original_dod(repo, commit) if cora else {
        "goal": "BLOCKED_EXTERNAL", "authority": "NONE",
        "source_level": "NO_CORA_PRODUCT_DOD_ON_TARGET", "gates": {}, "checklist": []}
    test = _self_tests(repo, enabled=execute_self_tests, timeout=test_timeout)
    if model_stress_cases:
        # Fixed finite-model suite: safe, deterministic, no physical Git mutation.
        from .one_run_stress import stress_one_run
        model = stress_one_run(100000, seed=883)
    else:
        model = {"schema": "cora-one-run-model-not-run/1", "status": "NOT_RUN",
                 "cases": 0, "reason": "EXPLICIT_OPT_IN_REQUIRED",
                 "authority": "NONE", "external": "BLOCKED_EXTERNAL"}
    metrics = _metrics(activities, test)
    excluded = sorted(set(process_catalog()["excluded_unsafe_methods"]))
    receipt = {
        "schema": SCHEMA, "commit": commit, "tree": tree,
        "profile": "SAFE_SOURCE_PLUS_OPT_IN_TESTS" if execute_self_tests else "SAFE_SOURCE",
        "process": process, "history_limit": max_commits, "focus": focus,
        "source_process": proc,
        "activities": activities, "self_tests": test,
        "model_stress": model,
        "excluded_not_run": excluded,
        "catalog": catalog, "catalog_commands_declared": len(catalog["capabilities"]) if catalog else 0,
        "catalog_commands_executed_individually": 0,
        "catalog_scope": "CORA_ORIGINAL_GIT_DECLARATIONS_NOT_71_EXECUTIONS" if catalog
                         else "NOT_APPLICABLE_NONCORA_REPOSITORY",
        "metrics": metrics,
        "dod": dod,
        "source_status": ("DEBT_BLOCKED" if proc["status"] == "DEBT_BLOCKED"
                          or model["status"] == "REFUTED"
                         else "PASS_SCOPED_WITH_UNVERIFIED_GAPS"),
        "runtime_status": test["state"],
        "global_status": "BLOCKED_EXTERNAL",
        "authorization": "NONE", "release_authorized": False,
        "replay_scope": "SOURCE_REEXECUTABLE_TIMINGS_AND_RUNTIME_EXITS_NOT_REPLAY_ATTESTED",
    }
    if catalog is not None and _cli_frontier_at_revision(repo, commit):
        receipt["cli_capability_attempts"] = run_cli_capabilities(repo, commit, catalog["capabilities"])
        receipt["catalog_commands_executed_individually"] = sum(
            row["state"] == "RUN_REPORTED_UNATTESTED" for row in receipt["cli_capability_attempts"])
        receipt["catalog_scope"] = "CORA_PINNED_CATALOG_WITH_BOUNDED_LOCAL_CLI_EXITS_NOT_PRODUCT_ACCEPTANCE"
    if catalog is not None and _universal_at_revision(repo, commit):
        receipt["universal_capability_plan"] = universal_capability_plan(
            catalog["capabilities"], commit=commit, intent=capability_intent,
            native_observations=receipt.get("cli_capability_attempts"),
            source_methods=proc["results"], source_process=proc["process"])
    elif capability_intent is not None:
        raise ValueError("universal capability planning requires original Git CORA contract")
    if route is not None:
        route['next'] = _value_next(route['plan'], receipt['source_status'])
        receipt['value_route'] = route
    receipt["receipt_digest"] = domain_hash("CORA:one-run:1", receipt)
    return receipt


def verify_one(repo: Path, receipt: dict, *, html_page: str | None = None,
               value_contract: dict | None = None) -> bool:
    if (not isinstance(receipt, dict) or receipt.get("schema") != SCHEMA
            or receipt.get("authorization") != "NONE"
            or receipt.get("release_authorized") is not False
            or receipt.get("global_status") != "BLOCKED_EXTERNAL"
            or receipt.get("replay_scope") !=
            "SOURCE_REEXECUTABLE_TIMINGS_AND_RUNTIME_EXITS_NOT_REPLAY_ATTESTED"):
        raise ValueError("one-run receipt identity/authority violation")
    # Caller intent is an independent replay input, not a claim that a
    # self-consistent receipt can supply for itself.
    if 'value_route' in receipt:
        if value_contract is None:
            raise ValueError('original value contract required')
        route = receipt['value_route']
        if not isinstance(route, dict) or route.get('contract') != value_contract:
            raise ValueError('original value contract mismatch')
    elif value_contract is not None:
        raise ValueError('requested value route missing')
    sha = receipt.get("commit")
    if not isinstance(sha, str) or not SHA.fullmatch(sha):
        raise ValueError("invalid original Git commit")
    repo = Path(repo).resolve(strict=True)
    if receipt.get("tree") != git(repo, "rev-parse", sha + "^{tree}").decode().strip():
        raise ValueError("wrong Git tree")
    plain = _plain_receipt(receipt["source_process"])
    if not verify_suite(repo, plain):
        raise ValueError("original source process replay failed")
    expected_activities = [_row(x, sha) for x in receipt["source_process"]["results"]]
    validate_execution_rows(receipt["activities"], expected_commit=sha)
    if expected_activities != receipt["activities"]:
        raise ValueError("execution outcomes or lineage have been rewritten")
    if (len({x["id"] for x in expected_activities}) != len(expected_activities)
            or receipt["source_process"]["commit"] != sha
            or receipt["process"] != plain["process"]
            or receipt["history_limit"] != plain["history_limit"]
            or receipt["focus"] != plain["focus"]):
        raise ValueError("execution identity mismatch")
    test = receipt.get("self_tests")
    if not isinstance(test, dict) or test.get("id") != "cora_unittest_suite":
        raise ValueError("missing optional-test observation")
    if (test.get("authority") != "NONE" or
            test.get("proof_scope") != "TEST_EXECUTION_UNAUTHENTICATED" or
            test.get("state") not in ("NOT_RUN", "FAIL", "RUN_REPORTED_UNATTESTED")):
        raise ValueError("forged test execution authority")
    if test["state"] == "NOT_RUN":
        if (test.get("reason") != "EXPLICIT_OPT_IN_REQUIRED" or
                any(test.get(k) is not None for k in (
                    "returncode", "elapsed_ms", "log_sha256", "test_count"))):
            raise ValueError("not-run test masked as executed")
    else:
        if (type(test.get("returncode")) is not int or
                type(test.get("elapsed_ms")) is not int or test["elapsed_ms"] < 0
                or not isinstance(test.get("log_sha256"), str)
                or len(test["log_sha256"]) != 64
                or (test["state"] == "FAIL") == (test["returncode"] == 0)
                or (test.get("test_count") is not None and
                    (type(test["test_count"]) is not int or
                     not 0 <= test["test_count"] <= 100000))):
            raise ValueError("invalid optional-test exit claim")
    if receipt.get("profile") != (
            "SAFE_SOURCE" if test["state"] == "NOT_RUN" else "SAFE_SOURCE_PLUS_OPT_IN_TESTS"):
        raise ValueError("profile and test scope inconsistent")
    if receipt.get("excluded_not_run") != sorted(process_catalog()["excluded_unsafe_methods"]):
        raise ValueError("not-run dangerous operations suppressed")
    if receipt.get("metrics") != _metrics(receipt["activities"], test):
        raise ValueError("aggregated metrics masked errors or skips")
    model = receipt.get("model_stress")
    if model is None:
        raise ValueError("model benchmark observation missing")
    if model.get("status") == "NOT_RUN":
        if model != {"schema": "cora-one-run-model-not-run/1", "status": "NOT_RUN",
                     "cases": 0, "reason": "EXPLICIT_OPT_IN_REQUIRED",
                     "authority": "NONE", "external": "BLOCKED_EXTERNAL"}:
            raise ValueError("not-run model benchmark forged")
    else:
        from .one_run_stress import stress_one_run
        if model != stress_one_run(100000, seed=883):
            raise ValueError("preseeded model benchmark is not reproducible")
    cora = _is_cora(repo, sha)
    expected_catalog = build_atlas(repo, unified_assurance(repo, sha)) if cora else None
    if cora and _cli_frontier_at_revision(repo, sha):
        observations = receipt.get("cli_capability_attempts")
        verify_cli_capabilities(repo, sha, expected_catalog["capabilities"], observations)
        if receipt.get("catalog_commands_executed_individually") != sum(
                row["state"] == "RUN_REPORTED_UNATTESTED" for row in observations):
            raise ValueError("CLI execution count does not match actual bounded observations")
    elif ("cli_capability_attempts" in receipt or
          receipt.get("catalog_commands_executed_individually") != 0):
        raise ValueError("target without CORA catalog forged CLI executions")
    if cora and _universal_at_revision(repo, sha):
        verify_universal_capability_plan(
            expected_catalog["capabilities"],
            receipt.get("universal_capability_plan"),
            native_observations=receipt.get("cli_capability_attempts"),
            source_methods=receipt["source_process"]["results"],
            source_process=receipt["source_process"]["process"])
    elif "universal_capability_plan" in receipt:
        raise ValueError("universal planner forged on old or non-CORA Git source")
    expected_dod = _original_dod(repo, sha) if cora else {
        "goal": "BLOCKED_EXTERNAL", "authority": "NONE",
        "source_level": "NO_CORA_PRODUCT_DOD_ON_TARGET", "gates": {}, "checklist": []}
    if (receipt.get("catalog") != expected_catalog or
            receipt.get("catalog_commands_declared") != (
                len(expected_catalog["capabilities"]) if expected_catalog else 0) or
            receipt.get("catalog_scope") != (
                "CORA_PINNED_CATALOG_WITH_BOUNDED_LOCAL_CLI_EXITS_NOT_PRODUCT_ACCEPTANCE"
                if cora and _cli_frontier_at_revision(repo, sha) else
                "CORA_ORIGINAL_GIT_DECLARATIONS_NOT_71_EXECUTIONS" if cora else
                "NOT_APPLICABLE_NONCORA_REPOSITORY") or
            receipt.get("dod") != expected_dod or
            receipt.get("source_status") != (
                "DEBT_BLOCKED" if plain["status"] == "DEBT_BLOCKED"
                  or model["status"] == "REFUTED"
                else "PASS_SCOPED_WITH_UNVERIFIED_GAPS") or
            receipt.get("runtime_status") != test["state"]):
        raise ValueError("one-run source catalog or DoD drift")
    if 'value_route' in receipt:
        if receipt['value_route'] != _value_route(repo, sha, value_contract, receipt['source_status']):
            raise ValueError('value route replay mismatch')
    digest = receipt.get("receipt_digest")
    unsigned = {k: v for k, v in receipt.items() if k != "receipt_digest"}
    if digest != domain_hash("CORA:one-run:1", unsigned):
        raise ValueError("one-run receipt content tampered")
    if html_page is not None and html_page != render_one_html(receipt):
        raise ValueError("one-run HTML differs from verified receipt")
    return True


def render_value_route_html(route: dict) -> str:
    safe = lambda x: html.escape(str(x), quote=True)
    plan = route['plan']
    outcome = plan.get('shared_value', plan)
    return ('<section class="panel" id="value-route"><h2>End-user value route</h2>'
            '<p>Intent: ' + safe(outcome['intent']) + '</p><p>Journey: ' + safe(outcome['journey']) +
            '</p><p>Preferred for investigation: ' + safe(plan.get('preferred_for_investigation')) +
            '</p><p>Next: ' + safe(route['next']['question'] or route['next']['action']) +
            ' · ' + safe(route['next']['obligation']) +
            '</p><p>Planning only. Native oracles remain NOT_RUN; enterprise BLOCKED_EXTERNAL; authorization NONE.</p>'
            '<details><summary>Full value plan and evidence</summary><pre>' +
            safe(json.dumps(plan, sort_keys=True, ensure_ascii=True, indent=2)) + '</pre></details></section>')


def render_one_html(receipt: dict) -> str:
    """Readable result dashboard; reuses PR31 atlas for the original 71 commands."""
    if receipt.get("schema") != SCHEMA or receipt.get("authorization") != "NONE":
        raise ValueError("unsafe one-run view")
    safe = lambda x: html.escape(str(x), quote=True)
    status = receipt["metrics"]
    metric_html = "".join(
        '<div class="metric"><b>' + str(status[key]) +
        '</b><span>' + safe(key.replace("_", " ")) + '</span></div>'
        for key in ("EXECUTED_SCOPED", "REUSED_SCOPED", "FAIL", "BLOCKED", "NOT_RUN", "RUN_REPORTED_UNATTESTED"))
    rows = []
    for item in receipt["activities"]:
        elapsed = "non misurato (riuso)" if item["elapsed_ms"] is None else str(item["elapsed_ms"]) + " ms"
        rows.append(
            '<details class="panel searchable" data-search="' +
            safe((item["id"]+" "+item["state"]+" "+str(item["reason"])).lower())+'"><summary>' +
            safe(item["id"]) + ' · <span class="state">' + safe(item["state"]) +
            '</span></summary><p>Tempo: ' + safe(elapsed) +
            ' · Fonte: <code>' + safe(item["source"]) +
            '</code></p><p class="small muted">Digest sorgente: ' + safe(item["source_digest"]) +
            ' · Prova: ' + safe(item["proof_scope"]) + ' · Motivo: ' +
            safe(item["reason"]) + '</p></details>')
    test = receipt["self_tests"]
    test_row = ('<div class="panel"><h3>Suite unittest locale (opt-in)</h3><p>Stato: <strong>' +
                safe(test["state"]) + '</strong> · ' + safe(test["reason"]) +
                '</p><p class="small">Exit code dichiarato: ' + safe(test["returncode"]) +
                ' · Durata: ' + safe(test["elapsed_ms"]) + ' ms · Test riportati: ' +
                safe(test["test_count"]) + ' · Log SHA-256: ' +
                safe(test["log_sha256"]) + '</p><p class="muted small">Un exit zero non certifica '
                'test di terzi né una release.</p></div>')
    excluded = "".join('<li><code>'+safe(x)+'</code> — NOT_RUN, azione non autorizzata</li>'
                       for x in receipt["excluded_not_run"])
    model = receipt["model_stress"]
    model_html = ('<div class="panel"><h3>Benchmark semantico pre-seeded (opt-in)</h3>'
                  '<p>Stato: <strong>' + safe(model["status"]) + '</strong> · casi: ' +
                  safe(model["cases"]) + '</p>' +
                  ('<p>Controlli positivi: ' + safe(model["positive_controls"]) +
                   ' · scenari negativi: ' + safe(model["negative_scenarios"]) +
                   ' · divergenze: ' + safe(model["oracle_disagreements"]) +
                   ' · promozioni indebite: ' + safe(model["unauthorized_promotions"]) +
                   '</p>' if model["status"] != "NOT_RUN" else
                   '<p class="small muted">Non eseguito senza --model-stress-cases 100000.</p>') +
                  '<p class="small muted">Modello finito di ricevute; zero mutazioni Git fisiche; '
                  'non certifica comportamenti runtime.</p></div>')
    gates = receipt["dod"]["gates"]
    # Same canonical order before and after json.dumps(sort_keys=True) replay.
    gate_order = ("G_EXECUTION", "G_PRESENTATION", "G_SOURCE_REPLAY",
                  "G_ONE_RUN_SOURCE", "G_GOVERNED_ONE_RUN", "G_ONE_RUN_PRODUCT")
    gate_html = "".join('<div class="gate"><strong>'+safe(name)+'</strong><span class="state">'+
                        safe(gates[name])+'</span></div>' for name in gate_order if name in gates)
    check_html = "".join('<li><strong>'+safe(c["id"])+'</strong> · '+safe(c["criterion"])+'</li>'
                         for c in receipt["dod"]["checklist"])
    practice = receipt["source_process"].get("practice_obligations")
    practice_html = ""
    if practice:
        obligations = "".join(
            '<li><strong>' + safe(x["id"]) + '</strong> · ' + safe(x["state"]) +
            ' · ' + safe(x["requirement"]) + '</li>'
            for x in practice["obligations"] if x["applicable"] is not False)
        docs = "".join('<li><code>' + safe(p) + '</code></li>'
                       for p in practice["editorial_refactor"]["surfaces"])
        practice_html = ('<section id="practices"><h3>Change obligations, not a PASS</h3>'
                         '<p>Git scope: ' + safe(practice["comparison"]) +
                         ' · BASE: ' + safe(practice.get("change_base", "NOT_DECLARED")) +
                         ' · authority: ' + safe(practice["external_approval"]) +
                         '</p><ul>' + obligations + '</ul><p>Editorial: ' +
                         safe(practice["editorial_refactor"]["state"]) +
                         '</p><ul>' + docs + '</ul></section>')
    cli_html = ""
    if "cli_capability_attempts" in receipt:
        attempts = receipt["cli_capability_attempts"]
        observed_cli = sum(x["state"] == "RUN_REPORTED_UNATTESTED" for x in attempts)
        items = "".join('<li><code>' + safe(x["command"]) + '</code> — ' +
                        safe(x["state"]) + ' · ' + safe(x["reason"]) +
                        ' · SHA256: ' + safe(x["stdout_sha256"]) + '</li>' for x in attempts)
        cli_html = ('<section id="cli-capability-attempts"><h3>CLI command outcomes</h3>'
                    '<p>' + safe(observed_cli) + ' locally reported bounded read-only CLI exits; '
                    'remaining routes BLOCKED. No host or product acceptance.</p>'
                    '<ul>' + items + '</ul></section>')
    panel = (f'<section id="run-execution"><h2>00 · Esiti realmente osservati</h2>'
             f'<p>Commit <code>{safe(receipt["commit"])}</code> · tree '
             f'<code>{safe(receipt["tree"])}</code> · processo <strong>{safe(receipt["process"])}</strong>. '
             'I risultati sorgente eseguiti, riutilizzati e non eseguiti non sono equivalenti.</p>'
             f'<div class="metrics" style="grid-template-columns:repeat(auto-fit,minmax(140px,1fr))">{metric_html}</div>'
             '<h3>Attività sorgente</h3>'+''.join(rows)+cli_html+test_row+model_html+practice_html+
             '<h3>Attività escluse / non eseguite</h3><div class="panel"><ul>'+excluded+
             '</ul></div><h3>Reticolo DoD e checklist</h3><div class="panel">'+gate_html+
             '<p class="small">Il reticolo sorgente è un modello, non prova '
             'di accettazione esterna.</p><ul>'+check_html+'</ul></div>'
             '<p class="note">71 comandi eventualmente elencati sotto = catalogo, '
             'non 71 invocazioni. Nessuna approvazione, release o esecuzione '
             'dei test target implicita.</p></section>')
    if "value_route" in receipt:
        panel += render_value_route_html(receipt["value_route"])
    atlas = receipt["catalog"]
    if atlas:
        page = render_html(atlas)
        page = page.replace(
            '<nav><a href="#overview">Panoramica</a>',
            '<nav><a href="#run-execution">Esiti del run</a><a href="#overview">Panoramica</a>', 1)
        page = page.replace('<section id="maturity">', panel+'<section id="maturity">', 1)
        page = page.replace("CORA ATLAS | SOURCE-BOUNDED",
                            HTML_MARKER + " / CORA ATLAS | SOURCE-BOUNDED")
        return page.replace(
            "Non vengono eseguiti test target, Docker o provider AI per creare questa pagina.",
            "I test opzionali eseguiti sono visibili nella sezione 00; Docker e provider AI non sono invocati automaticamente.")
    style = """<style>
:root{--ink:#0b1f3a;--paper:#f4eee5;--text:#243247;--line:#e0d7c9}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--text);
font:15px/1.6 system-ui,sans-serif}main{max-width:1150px;margin:auto;padding:35px}
header{background:var(--ink);color:white;border-radius:16px;padding:40px}
.panel,.metric{background:white;border:1px solid var(--line);border-radius:12px;padding:20px;margin:10px 0}
.metrics{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:12px}
.metric b{display:block;font-size:27px}summary{cursor:pointer;font-weight:700}
.state,.small{font-size:12px}.muted{color:#586a7b}code{overflow-wrap:anywhere}
.note{border-left:3px solid #c8892b;padding:14px;background:white}
@media(max-width:600px){main{padding:16px}header{padding:22px}}
</style>"""
    return ('<!DOCTYPE html><html lang="it"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<meta http-equiv="Content-Security-Policy" content="default-src &#39;none&#39;; '
            'style-src &#39;unsafe-inline&#39;; connect-src &#39;none&#39;; form-action &#39;none&#39;">'
            '<title>CORA · One Run</title>' + style +
            '</head><body><main><header><h1>CORA · One Run</h1><p>' +
            safe(HTML_MARKER) + ' · repository generico, senza catalogo CORA</p></header>' +
            panel + '<footer>Source-bound. Autorità: NONE. Codice target non eseguito senza opt-in.</footer>'
            '</main></body></html>')
