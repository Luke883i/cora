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


def value_cut(repo, contract: dict) -> dict:
    """Compile a caller-declared end-user contract into a necessary AND cut.

    Paths are checked against committed bytes, not inferred causal coverage.
    No caller observation can satisfy an oracle; this is a planning projection.
    """
    from .git_snapshot import git, snapshot
    from pathlib import Path
    import re

    if isinstance(contract, dict) and contract.get('schema') in ('cora-value-cut/2', 'cora-value-cut/3'):
        return _forensic_value_cut(repo, contract)

    def phrase(x):
        return isinstance(x, str) and 0 < len(x.strip()) and len(x) <= 2000

    fields = {'schema', 'revision', 'intent', 'actor', 'journey', 'exclusions',
              'goal', 'poc', 'nodes'}
    if (not isinstance(contract, dict) or set(contract) != fields or
            contract['schema'] != 'cora-value-cut/1' or
            any(not phrase(contract[k]) for k in ('intent', 'actor', 'journey', 'exclusions'))):
        raise ValueError('explicit user outcome, journey and exclusions required')
    sha = contract['revision']
    if not isinstance(sha, str) or not re.fullmatch(r'[0-9a-f]{40}|[0-9a-f]{64}', sha):
        raise ValueError('exact commit required')
    repo = Path(repo).resolve(strict=True)
    if git(repo, 'rev-parse', '--verify', sha + '^{commit}', max_output=128).decode().strip() != sha:
        raise ValueError('revision is not exact commit')
    if git(repo, 'for-each-ref', '--format=%(refname)', 'refs/replace', max_output=65536).strip():
        raise ValueError('Git replacement references are not accepted')
    nodes = contract['nodes']
    goal, poc = contract['goal'], contract['poc']
    if not phrase(goal) or not phrase(poc):
        raise ValueError('explicit root identities required')
    order = ordered_cut(nodes, goal, require_all_nodes=True)
    index = {n['id']: n for n in nodes}
    if (poc == goal or poc not in index or index[poc].get('scope') != 'TARGET_RUNTIME'
            or index[goal].get('scope') != 'EXTERNAL'):
        raise ValueError('separate end-user runtime PoC required')
    poc_cut = ordered_cut(nodes, poc)
    scopes = {'SOURCE', 'TARGET_RUNTIME', 'EXTERNAL'}
    rows = {}
    for key in order:
        n = index[key]
        if set(n) != {'id','depends_on','scope','outcome','oracle','falsifier','rollback','paths'} or n['scope'] not in scopes:
            raise ValueError('invalid value obligation')
        if any(not phrase(n[k]) for k in ('outcome','oracle','falsifier','rollback')):
            raise ValueError('missing outcome, oracle, falsifier or rollback')
        if n['oracle'].strip() == n['falsifier'].strip():
            raise ValueError('distinct counterexample required')
        paths = n['paths']
        if (not isinstance(paths,list) or len(paths)>128 or any(not isinstance(p,str) or len(p)>1024 or not valid_path(p) for p in paths)
                or len(set(paths)) != len(paths)):
            raise ValueError('invalid declared owner paths')
        if not n['depends_on'] and n['scope']=='SOURCE' and not paths:
            raise ValueError('source leaf requires committed owner path')
        if key in poc_cut and n['scope']=='EXTERNAL':
            raise ValueError('local PoC cannot hide external prerequisite')
        rows[key] = {**n, 'status': EXTERNAL if n['scope']=='EXTERNAL' else 'NOT_RUN'}
    leaves = [k for k in order if not index[k]['depends_on']]
    poc_leaves = [k for k in poc_cut if not index[k]['depends_on']]
    if (not scopes <= {index[k]['scope'] for k in leaves} or
            not {'SOURCE', 'TARGET_RUNTIME'} <= {index[k]['scope'] for k in poc_leaves}):
        raise ValueError('source and native PoC leaves plus independent external leaf required')
    # Reuse canonical committed-source ledger: symlinks, LFS, gitlinks and
    # oversized objects are unresolved, not evidence of an actual owner.
    ledger = snapshot(repo, sha)
    records = {r['path']: r for r in ledger['records']}
    for row in rows.values():
        owner_blobs = {}
        for path in row['paths']:
            record = records.get(path)
            if not record or record['status'] != 'observed_git_blob':
                raise ValueError('owner must be observed regular committed blob: ' + path)
            owner_blobs[path] = record['git_oid']
        row['owner_blobs'] = owner_blobs
        row['owner_evidence'] = {p: records[p]['digest'] for p in row['paths']}
    # PoC-first topological order; shared prerequisites appear once.
    route = poc_cut + [k for k in order if k not in poc_cut]
    result = {'schema':'cora-value-plan/1','revision':sha,'intent':contract['intent'],
              'actor':contract['actor'],'journey':contract['journey'],'exclusions':contract['exclusions'],
              'goal':goal,'poc':poc,'poc_cut':poc_cut,'route':route,
              'obligations':[rows[k] for k in route], 'next_unresolved':route[0],
              'status':'NOT_RUN','poc_status':'NOT_RUN','goal_status':EXTERNAL,
              'authorization':'NONE','source_ledger_digest':ledger['ledger_digest'],
              'minimality':'NECESSARY_DECLARED_AND_CUT_NOT_GLOBAL_OPTIMUM',
              'dependency_scope':'DECLARED_NOT_EXHAUSTIVE_OR_CAUSAL',
              'contract_digest':domain_hash('CORA:value-contract:1',contract)}
    result['digest']=domain_hash('CORA:value-plan:1',result)
    return result



def _forensic_value_cut(repo, contract: dict) -> dict:
    """Compare declared equivalent outcomes using actual committed source candidates.

    No candidate is proven equivalent, cheaper in runtime, or authorized. Unknown
    consumers remain open even if the bounded comparison has a unique preference.
    """
    from copy import deepcopy
    from collections import defaultdict, deque
    from pathlib import Path
    from .graph import consumer_hypergraph, graph_from_commit

    import json

    def phrase(x, limit=2000):
        return isinstance(x, str) and bool(x.strip()) and len(x) <= limit and "\x00" not in x

    version = 3 if contract['schema'] == 'cora-value-cut/3' else 2
    fields = {'schema', 'value', 'requirements', 'priority', 'alternatives'}
    if version == 3:
        fields.add('graph_version')
    if set(contract) != fields or (version == 3 and (type(contract['graph_version']) is not int or contract['graph_version'] not in (1, 2))):
        raise ValueError('invalid forensic value contract')
    value = contract['value']
    if not isinstance(value, dict) or value.get('schema') != 'cora-value-cut/1':
        raise ValueError('shared value-cut/1 required')
    common = value_cut(repo, value)
    priority, requirements = contract['priority'], contract['requirements']
    if priority not in ('REVIEW_SURFACE_FIRST', 'DECLARED_EFFORT_FIRST'):
        raise ValueError('explicit comparison priority required')
    if not isinstance(requirements, list) or len(requirements) > 16:
        raise ValueError('bounded intent requirements required')
    reqs = {}
    for r in requirements:
        if (not isinstance(r, dict) or set(r) != {'id','question','state'} or
                not phrase(r['id'],80) or r['id'] in reqs or not phrase(r['question']) or
                r['state'] not in ('REQUIRED','OPTIONAL','UNDECIDED')):
            raise ValueError('invalid or duplicate intent requirement')
        reqs[r['id']] = r
    undecided = [r for r in requirements if r['state']=='UNDECIDED']
    required = {r['id'] for r in requirements if r['state']=='REQUIRED'}
    alternatives = contract['alternatives']
    if not isinstance(alternatives, list) or not 2 <= len(alternatives) <= 8:
        raise ValueError('two to eight alternatives required')
    ids, signatures = set(), set()
    fields = {'id','approach','effort','effort_basis','change_paths','claims','external'}
    if version == 3:
        fields.add('mode')
    for a in alternatives:
        if (not isinstance(a, dict) or set(a) != fields or
                not phrase(a['id'],80) or a['id'] in ids or not phrase(a['approach']) or
                not phrase(a['effort_basis']) or type(a['effort']) is not int or not 1 <= a['effort'] <= 1000000 or
                not isinstance(a['change_paths'], list) or not (0 if version == 3 else 1) <= len(a['change_paths']) <= 128 or
                any(not valid_path(p) for p in a['change_paths']) or
                len(set(a['change_paths'])) != len(a['change_paths']) or
                not isinstance(a['claims'],dict) or set(a['claims']) != set(reqs) or
                any(v not in ('SATISFIES','CONTRADICTS','UNKNOWN') for v in a['claims'].values()) or
                not isinstance(a['external'],list) or len(a['external']) > 16):
            raise ValueError('invalid alternative identity, claims, effort or change paths')
        if version == 3 and (a['mode'] not in ('RETAIN','CHANGE') or (a['mode'] == 'RETAIN') != (not a['change_paths'])):
            raise ValueError('RETAIN requires zero change paths; CHANGE requires nonempty paths')
        for gate in a['external']:
            if (not isinstance(gate,dict) or set(gate) != {'when','outcome','oracle','falsifier','rollback'} or
                    gate['when'] not in ('POC','ENTERPRISE') or
                    any(not phrase(gate[k]) for k in ('outcome','oracle','falsifier','rollback')) or
                    gate['oracle'].strip() == gate['falsifier'].strip()):
                raise ValueError('invalid independent external obligation')
        # Distinct text, paths or asserted implementation boundary, never just
        # a renamed identity or a different cost for the identical proposal.
        sig = (a['approach'].strip(), tuple(sorted(a['change_paths'])))
        if sig in signatures:
            raise ValueError('duplicate alternative, not a distinct comparison')
        signatures.add(sig)
        ids.add(a['id'])
    repo = Path(repo).resolve(strict=True)
    sha = common['revision']
    graph_version = contract['graph_version'] if version == 3 else 1
    forensic = consumer_hypergraph(repo, sha, version=graph_version)
    if (forensic['schema'] != f'cora-consumer-hypergraph/{graph_version}' or
            forensic['commit'] != sha or forensic['ledger_digest'] != common['source_ledger_digest']):
        raise ValueError('forensic source epoch mismatch')
    ownership = graph_from_commit(repo, sha, version=graph_version) if forensic['source_graph_digest'] else None
    if ownership and (ownership['schema'] != f'cora-graph/{graph_version}' or
                      ownership['graph_digest'] != forensic['source_graph_digest']):
        raise ValueError('ownership source epoch mismatch')
    incoming, outgoing = defaultdict(set), defaultdict(set)
    for e in forensic['edges']:
        src, dst = e['consumer'][5:], e['dependency'][5:]
        incoming[dst].add(src)
        outgoing[src].add(dst)

    def closure(seeds, links):
        seen = set(seeds)
        todo = deque(sorted(seen))
        while todo:
            for path in sorted(links[todo.popleft()] - seen):
                seen.add(path)
                todo.append(path)
        return seen

    incomplete_scan = any(u['kind']=='WORKFLOW_CONSUMER_SCAN_INCOMPLETE' for u in forensic['unknowns'])
    analyzers_available = ownership is not None and forensic['workflow_digest'] is not None and not incomplete_scan
    rows = []
    for a in sorted(alternatives, key=lambda a: a['id']):
        changed = set(a['change_paths'])
        seeds = changed if changed or version == 2 else {p for n in value['nodes'] for p in n['paths']}
        consumers = closure(seeds, incoming) - seeds
        dependencies = closure(seeds, outgoing) - seeds
        review = sorted(seeds | consumers | dependencies)
        # Do not silently truncate an oversized review cut or pretend a missing
        # tracked owner is an alternative. S1 validates every proposed path.
        if len(review) > 128:
            raise ValueError('forensic review cut exceeds bounded owner paths; split scope')
        derived = deepcopy(value)
        key = 'FORENSIC_REVIEW'
        if any(n['id'] == key or n['id'].startswith('FORENSIC_EXTERNAL_') for n in derived['nodes']):
            raise ValueError('reserved forensic obligation identity')
        derived['nodes'].append(dict(id=key, scope='TARGET_RUNTIME', depends_on=[],
            paths=review, outcome='Investigate candidate consumers and prerequisites; preserve native behavior',
            oracle='Freeze target-owned checks before the change and execute them on the candidate',
            falsifier='A changed path breaks a candidate consumer or prerequisite',
            rollback='Revert the candidate slice and rerun affected native checks'))
        next(n for n in derived['nodes'] if n['id'] == derived['poc'])['depends_on'].insert(0, key)
        local_poc = not any(g['when']=='POC' for g in a['external'])
        for i, gate in enumerate(a['external']):
            external_id = 'FORENSIC_EXTERNAL_' + str(i)
            derived['nodes'].append(dict(id=external_id, scope='EXTERNAL', depends_on=[], paths=[],
                **{k:v for k,v in gate.items() if k != 'when'}))
            next(n for n in derived['nodes'] if n['id'] == derived['goal'])['depends_on'].append(external_id)
        # S1 still validates all paths and obligations, including alternatives
        # that cannot deliver the declared local PoC. Never offer their plan.
        plan = value_cut(repo, derived)
        membership = [] if ownership is None else [e for e in ownership['edges']
            if e['target'].startswith('file:') and e['target'][5:] in review and
            e['kind'] in ('declared_product_membership','declared_software_membership','declared_entrypoint')]
        contradicted = sorted(k for k in required if a['claims'][k]=='CONTRADICTS')
        unknown = sorted(k for k in required if a['claims'][k]=='UNKNOWN')
        compatible = local_poc and not contradicted and not unknown and not undecided
        score = [len(review), a['effort']] if priority == 'REVIEW_SURFACE_FIRST' else [a['effort'], len(review)]
        rows.append({'id':a['id'], 'approach':a['approach'], 'declared_effort':a['effort'],
                     'effort_basis':a['effort_basis'], 'requirement_claims':a['claims'],
                     'contradicted_requirements':contradicted, 'unknown_requirements':unknown,
                     'external_obligations':a['external'], 'local_poc_compatible':local_poc,
                     'constraint_compatible':compatible, 'changed_paths':sorted(changed),
                     'consumer_candidates':sorted(consumers), 'prerequisite_candidates':sorted(dependencies),
                     'review_paths':review, 'declared_membership':membership,
                     'candidate_edges':[e for e in forensic['edges'] if
                         e['consumer'][5:] in review and e['dependency'][5:] in review],
                     'related_unknowns':[u for u in forensic['unknowns'] if u['path'] in review],
                     'score':score, 'plan':plan if compatible else None})
        if version == 3:
            rows[-1].update(mode=a['mode'], review_seeds=sorted(seeds))
    eligible = [r for r in rows if r['constraint_compatible']]
    unresolved = [r['id'] for r in rows if r['local_poc_compatible'] and
                  not r['contradicted_requirements'] and r['unknown_requirements']]
    best = []
    if eligible and not unresolved and analyzers_available:
        minimum = min(r['score'] for r in eligible)
        best = [r['id'] for r in eligible if r['score'] == minimum]
    selected = best[0] if len(best) == 1 else None
    reason = ('CONFIRM_USER_REQUIREMENT' if undecided else
              'INVESTIGATE_UNKNOWN_REQUIREMENTS' if unresolved else
              'NO_COMPATIBLE_DECLARED_ALTERNATIVE' if not eligible else
              'INCOMPLETE_WORKFLOW_SCAN' if incomplete_scan else
              'MISSING_SOURCE_ANALYZER' if not analyzers_available else
              'CHOOSE_BETWEEN_EQUAL_BOUNDED_SCORES' if len(best) > 1 else
              'REVIEW_PREFERRED_CANDIDATE_BEFORE_IMPLEMENTATION')
    result = {'schema':f'cora-value-plan/{version}', 'revision':sha,
              'shared_value':common, 'requirements':requirements, 'priority':priority,
              'alternatives':rows, 'preferred_for_investigation':selected,
              'tied_candidates':best if len(best)>1 else [], 'next_choice':reason,
              'next_question':undecided[0]['question'] if undecided else None,
              'unresolved_alternatives':unresolved,
              'next_unresolved':next((r['plan']['next_unresolved'] for r in rows if r['id']==selected), None),
              'requirements_scope':'CALLER_DECLARATIONS_NOT_AUTHENTICATED_USER_APPROVAL_OR_PROOF',
              'source_graph_digest':forensic['source_graph_digest'],
              'consumer_graph_digest':forensic['digest'], 'unknowns':forensic['unknowns'],
              'dependency_scope':'STATIC_CANDIDATES_AND_DECLARED_MEMBERSHIP_NOT_RUNTIME_CAUSALITY',
              'minimality':'LEXICOGRAPHIC_AMONG_DECLARED_COMPATIBLE_ALTERNATIVES_NOT_MEASURED_OPTIMUM',
              'equivalence':'DECLARED_SHARED_OUTCOME_NOT_BEHAVIORALLY_PROVEN',
              'status':'NOT_RUN', 'goal_status':EXTERNAL, 'authorization':'NONE',
              'poc_status':'NOT_RUN', 'runtime_and_external_completeness':'UNKNOWN',
              'contract_digest':domain_hash(f'CORA:value-contract:{version}',contract)}
    if version == 3:
        result['graph_version'] = graph_version
    result['digest'] = domain_hash(f'CORA:value-plan:{version}', result)
    # Enforce the exact CLI replay byte bound, not a smaller compact estimate.
    if len((json.dumps(result, sort_keys=True, indent=2, ensure_ascii=True)+'\n').encode('utf-8')) > 16 * 1024 * 1024:
        raise ValueError('forensic value plan exceeds replay budget; split scope')
    return result
