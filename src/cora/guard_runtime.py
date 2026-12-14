"""Standalone stdlib-only deterministic CORA local PR guard.

This file is copied unchanged into .cora/verify.py by 'cora guard-install'.
No network, subprocess shell, or target code execution. Git is invoked read-only.
"""
from __future__ import annotations
import argparse
import ast
import json
import os
import re
import subprocess
import sys
from pathlib import Path

POLICY = 'cora-local-guard/1'
METHOD_PLAN = 'cora.agent-plan.json'
METHOD_GATE = 'COMMITTED_SOURCE_PLAN_REQUIRED'
PROTECTED = ('.cora/', '.github/workflows/cora-architecture-guard.yml')


def _original_git_env() -> dict[str, str]:
    # This file is copied standalone; keep parity with git_snapshot.original_git_env.
    env = os.environ.copy()
    for key in ("GIT_DIR", "GIT_COMMON_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE",
                "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES",
                "GIT_NAMESPACE", "GIT_SHALLOW_FILE", "GIT_REPLACE_REF_BASE"):
        env.pop(key, None)
    env.update(GIT_NO_REPLACE_OBJECTS="1", GIT_GRAFT_FILE=os.devnull)
    return env


def _git(repo: Path,*args: str) -> bytes:
    p=subprocess.run(['git','-C',str(repo),*args],capture_output=True,timeout=45,check=False,env=_original_git_env())
    if p.returncode:
        raise ValueError('git guard query failed: '+p.stderr.decode('utf-8','replace')[:160])
    return p.stdout


def _changes(repo:Path,base:str) -> list[tuple[str,str,str]]:
    # Name-status is NUL separated. Rename records have two paths.
    data=_git(repo,'diff','--no-ext-diff','--find-renames','--name-status','-z',base,'HEAD').split(b'\0')
    result=[];i=0
    while i<len(data):
        status=data[i].decode('ascii','strict');i+=1
        if not status:break
        if status[0] not in ('M','A','D','R','C','T'):
            raise ValueError('unsupported Git change status '+status)
        if i>=len(data):raise ValueError('malformed Git diff output')
        old=data[i].decode('utf-8');i+=1
        new=old
        if status[0] in ('R','C'):
            if i>=len(data):raise ValueError('malformed rename entry')
            new=data[i].decode('utf-8');i+=1
        result.append((status,old,new))
    return result


def _method_plan_issues(repo: Path, base: str,
                        changes: list[tuple[str, str, str]]) -> list[dict]:
    """Check the Git-committed METHOD plan, never attest that an agent followed it.

    This is an opt-in PR source gate, not a pre-write Host interceptor, a
    target-native test runner, a signature or a GitHub required-check rule.
    """
    def issue(kind: str, detail: str) -> dict:
        return {'kind': kind, 'path': METHOD_PLAN, 'detail': detail}
    try:
        size = int(_git(repo, 'cat-file', '-s', 'HEAD:' + METHOD_PLAN).strip())
    except (ValueError, OverflowError):
        return [issue('method_plan_missing', 'committed candidate plan required')]
    if not 1 <= size <= 32768:
        return [issue('method_plan_invalid', 'bounded committed plan required')]
    raw = _git(repo, 'show', 'HEAD:' + METHOD_PLAN)
    try:
        plan = json.loads(raw.decode('utf-8'))
    except (UnicodeDecodeError, ValueError):
        return [issue('method_plan_invalid', 'invalid JSON or encoding')]
    fields = {'schema', 'base_commit', 'goal', 'actors', 'observable_behavior',
              'negative_oracle', 'target_native_oracle', 'rollback',
              'changed_paths', 'evidence_state', 'authorization'}
    if not isinstance(plan, dict) or set(plan) != fields:
        return [issue('method_plan_invalid', 'closed A0 and DoD fields required')]
    if (plan['schema'] != 'cora-agent-method-plan/1' or
        plan['evidence_state'] != 'PROPOSED_UNVERIFIED' or
        plan['authorization'] != 'NONE'):
        return [issue('method_authority_forbidden', 'plan cannot attest execution or approval')]
    descriptions = ('goal', 'observable_behavior', 'negative_oracle',
                    'target_native_oracle', 'rollback')
    if (any(type(plan[k]) is not str or not 12 <= len(plan[k].strip()) <= 512
            for k in descriptions) or
        not isinstance(plan['actors'], list) or not 1 <= len(plan['actors']) <= 8 or
        any(type(actor) is not str or not 2 <= len(actor.strip()) <= 80
            for actor in plan['actors']) or len(set(plan['actors'])) != len(plan['actors'])):
        return [issue('method_plan_invalid', 'observable actors/oracles/rollback required')]
    expected_base = _git(repo, 'rev-parse', '--verify', base + '^{commit}').decode().strip()
    if plan['base_commit'] != expected_base:
        return [issue('method_plan_stale_base', 'plan must bind to original Git base')]
    expected = sorted({new for _status, _old, new in changes if new != METHOD_PLAN})
    if (not isinstance(plan['changed_paths'], list) or
        any(type(path) is not str for path in plan['changed_paths']) or
        plan['changed_paths'] != expected):
        return [issue('method_plan_diff_mismatch', 'plan must cover actual Git change paths')]
    return []


def _owner(path:str,products:list[dict]) -> list[str]:
    return [p['id'] for p in products if path==p['root'] or path.startswith(p['root']+'/')]


def verify(repo:Path,base:str|None=None) -> dict:
    repo=repo.resolve(strict=True)
    if _git(repo,'status','--porcelain=v1','-z','--untracked-files=all'):
        raise ValueError('guard refuses dirty working tree: commit changes before verification')
    path=repo/'.cora/policy.json'
    if path.is_symlink() or not path.is_file():raise ValueError('local guard policy missing')
    doc=json.loads(path.read_text(encoding='utf-8'))
    allowed={'schema','baseline_commit','products','exceptions'}
    if (not isinstance(doc,dict) or not allowed.issubset(doc) or
        set(doc)-allowed not in (set(), {'method_gate'}) or doc['schema']!=POLICY):
        raise ValueError('invalid guard policy schema')
    if 'method_gate' in doc and doc['method_gate'] != METHOD_GATE:
        raise ValueError('invalid required agent method gate')
    # Validate the declared baseline even when a caller supplies --base. This is
    # structural contract validation, not a substitute for Git ancestry checks.
    declared_base=doc['baseline_commit']
    if not isinstance(declared_base,str) or re.fullmatch(r'[0-9a-f]{40}(?:[0-9a-f]{24})?',declared_base) is None:
        raise ValueError('invalid policy baseline_commit')
    products=doc['products']
    if not isinstance(products,list) or not products or not isinstance(doc['exceptions'],list):raise ValueError('invalid policy collections')
    for p in products:
        if set(p)!={'id','root','module_prefix'} or not all(isinstance(v,str) and v for v in p.values()):
            raise ValueError('invalid product policy entry')
        if p['root'].startswith('/') or '..' in p['root'].split('/') or '\\' in p['root']:
            raise ValueError('unsafe product path')
    if doc['exceptions']:
        raise ValueError('exceptions require independent protection and are unsupported in PR-06')
    if len(set(p['id'] for p in products))!=len(products) or len(set(p['module_prefix'] for p in products))!=len(products):
        raise ValueError('duplicate product identity/prefix')
    for i,a in enumerate(products):
        for b in products[i+1:]:
            if a['root']==b['root'] or a['root'].startswith(b['root']+'/') or b['root'].startswith(a['root']+'/'):
                raise ValueError('overlapping product roots')
    base=base or doc['baseline_commit']
    # Validate commit exists before interpreting any changes.
    _git(repo,'rev-parse','--verify','--end-of-options',base+'^{commit}')
    changes=_changes(repo,base)
    # Bootstrap exception only when policy did not exist at the trusted base.
    p=subprocess.run(['git','-C',str(repo),'cat-file','-e',base+':.cora/policy.json'],capture_output=True,timeout=45,check=False,env=_original_git_env())
    bootstrap=p.returncode!=0
    violations=[]
    def add(kind,source,detail):violations.append({'kind':kind,'path':source,'detail':detail})
    # The verifier can never prove that its own initial installation is trusted:
    # a PR targeting a pre-installation base could replace BOTH the verifier and
    # its workflow. The first installation requires independent reviewer/check.
    if bootstrap:
        add('guard_bootstrap_requires_independent_review', '.cora/policy.json',
            'base_has_no_guard_policy; local verifier cannot approve its own installation')
    if doc.get('method_gate') == METHOD_GATE:
        violations.extend(_method_plan_issues(repo, base, changes))
    for status,old,new in changes:
        if old.startswith(PROTECTED) or new.startswith(PROTECTED):
            add('guard_or_workflow_changed',new,status)
        a=_owner(old,products);b=_owner(new,products)
        if status[0] in ('R','C') and a!=b:
            add('cross_product_move',new,old)
        if len(a)>1 or len(b)>1:
            add('ambiguous_product_ownership',new,'overlapping roots')
        if status[0] not in ('M','A','R','C') or not new.endswith('.py') or not b:
            continue
        file=repo/new
        if file.is_symlink() or not file.is_file():
            add('nonregular_python_source',new,'missing or symlink')
            continue
        if file.stat().st_size>2*1024*1024:
            add('oversized_python_source',new,'2MiB ceiling')
            continue
        try:
            tree=ast.parse(file.read_text(encoding='utf-8'))
        except (UnicodeDecodeError,SyntaxError,ValueError):
            add('unparseable_python_source',new,'syntax/encoding');continue
        for node in ast.walk(tree):
            if isinstance(node,ast.Call) and ((isinstance(node.func,ast.Name) and node.func.id=='__import__') or (isinstance(node.func,ast.Attribute) and node.func.attr=='import_module')):
                add('dynamic_import_unknown',new,str(node.lineno))
            mods=[]
            if isinstance(node,ast.Import):mods=[n.name for n in node.names]
            elif isinstance(node,ast.ImportFrom):
                if node.level:
                    add('relative_import_unknown',new,str(node.lineno))
                elif node.module:mods=[node.module]
            for mod in mods:
                for p in products:
                    if p['id'] not in b and (mod==p['module_prefix'] or mod.startswith(p['module_prefix']+'.')):
                        add('cross_product_import',new,mod+' -> '+p['id'])
    violations.sort(key=lambda x:(x['kind'],x['path'],x['detail']))
    required = doc.get('method_gate') == METHOD_GATE
    plan_rejected = any(row['kind'].startswith('method_') for row in violations)
    method_evidence = ('BLOCKED_MISSING_OR_INVALID_PLAN' if plan_rejected else
                       'COMMITTED_PLAN_UNVERIFIED') if required else 'NOT_REQUIRED'
    return {'schema':'cora-local-guard-result/1','base':base,'head':_git(repo,'rev-parse','HEAD').decode().strip(),
            'changed_paths':len(changes),'bootstrap':bootstrap,'status':'PASS_SCOPED' if not violations else 'BLOCKED',
            'violations':violations, 'method_gate': METHOD_GATE if required else 'NOT_CONFIGURED',
            'method_evidence': method_evidence,
            'authorization': 'NONE',
            'coverage':'Git-tracked changed paths, bounded plan syntax and Python explicit/dynamic import expressions only; actual agent adherence, target runtime and host required checks unsupported'}


def main(argv=None)->int:
    p=argparse.ArgumentParser(prog='cora-local-guard')
    p.add_argument('--repo',type=Path,default=Path('.'))
    p.add_argument('--base',default=None)
    args=p.parse_args(argv)
    try:
        result=verify(args.repo,args.base)
        print(json.dumps(result,indent=2,sort_keys=True))
        return 0 if result['status']=='PASS_SCOPED' else 2
    except (OSError,ValueError,subprocess.TimeoutExpired,json.JSONDecodeError) as exc:
        print('CORA LOCAL GUARD: '+str(exc),file=sys.stderr)
        return 3

if __name__=='__main__':raise SystemExit(main())
