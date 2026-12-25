"""CORA capability source census. Git-bound source only, not execution evidence."""
from __future__ import annotations
import ast
import json
import re
import argparse
from pathlib import Path
from cora.git_snapshot import git, _sizes, _read_objects
from cora.evidence import domain_hash
from cora.reticulum import ordered_cut

SCHEMA="cora-capability-proof/1"
EDGES={"I_IDENTITY":["C01","C02","C03","C04"],"I_ASSURANCE":["C05","C06","C07"],"G_CAP_SOURCE":["I_IDENTITY","I_ASSURANCE"],"G_CAP_ACCEPTED":["G_CAP_SOURCE","E01","E02","E03"]}
SENSITIVE={"audit":"WORKTREE_NOT_IMMUTABLE_GIT","apply-rename-doc":"MUTATES_TARGET_AFTER_EXPLICIT_APPROVAL_AND_TEST","guard-install":"WRITES_LOCAL_GUARD","zip-intake":"OPTIONAL_EXTRACTION_PRECHECK","runtime-observe":"OPTIONAL_DOCKER_RUNTIME_UNATTESTED","gold-mutate":"STAGED_PHYSICAL_MUTATIONS_OPTIONAL_DOCKER","file-decision":"RECORDS_HUMAN_CLAIM_NOT_APPROVAL","annotate-groups":"ANNOTATES_UNTRUSTED_AI_HYPOTHESES","method-synthesize":"OPTIONAL_UNTRUSTED_AI_HYPOTHESES"}

def source_at(repo, revision):
    from cora.workflow_rationalization import _source
    return _source(repo, revision)


def text_at(repo, entries, paths):
    from cora.workflow_rationalization import _read
    value, omitted = _read(repo, entries, sorted(set(paths)), strict=True)
    if omitted:
        raise ValueError("incomplete source read")
    return value


def parser_wiring(text):
    syntax = ast.parse(text)
    names = []
    imports = {}
    uses = {}
    for node in ast.walk(syntax):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if node.func.attr == "add_parser" and node.args:
                arg = node.args[0]
                if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                    names.append(arg.value)
        if isinstance(node, ast.ImportFrom) and node.level == 1:
            path = "src/cora/" + (node.module or "__init__") + ".py"
            for symbol in node.names:
                imports[symbol.asname or symbol.name] = path
        if not isinstance(node, ast.If):
            continue
        test = node.test
        if not isinstance(test, ast.Compare) or len(test.ops) != 1:
            continue
        if not (isinstance(test.left, ast.Attribute)
                and test.left.attr == "cmd"
                and isinstance(test.left.value, ast.Name)
                and test.left.value.id == "args"):
            continue
        right = test.comparators[0]
        commands = []
        if isinstance(test.ops[0], ast.Eq) and isinstance(right, ast.Constant):
            commands = [right.value]
        elif isinstance(test.ops[0], ast.In) and isinstance(right, (ast.Tuple, ast.List)):
            commands = [x.value for x in right.elts if isinstance(x, ast.Constant)]
        used = {x.id for stmt in node.body for x in ast.walk(stmt)
                if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Load)}
        for command in commands:
            if isinstance(command, str):
                uses.setdefault(command, set()).update(used)
    # verify-ledger is the final else, deliberately not a named elif.
    if "validate_ledger(ledger)" in text and "snapshot(args.repo" in text:
        uses["verify-ledger"] = {"snapshot", "validate_ledger"}
    return names, imports, uses


def verify_dod(doc):
    if (doc.get("schema") != "cora-capability-dod/1"
            or doc.get("authority") != "NONE"
            or doc.get("external_status") != "BLOCKED_EXTERNAL"
            or doc.get("ci_status") != "MUST_BE_OBSERVED_EXACT_HEAD"):
        raise ValueError("invalid DoD authority")
    nodes = doc["nodes"]
    expected = {"C%02d" % n for n in range(1, 8)}
    expected |= {"E%02d" % n for n in range(1, 4)}
    expected |= set(EDGES)
    if {n["id"] for n in nodes} != expected:
        raise ValueError("DoD identities changed")
    for node in nodes:
        if node["id"] in EDGES and node["depends_on"] != EDGES[node["id"]]:
            raise ValueError("noncompensatory DoD edge removed")
        if node["id"].startswith("E") and node["scope"] != "EXTERNAL":
            raise ValueError("external DoD was promoted")
    if len(nodes) != 14 or len(ordered_cut(nodes, "G_CAP_ACCEPTED")) != 14:
        raise ValueError("incomplete reticular DoD")


def check(repo, revision="HEAD"):
    from cora.artifact_roles import roles_for, validate_declarations
    repo = Path(repo).resolve(strict=True)
    commit, tree = source_at(repo, revision)
    base = {".cora/assurance/capability-atlas.json", ".cora/contracts/dod/capability-dod.json",
            "cora.ontology.json", "cora.artifact-roles.json",
            "docs/documentation-registry.json", "src/cora/cli.py",
            "README.md", "docs/CLI_REFERENCE.md", "docs/INDEX.md",
            "docs/ARCHITECTURE.md", "docs/DOCUMENTATION_DOD.md", "CHANGELOG.md"}
    texts = text_at(repo, tree, base)
    atlas = json.loads(texts[".cora/assurance/capability-atlas.json"])
    dod = json.loads(texts[".cora/contracts/dod/capability-dod.json"])
    ontology = json.loads(texts["cora.ontology.json"])
    role_decl = json.loads(texts["cora.artifact-roles.json"])
    validate_declarations(role_decl)
    if (set(atlas) != {"schema", "origin", "authority", "classification",
                       "families", "commands", "repository_surfaces", "qualification"}
            or atlas["schema"] != "cora-capability-atlas/1" or atlas["authority"] != "NONE"
            or atlas["qualification"]["governed"] != "BLOCKED_EXTERNAL"):
        raise ValueError("invalid capability atlas")
    if (ontology.get("schema") != "cora-ontology/1"
            or atlas["origin"]["product"] not in {p["id"] for p in ontology["products"]}
            or set(atlas["origin"]["software"]) != {s["id"] for s in ontology["software"]}
            or atlas["origin"]["repository"] != "Luke883i/cora"):
        raise ValueError("declared product/software/repository identity changed")
    verify_dod(dod)
    families = atlas["families"]
    if len(families) != 8 or len({f["id"] for f in families}) != 8:
        raise ValueError("incomplete method taxonomy")
    family_ids = {f["id"] for f in families}
    active_docs = {x["path"] for x in json.loads(
        texts["docs/documentation-registry.json"])["documents"]
        if x["status"] in ("CURRENT", "SCOPED_CURRENT")}
    for family in families:
        if family["guide"] not in active_docs:
            raise ValueError("method has no current documentation")
    surfaces = atlas["repository_surfaces"]
    patterns = {
        "modules": lambda p: re.fullmatch(r"src/cora/[^/]+\.py", p),
        "operational_tools": lambda p: re.fullmatch(r"tools/[^/]+\.py", p),
        "github_workflows": lambda p: re.fullmatch(r"\.github/workflows/[^/]+\.ya?ml", p),
        "contracts": lambda p: re.fullmatch(r"cora\.[^/]+\.json", p),
        "internal_dod": lambda p: re.fullmatch(r"\.cora/contracts/dod/[^/]+\.json", p),
        "internal_profiles": lambda p: re.fullmatch(r"\.cora/contracts/profiles/[^/]+\.json", p),
        "assurance_records": lambda p: re.fullmatch(r"\.cora/assurance/[^/]+\.json", p),
        "markdown": lambda p: p.endswith(".md"),
        "test_modules": lambda p: re.fullmatch(r"tests/test_[^/]+\.py", p),
    }
    if set(surfaces) != set(patterns):
        raise ValueError("repository surface classes changed")
    for group, match in patterns.items():
        actual = sorted(path for path in tree if match(path))
        if surfaces[group] != actual:
            raise ValueError("repository inventory drift: " + group)
    names, imports, dispatch = parser_wiring(texts["src/cora/cli.py"])
    documented = re.findall(r"^- `([a-z][a-z0-9-]+)` —",
                            texts["docs/CLI_REFERENCE.md"], re.M)
    rows = atlas["commands"]
    declared = [x["command"] for x in rows]
    if (len(declared) != 71 or len(set(declared)) != len(declared)
            or set(declared) != set(names) or len(names) != len(set(names))
            or set(documented) != set(names) or len(documented) != len(set(documented))):
        raise ValueError("CLI, atlas and documentation diverged")

    linked = set()
    for row in rows:
        if (set(row) != {"command", "family", "method_source",
                         "test_source", "interaction"}
                or row["family"] not in family_ids
                or row["method_source"] not in surfaces["modules"]
                or row["test_source"] not in surfaces["test_modules"]):
            raise ValueError("invalid capability binding")
        command = row["command"]
        if command in SENSITIVE and row["interaction"] != SENSITIVE[command]:
            raise ValueError("effectful command reclassified: " + command)
        if command.startswith("stress") and row["interaction"] != "SYNTHETIC_MODEL_NOT_RUNTIME":
            raise ValueError("finite model promoted: " + command)
        if command not in dispatch:
            raise ValueError("CLI command has no dispatch path: " + command)
        if not any(imports.get(symbol) == row["method_source"]
                   for symbol in dispatch[command]):
            raise ValueError("implementation detached from command: " + command)
        if "SOFTWARE_SOURCE" not in roles_for(
                row["method_source"], role_decl["rules"])["roles"]:
            raise ValueError("implementation role no longer declared")
        if "TEST" not in roles_for(
                row["test_source"], role_decl["rules"])["roles"]:
            raise ValueError("test witness role no longer declared")
        linked.add(row["method_source"])
        linked.add(row["test_source"])
    sources = text_at(repo, tree, linked)
    for path, content in sources.items():
        syntax = ast.parse(content, filename=path)
        if path.startswith("tests/") and not any(
            isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
            and node.name.startswith("test_") for node in ast.walk(syntax)):
            raise ValueError("test witness has no test functions: " + path)
    readme = texts["README.md"]
    # PR42: preserve the exact capability scope while permitting semantically
    # equivalent progressive prose. The old literal 71-command sentence was
    # an editorial choice, never a new authority or test-execution receipt.
    declared = re.search(r"(?<!\d)71 (?:declared )?CLI commands(?!\d)", readme)
    bounded = re.search(
        r"(?:not|\*\*not\*\*)\s+(?:71 independently proven features"
        r"|a claim that 71 product behaviors have been independently executed or certified)",
        readme, re.I)
    if ("[capability atlas](.cora/assurance/capability-atlas.json)" not in readme
            or not declared or not bounded):
        raise ValueError("README feature scope incomplete")
    if ("../.cora/assurance/capability-atlas.json" not in texts["docs/INDEX.md"]
            or "../.cora/contracts/dod/capability-dod.json" not in texts["docs/DOCUMENTATION_DOD.md"]):
        raise ValueError("capability evidence is not navigable")
    # Verify present-day documentation ownership instead of requiring PR-era
    # headings. Historical lineage remains in original Git and the registry.
    if ("## Current documentation ownership" not in texts["docs/ARCHITECTURE.md"]
            or "documentation-registry.json" not in texts["docs/ARCHITECTURE.md"]
            or "1.0.0a5" not in texts["CHANGELOG.md"]
            or "## Progressive navigation and five reader paths" not in texts["docs/DOCUMENTATION_DOD.md"]
            or "S01–S18" not in texts["docs/DOCUMENTATION_DOD.md"]):
        raise ValueError("current documentation ownership or source identity contradicted")
    receipts = [{"command":row["command"], "family":row["family"],
                 "interaction":row["interaction"],
                 "implementation_oid":tree[row["method_source"]][1],
                 "test_source_oid":tree[row["test_source"]][1],
                 "test_execution":"NOT_ATTESTED_BY_SOURCE"} for row in rows]
    report = {
        "schema":SCHEMA, "commit":commit, "source_status":"PASS_SCOPED_SOURCE",
        "command_count":len(rows), "commands":receipts, "family_count":len(families),
        "surfaces":{k:len(v) for k,v in sorted(surfaces.items())},
        "atlas_oid":tree[".cora/assurance/capability-atlas.json"][1],
        "dod_oid":tree[".cora/contracts/dod/capability-dod.json"][1],
        "cli_oid":tree["src/cora/cli.py"][1],
        "proof_scope":"SYNTAX_IMPORT_AND_SOURCE_TEST_WITNESS_NOT_EXECUTED",
        "real_target":"UNOBSERVED", "ci_final_head":"NOT_ATTESTED_BY_SOURCE",
        "governed_status":"BLOCKED_EXTERNAL", "authorization":"NONE"
    }
    report["receipt_digest"] = domain_hash("CORA:capability-proof:1", report)
    return report


def replay(repo, report):
    if not isinstance(report, dict) or report.get("schema") != SCHEMA:
        raise ValueError("invalid proof receipt")
    if check(repo, report["commit"]) != report:
        raise ValueError("capability report differs from committed Git objects")
    return True


OBJECT_SCHEMA = "cora-object-census/1"
RETIRED = "docs/verification/retired/"
EPOCH_EDITS = {"README.md", "cora.artifact-roles.json", "docs/ENGINEERING_DEBT.md",
               "docs/INDEX.md", "tests/test_cli_capability_atlas.py",
               "tools/verify_capability_atlas.py", "tools/verify_documentation.py",
               "tests/test_reader_navigation.py", "docs/DOCUMENTATION_DOD.md",
               "tools/verify_engineering_closure.py", "tests/test_engineering_knowledge_closure.py",
               "tests/test_project_instructions.py", ".github/workflows/ci-verify-pull-request.yml",
               "tests/test_workflow_rationalization.py"}


def contraction_map(before, after):
    """One reversible epoch slice, not permission to remove another object."""
    moves = {p: RETIRED + Path(p).name for p in before
             if re.fullmatch(r"docs/verification/PR[0-9]+_LOCAL_RESULT\.json", p)}
    if len(moves) != 11 or set(moves.values()) & set(before):
        raise ValueError("unexpected epoch retirement denominator")
    if set(after) != (set(before) - set(moves)) | set(moves.values()):
        raise ValueError("epoch path conservation failed")
    if any(before[p] != after[q] for p, q in moves.items()):
        raise ValueError("retired byte identity changed")
    project = {"docs/AGENT_ADOPTION.md", "docs/project/ONESHELL_PRESENTATION.md",
               "docs/GETTING_STARTED.md", "assets/branding/cora-oneshell.png",
               "assets/cora-project-quickstart.svg", "assets/cora-copy-prompt.svg",
               "assets/cora-connect-github.svg"}
    if not project <= before.keys() or "src/cora/cli.py" not in before:
        raise ValueError("missing protected A/B source")
    if any(before[p] != after[p] for p in before.keys() - moves.keys() - EPOCH_EDITS):
        raise ValueError("unapproved epoch object change")
    return moves


def epoch_contraction(repo, base, head):
    base, before = source_at(repo, base)
    head, after = source_at(repo, head)
    if base == head:
        raise ValueError("epoch requires distinct revisions")
    git(repo, "merge-base", "--is-ancestor", base, head)
    moves = contraction_map(before, after)
    ids = sorted({oid for mode, oid in before.values()})
    sizes = _sizes(repo, ids)
    if len(before) > 4096 or sum(sizes.values()) > 64 * 1024 * 1024 or max(sizes.values()) > 4 * 1024 * 1024:
        raise ValueError("epoch baseline exceeds census bound")
    raw = _read_objects(repo, ids, sizes)
    witnesses = {p: [] for p in moves}
    for path, (_, oid) in sorted(before.items()):
        try:
            text = raw[oid].decode("utf-8")
        except UnicodeDecodeError:
            continue
        for p in moves:
            if path != p and Path(p).name in text:
                if not path.startswith(".cora/assurance/history/"):
                    raise ValueError("retirement has nonhistorical literal consumer: " + path)
                witnesses[p].append(path)
    rows = [{"before": p, "after": moves.get(p, p), "before_oid": before[p][1],
             "after_oid": after[moves.get(p, p)][1],
             "before_mode": before[p][0], "after_mode": after[moves.get(p, p)][0],
             "decision": "RETIRE_BYTES_RETAINED" if p in moves else
                         "RECONCILE_EXISTING_OWNER" if before[p] != after[p] else "PRESERVE",
             "historical_literal_consumers": witnesses.get(p, [])} for p in sorted(before)]
    active = lambda t: [p for p in t if re.fullmatch(r"docs/verification/[^/]+\.json", p)]
    retired_bytes = sum(sizes[before[p][1]] for p in moves)
    return {"base": base, "head": head, "objects": rows, "retired": len(moves),
            "retired_bytes": retired_bytes, "active_before": len(active(before)),
            "active_after": len(active(after)),
            "active_before_bytes": sum(sizes[before[p][1]] for p in active(before)),
            "active_after_bytes": sum(sizes[after[p][1]] for p in active(after)),
            "authority": "NONE",
            "source": "PASS_SCOPED", "runtime": "NOT_OBSERVED", "external": "BLOCKED_EXTERNAL",
            "frozen_history_and_engine": "IDENTICAL_GIT_OBJECTS",
            "method_sources_and_cta": "IDENTICAL_GIT_OBJECTS"}


def object_census(repo, revision="HEAD", contraction_base=None):
    """Finite source census, not a dynamic call graph or a deletion oracle."""
    from collections import Counter, defaultdict
    from cora.artifact_roles import artifact_audit
    from cora.graph import graph_from_commit
    from cora.debt import _py_metrics
    try:
        from tools.verify_engineering_closure import structural_units
        from tools.verify_documentation import markdown_links, resolve
    except ModuleNotFoundError:
        from verify_engineering_closure import structural_units
        from verify_documentation import markdown_links, resolve
    repo = Path(repo).resolve(strict=True)
    proof = check(repo, revision)
    commit, tree = source_at(repo, proof["commit"])
    if len(tree) > 4096 or any(mode not in ("100644", "100755") or not oid
                               for mode, oid in tree.values()):
        raise ValueError("unsupported or oversized object census tree")
    ids = sorted({oid for mode, oid in tree.values()})
    sizes = _sizes(repo, ids)
    if sum(sizes.values()) > 64 * 1024 * 1024 or max(sizes.values(), default=0) > 4 * 1024 * 1024:
        raise ValueError("object census byte bound")
    data = _read_objects(repo, ids, sizes)
    roles = artifact_audit(repo, commit)
    graph = graph_from_commit(repo, commit, version=2)
    reg = json.loads(data[tree["docs/documentation-registry.json"][1]])
    registry = {row["path"]: row for row in reg["documents"]}
    atlas = json.loads(data[tree[".cora/assurance/capability-atlas.json"][1]])
    declarations = {r["path"]: r["roles"] for r in roles["artifacts"]}
    if roles["summary"]["unclassified"] or roles["summary"]["stale_rules"]:
        raise ValueError("incomplete object role declarations")
    nodes, arcs, rows, documents, units = [], set(), [], [], {}
    def arc(src, dst, kind, witness):
        arcs.add((src, dst, kind, witness))
    imported = defaultdict(set)
    for e in graph["edges"]:
        arc(e["source"], e["target"], e["kind"], e["evidence"])
        if e["kind"] == "static_import_candidate":
            imported[e["source"].removeprefix("file:")].add(e["target"].removeprefix("file:"))
    basenames = Counter(Path(p).name for p in tree)
    paragraphs = defaultdict(set)
    for path, (mode, oid) in sorted(tree.items()):
        raw = data[oid]
        f = "file:" + path
        row = {"path": path, "mode": mode, "oid": oid, "bytes": len(raw),
               "roles": declarations[path], "runtime": "NOT_OBSERVED",
               "external_consumers": "UNKNOWN", "safe_to_delete": False}
        if path.startswith("src/cora/"):
            row["plane"] = "ENGINE_PACKAGE_SOURCE"
        elif path.startswith("tools/"):
            row["plane"] = "RELEASE_VERIFICATION_SOFTWARE"
        elif path.startswith(("docs/archive/", RETIRED, ".cora/assurance/history/")) or registry.get(path, {}).get("status") == "HISTORICAL":
            row["plane"] = "HISTORICAL_RETAINED"
        elif path.startswith("research/"):
            row["plane"] = "RESEARCH_RETAINED"
        else:
            row["plane"] = "REPOSITORY_SUPPORT"
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            text = None
        row["scan"] = "UTF8_SOURCE" if text is not None else "OPAQUE_BYTES_VERIFIED"
        if path.endswith(".py"):
            if text is None:
                raise ValueError("Python source unavailable: " + path)
            row["complexity"] = _py_metrics(raw)
            units[path] = structural_units(text, path)
            for u in units[path]:
                u["id"] = f + ":" + str(u["line"]) + ":" + u["symbol"]
                nodes.append({"id": u["id"], "kind": u["kind"], "path": path,
                              "line": u["line"], "symbol": u["symbol"]})
                arc(f, u["id"], "AST_DECLARES", oid + ":" + str(u["line"]))
        if path.endswith((".md", ".markdown")):
            if text is None:
                raise ValueError("document source unavailable: " + path)
            status = registry.get(path, {}).get("status", "RESEARCH")
            headings = re.findall(r"^#{1,6}\s+(.+)$", text, re.M)
            documents.append({"path": path, "oid": oid, "status": status,
                              "words": len(text.split()), "headings": headings,
                              "decision": "PRESERVE_HISTORY" if status == "HISTORICAL" else
                              "REVIEW_OWNER_AND_DUPLICATION" if status != "RESEARCH" else "RETAIN_RESEARCH"})
            for i, heading in enumerate(headings):
                n = f + ":heading:" + str(i + 1)
                nodes.append({"id": n, "kind": "DOCUMENT_HEADING", "title": heading})
                arc(f, n, "DOCUMENT_DECLARES_HEADING", oid)
            for href in markdown_links(text):
                target = resolve(path, href)
                if target and target[0] in tree:
                    arc(f, "file:" + target[0], "MARKDOWN_LINK", href)
            for para in re.split(r"\n\s*\n", text):
                normalized = " ".join(para.split())
                if len(normalized.split()) >= 20:
                    paragraphs[domain_hash("CORA:paragraph:1", normalized)].add(path)
        if path.startswith(".cora/contracts/dod/") or path == ".cora/assurance/documentation-proofs.json":
            declared = json.loads(raw).get("nodes", [])
            known = {x["id"] for x in declared}
            if len(known) != len(declared):
                raise ValueError("duplicate declared obligation: " + path)
            for x in declared:
                n = f + ":obligation:" + x["id"]
                nodes.append({"id": n, "kind": "DECLARED_OBLIGATION", "scope": x.get("scope", "DECLARED")})
                arc(f, n, "CONTRACT_DECLARES", oid)
                for dep in x.get("depends_on", []):
                    if dep in known:
                        arc(n, f + ":obligation:" + dep, "DECLARED_REQUIRES", oid)
                for witness in x.get("evidence", []):
                    if isinstance(witness, dict) and witness.get("path") in tree:
                        arc(n, "file:" + witness["path"], "DECLARED_EVIDENCE", str(witness.get("role", "DECLARED")))
        if text is not None:
            for target in sorted(tree):
                if target == path:
                    continue
                short = Path(target).name
                if target in text:
                    arc(f, "file:" + target, "LEXICAL_PATH_CANDIDATE", target)
                elif basenames[short] == 1 and short in text:
                    arc(f, "file:" + target, "UNIQUE_BASENAME_CANDIDATE", short)
        rows.append(row)
    names = defaultdict(list)
    for path, definitions in units.items():
        for u in definitions:
            names[u["symbol"].split(".")[-1]].append((path, u["id"]))
    unresolved = []
    for path, definitions in sorted(units.items()):
        allowed = {path} | imported[path]
        for u in definitions:
            for call in u["lexical_call_candidates"]:
                matches = sorted(n for p, n in names[call.split(".")[-1]] if p in allowed)
                if not matches:
                    unresolved.append({"source": u["id"], "name": call})
                for target in matches:
                    arc(u["id"], target, "LEXICAL_CALL_CANDIDATE", call)
    for c in atlas["commands"]:
        n = "cli:" + c["command"]
        nodes.append({"id": n, "kind": "DECLARED_CLI"})
        arc("file:src/cora/cli.py", n, "DECLARES_COMMAND", c["command"])
        arc(n, "file:" + c["method_source"], "DECLARED_IMPLEMENTATION", c["family"])
        arc(n, "file:" + c["test_source"], "DECLARED_TEST_WITNESS", c["family"])
    # Edges are intentionally candidates except for Git, declared ownership,
    # AST declarations and document links. No-hit never proves non-use.
    arcs = sorted(arcs)
    incoming = defaultdict(Counter)
    for src, dst, kind, witness in arcs:
        if kind not in ("contains_file", "declared_product_membership", "declared_software_membership"):
            incoming[dst][kind] += 1
    for row in rows:
        kinds = incoming["file:" + row["path"]]
        row["incoming_candidates"] = sum(kinds.values())
        row["consumer_kinds"] = dict(sorted(kinds.items()))
        row["next_obligation"] = (
            "EXTERNAL_RETENTION_REVIEW" if row["path"].startswith(RETIRED) else
            "PRESERVE_ORIGINAL_HISTORY" if row["plane"] == "HISTORICAL_RETAINED" else
            "NATIVE_ABLATION_BEFORE_CONTRACTION" if row["plane"] in
            ("ENGINE_PACKAGE_SOURCE", "RELEASE_VERIFICATION_SOFTWARE") else
            "OWNER_AND_CONSUMER_REVIEW")
    result = {"schema": OBJECT_SCHEMA, "commit": commit,
              "tree": git(repo, "rev-parse", commit + "^{tree}").decode().strip(),
              "authority": "NONE", "runtime": "NOT_OBSERVED", "external": "BLOCKED_EXTERNAL",
              "files": rows, "documents": documents, "nodes": graph["nodes"] + nodes,
              "arcs": [dict(zip(("source", "target", "kind", "witness"), a)) for a in arcs],
              "unresolved_calls": unresolved, "graph_findings": graph["findings"],
              "duplicate_paragraph_candidates": [{"digest": k, "paths": sorted(v)}
                  for k, v in sorted(paragraphs.items()) if len(v) > 1],
              "metrics": {"files": len(rows), "bytes": sum(r["bytes"] for r in rows),
                  "documents": len(documents), "python_files": len(units),
                  "ast_units": sum(map(len, units.values())), "arcs": len(arcs),
                  "arc_kinds": dict(sorted(Counter(a[2] for a in arcs).items())),
                  "unresolved_calls": len(unresolved), "commands": proof["command_count"]},
              "limitations": ["FINITE_SOURCE_CENSUS_NOT_DYNAMIC_CAUSALITY",
                  "EMBEDDED_ARCHIVE_MEMBERS_AND_NON_PYTHON_SYMBOLS_NOT_ENUMERATED",
                  "LEXICAL_REFERENCES_MAY_BE_HISTORICAL_OR_AMBIGUOUS",
                  "NO_HIT_IS_UNKNOWN_NOT_PERMISSION"]}
    if contraction_base is not None:
        result["contraction"] = epoch_contraction(repo, contraction_base, commit)
    result["receipt_digest"] = domain_hash("CORA:object-census:1", result)
    return result


def replay_object_census(repo, report):
    if not isinstance(report, dict) or report.get("schema") != OBJECT_SCHEMA:
        raise ValueError("invalid object census")
    if object_census(repo, report["commit"], report.get("contraction", {}).get("base")) != report:
        raise ValueError("object census differs from original Git source")
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path("."))
    parser.add_argument("--revision", default="HEAD")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--verify-report", type=Path)
    parser.add_argument("--object-census", action="store_true", help="Replayable finite file, AST, document and consumer census")
    parser.add_argument("--contraction-base", help="Compare the epoch retirement with a distinct ancestral commit")
    args = parser.parse_args()
    try:
        if args.contraction_base is not None and (not args.object_census or args.verify_report):
            raise ValueError("--contraction-base requires a fresh object census")
        if args.verify_report:
            report = json.loads(args.verify_report.read_text("utf-8"))
            if report.get("schema") == OBJECT_SCHEMA:
                replay_object_census(args.repo, report)
            else:
                replay(args.repo, report)
            result = {"schema":("cora-object-census-replay/1" if report.get("schema") == OBJECT_SCHEMA
                                else "cora-capability-replay/1"),
                      "commit":report["commit"],
                      "status":"REPLAYED_SOURCE_NOT_BEHAVIORAL_ATTESTATION",
                      "authorization":"NONE"}
        else:
            result = (object_census(args.repo, args.revision, args.contraction_base) if args.object_census
                      else check(args.repo, args.revision))
        rendered = json.dumps(result, sort_keys=True, indent=2) + "\n"
        if args.output:
            args.output.write_text(rendered, encoding="utf-8")
        else:
            print(rendered, end="")
        return 0
    except (ValueError, KeyError, TypeError, OSError, SyntaxError) as exc:
        print(json.dumps({"source_status":"DEBT_BLOCKED",
                          "error":str(exc), "authorization":"NONE"}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
