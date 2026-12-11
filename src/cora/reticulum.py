"""Canonical dependency/invalidations kernel shared by agent, gold and DevOps.

Graph structure is a source contract, never evidence that an obligation has
been executed, reviewed, or authorized. The same kernel accepts distinct
profile vocabularies; profile-specific validation remains with its owner.
"""
from __future__ import annotations

from .evidence import domain_hash, valid_path

MAX_NODES = 1024
MAX_WITNESSES = 2048
# The generic kernel recognizes existing node-scope vocabularies. Profile
# owners retain stricter per-profile rules and any independent trust oracle.
# An omitted scope remains valid for legacy topology-only graphs; a supplied
# misspelled scope cannot silently become a model-eligible SOURCE witness.
NODE_SCOPES = frozenset({
    "SOURCE", "EXTERNAL", "TARGET_RUNTIME", "TARGET_RUNTIME_SCOPED",
    "SOURCE_PRIOR_UNVERIFIED", "GLOBAL", "LOCAL", "INTERMEDIATE",
    "INTERNAL_DOD", "MIXED", "SOURCE_AND_BOUNDED_TARGET",
    "SOURCE_AND_TARGET", "SOURCE_AND_RUNTIME", "LOCAL_SOURCE_AND_RUNTIME",
    "AND_SOURCE_TARGET_EXTERNAL", "BEHAVIOR", "MODEL",
})
MODEL = "MODEL_ELIGIBLE_UNATTESTED"
BLOCKED = "BLOCKED_UNOBSERVED"
EXTERNAL = "BLOCKED_EXTERNAL"
REFUTED = "REFUTED"


def ordered_cut(nodes: list[dict], goal: str, *, require_all_nodes: bool = False) -> list[str]:
    """Deterministic non-compensatory reverse-derivation; no orphan promotion."""
    if type(require_all_nodes) is not bool:
        raise ValueError("invalid reticular completeness requirement")
    if not isinstance(nodes, list) or not 1 <= len(nodes) <= MAX_NODES:
        raise ValueError("bounded reticular nodes required")
    index = {}
    for node in nodes:
        if not isinstance(node, dict):
            raise ValueError("malformed reticular node")
        key, deps = node.get("id"), node.get("depends_on")
        if not isinstance(key, str) or not key or key in index:
            raise ValueError("duplicate/invalid reticular identity")
        if "scope" in node and (not isinstance(node["scope"], str)
                                or node["scope"] not in NODE_SCOPES):
            raise ValueError("unknown reticular scope")
        if (not isinstance(deps, list) or len(deps) > MAX_NODES or
            any(not isinstance(d, str) or not d for d in deps) or
            len(set(deps)) != len(deps)):
            raise ValueError("duplicate/invalid prerequisite")
        index[key] = node
    if goal not in index:
        raise ValueError("unknown reticular goal")
    order, active, seen = [], set(), set()
    # Explicit DFS frames preserve the recursive postorder without depending
    # on Python's call-stack limit (the public bound is MAX_NODES).
    active.add(goal)
    stack = [(goal, iter(index[goal]["depends_on"]))]
    while stack:
        key, deps = stack[-1]
        dep = next(deps, None)
        if dep is None:
            stack.pop()
            active.remove(key)
            seen.add(key)
            order.append(key)
            continue
        if dep in active:
            raise ValueError("reticular dependency cycle")
        if dep in seen:
            continue
        if dep not in index:
            raise ValueError("dangling reticular dependency")
        active.add(dep)
        stack.append((dep, iter(index[dep]["depends_on"])))
    if require_all_nodes and len(order) != len(index):
        raise ValueError("unreachable required reticular node")
    return order


def assess_cut(nodes: list[dict], goal: str, observations: dict[str, str], *,
               require_all_nodes: bool = False) -> dict:
    """Finite model claims never become real-world PASS or external authority."""
    order = ordered_cut(nodes, goal, require_all_nodes=require_all_nodes)
    by_id = {n["id"]: n for n in nodes}
    leaves = {k for k in order if not by_id[k]["depends_on"]}
    if not isinstance(observations, dict) or any(k not in leaves or
            v not in (MODEL, BLOCKED, REFUTED, EXTERNAL) for k, v in observations.items()):
        raise ValueError("non-leaf or invalid model observation")
    states = {}
    for key in order:
        node = by_id[key]
        if key in leaves:
            # A caller cannot certify (or authenticate rejection of) an
            # external witness by editing local model input.
            state = (EXTERNAL if node.get("scope") == "EXTERNAL" else
                     observations.get(key, BLOCKED))
        else:
            inputs = [states[p] for p in node["depends_on"]]
            # Observed negative model outcomes must remain visible at *every*
            # abstraction layer, including complete/governed global roots.
            # Still no positive promotion across any external boundary.
            state = (REFUTED if REFUTED in inputs else
                     EXTERNAL if node.get("scope") == "EXTERNAL" else
                     MODEL if inputs and all(s == MODEL for s in inputs) else BLOCKED)
        states[key] = state
    blocked = [k for k in order if k in leaves and states[k] != MODEL]
    result = {"schema": "cora-reticular-assessment/1", "goal": goal,
              "ordered_cut": order, "states": states, "blocked_leaves": blocked,
              "next_unresolved": blocked[0] if blocked else None,
              "status": states[goal],
              "proof_level": "FINITE_MODEL_UNATTESTED",
              "authorization": "NONE"}
    result["digest"] = domain_hash("CORA:reticular-assessment:1", result)
    return result


def invalidated_witnesses(witnesses: list[dict], changed_paths: list[str],
                          *, source_revision: str) -> dict:
    """Invalidate only dependencies reached by changed paths.

    A not-invalidated witness is NOT validated: exact-revision re-observation
    and the external oracle still control promotion. No globbing or deletes.
    """
    if (not isinstance(witnesses, list) or len(witnesses) > MAX_WITNESSES or
        not isinstance(changed_paths, list) or
        any(not valid_path(p) for p in changed_paths) or
        len(changed_paths) != len(set(changed_paths)) or
        not isinstance(source_revision, str) or len(source_revision) not in (40, 64) or
        any(c not in "0123456789abcdef" for c in source_revision)):
        raise ValueError("bounded exact-revision invalidation required")
    changed = set(changed_paths)
    rows, ids = [], set()
    for w in witnesses:
        if not isinstance(w, dict) or set(w) != {"id", "dependencies", "revision", "scope"}:
            raise ValueError("versioned witness dependency format required")
        key, deps = w["id"], w["dependencies"]
        if (not isinstance(key, str) or not key or key in ids or
            not isinstance(deps, list) or not 1 <= len(deps) <= 512 or
            len(set(deps)) != len(deps) or any(not valid_path(p) for p in deps) or
            w["scope"] not in ("SOURCE", "TARGET_RUNTIME", "EXTERNAL") or
            not isinstance(w["revision"], str) or
            (w["scope"] == "TARGET_RUNTIME" and (len(w["revision"]) not in (40, 64)
             or any(c not in "0123456789abcdef" for c in w["revision"])))):
            raise ValueError("unsafe or duplicated witness dependency")
        ids.add(key)
        hit = sorted(set(deps) & changed)
        state = ("BLOCKED_EXTERNAL" if w["scope"] == "EXTERNAL" else
                 "INVALIDATED_BY_CHANGED_SOURCE" if hit else
                 "NOT_INVALIDATED_REQUIRES_REVALIDATION")
        rows.append({"id": key, "state": state, "changed_dependencies": hit,
                     "previous_revision": w["revision"], "current_revision": source_revision,
                     "authenticated": False, "authorization": "NONE"})
        if w["scope"] == "TARGET_RUNTIME":
            rows[-1]["scope"] = "TARGET_RUNTIME"  # never relabel runtime as SOURCE
    result = {"schema": "cora-reticular-invalidation/1",
              "source_revision": source_revision, "changed_paths": sorted(changed),
              "witnesses": rows, "authorization": "NONE",
              "scope": "DECLARED_PATH_DEPENDENCIES_NOT_RUNTIME_CAUSALITY"}
    result["digest"] = domain_hash("CORA:reticular-invalidation:1", result)
    return result


def affected_cut(nodes: list[dict], goal: str, touched: list[str]) -> dict:
    """Review a changed obligation's prerequisites and dependent conclusions.

    An unchanged sibling is not invalidated merely by sharing an ancestor.
    These are declared edges, not observed runtime causality.
    """
    order = ordered_cut(nodes, goal, require_all_nodes=True)
    if not isinstance(touched, list) or any(not isinstance(k, str) or k not in order for k in touched):
        raise ValueError("unknown affected obligation")
    targets = set(touched)
    index = {n['id']: n for n in nodes}
    upstream, downstream = set(), set()
    for key in order:
        if key in targets:
            upstream.update(ordered_cut(nodes, key))
        if key in targets or any(dep in downstream for dep in index[key]['depends_on']):
            downstream.add(key)
    return {'review_nodes': sorted(upstream | downstream),
            'review_leaves': sorted(key for key in upstream if not index[key]['depends_on'])}
