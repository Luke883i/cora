"""Portable, logically append-only ChatGPT iteration ledger for One-Run.

Every entry is caller-supplied or locally generated, never human-approved.
The hash chain detects accidental and untrusted edits only when a trusted
previous digest is retained outside the archive; it is not a signature.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import tempfile
import zipfile
from pathlib import Path

from .reticulum import MODEL, BLOCKED, EXTERNAL, REFUTED, assess_cut, ordered_cut

# Presentation-only CORA adaptation of iKant_EDU's six-slot OneShell.
# No iKant admission/voice, second state owner, host interception or runtime write.
# A Project prompt can request this format; only an actual captured reply can be
# independently checked against the shape below.
CORA_ONESHELL_KEYS = ("ESITO", "A", "B", "PROVA", "EDGE", "NEXT")


def render_cora_oneshell_text(slots: dict[str, str]) -> str:
    """Lossless six-slot host *text view*, NOT an evidence attestation."""
    if not isinstance(slots, dict) or set(slots) != set(CORA_ONESHELL_KEYS):
        raise ValueError("CORA_ONESHELL_SLOTS_INVALID")
    if any(not isinstance(slots[k], str) or not slots[k].strip()
           or "\x00" in slots[k] for k in CORA_ONESHELL_KEYS):
        raise ValueError("CORA_ONESHELL_VALUE_INVALID")
    if "\n" in slots["NEXT"]:
        raise ValueError("CORA_ONESHELL_NEXT_NOT_SINGLE_ACTION")
    result = "\n".join(f"{key} | {slots[key]}" for key in CORA_ONESHELL_KEYS)
    if verify_cora_oneshell_text(result) != slots:
        raise ValueError("CORA_ONESHELL_NOT_REVERSIBLE")
    return result


def verify_cora_oneshell_text(text: str) -> dict[str, str]:
    """Check only presentation, never tool execution, authorization or truth.

    For multiline slot content only exact line-start KEY | delimiters begin
    another section. Never silently drop text outside the six sections.
    """
    if not isinstance(text, str) or not text or "\x00" in text:
        raise ValueError("CORA_ONESHELL_TEXT_INVALID")
    markers = list(re.finditer(r"(?m)^(ESITO|A|B|PROVA|EDGE|NEXT) \| ", text))
    if len(markers) != len(CORA_ONESHELL_KEYS) or markers[0].start() != 0:
        raise ValueError("CORA_ONESHELL_SECTION_COUNT")
    if tuple(m.group(1) for m in markers) != CORA_ONESHELL_KEYS:
        raise ValueError("CORA_ONESHELL_SECTION_ORDER")
    slots = {}
    for i, marker in enumerate(markers):
        end = markers[i + 1].start() if i + 1 < len(markers) else len(text)
        value = text[marker.end():end]
        if i + 1 < len(markers):
            if not value.endswith("\n"):
                raise ValueError("CORA_ONESHELL_SECTION_BOUNDARY")
            value = value[:-1]
        if not value.strip():
            raise ValueError("CORA_ONESHELL_EMPTY_SLOT")
        slots[marker.group(1)] = value
    if "\n" in slots["NEXT"]:
        raise ValueError("CORA_ONESHELL_OUTSIDE_NEXT")
    status = slots["ESITO"].split(":", 1)[0]
    if "\n" in slots["ESITO"] or status not in (
            "PASS_SCOPED", "REFUTED", "NOT_RUN", "UNKNOWN", "BLOCKED_EXTERNAL"):
        raise ValueError("CORA_ONESHELL_STATUS_NOT_SCOPED")
    return slots

def render_cora_oneshell_markdown(slots: dict[str, str], details: dict[str, str]) -> str:
    """Deterministic, presentation-only CORA Handoff view; no native UI claim."""
    from html import escape

    render_cora_oneshell_text(slots)
    support = CORA_ONESHELL_KEYS[2:]
    if (type(details) is not dict or set(details) != set(support)
            or any(type(v) is not str for v in details.values())
            or any(any(ord(c) < 32 and c not in '\n\t' or ord(c) == 127 for c in v)
                   for v in (*slots.values(), *details.values()))
            or any('\n' in slots[k] or '\r' in slots[k] for k in support)
            or any('\r' in v for v in slots.values())):
        raise ValueError('CORA_ONESHELL_COMPACT_INVALID')
    if len(_json({'slots': slots, 'details': details})) > 128 * 1024:
        raise ValueError('CORA_ONESHELL_COMPACT_SIZE')
    def literal(value: str) -> str:
        return escape(value).replace('\n', '<br />\n')
    lines = ['# CORA OneShell', '', '<!-- authority=0; display=NOT_ATTESTED; R0 requires Host witness -->', '']
    for key in CORA_ONESHELL_KEYS:
        lines.extend([f'<p><strong>{key}</strong> | {literal(slots[key])}</p>', ''])
        if key in support and details[key].strip():
            lines.extend(['<details>', f'<summary>{key} — details</summary>', '',
                          f'<p>{literal(details[key])}</p>', '', '</details>', ''])
    return '\n'.join(lines)


def verify_cora_oneshell_markdown(slots: dict[str, str], details: dict[str, str], draft: str) -> None:
    """Exact generated draft comparison, never independent display evidence."""
    if draft != render_cora_oneshell_markdown(slots, details):
        raise ValueError('CORA_ONESHELL_DRAFT_MISMATCH')


def cora_handoff_frame(receipt: dict, replay: dict) -> tuple[dict[str, str], dict[str, str]]:
    """Project a comprehensive receipt/replay pair; caller verifies original Git first."""
    if (receipt.get('schema') != 'cora-integrated-one-run/2'
            or receipt.get('profile') != 'SOURCE_COMPREHENSIVE'
            or replay.get('schema') != 'cora-integrated-one-run-replay/2'
            or replay.get('status') != 'GIT_SOURCE_REPLAYED_LOCAL_TESTS_NOT_INDEPENDENTLY_ATTESTED'
            or receipt.get('authorization') != 'NONE' or receipt.get('authority') != 'NONE'
            or replay.get('authorization') != 'NONE' or receipt.get('release_authorized') is not False
            or receipt.get('product_status') != 'BLOCKED_EXTERNAL'
            or replay.get('product_status') != 'BLOCKED_EXTERNAL'
            or any(receipt.get(k) != replay.get(k) for k in ('commit', 'receipt_digest'))
            or not re.fullmatch(r'[0-9a-f]{40}', str(receipt.get('commit')))
            or not re.fullmatch(r'[0-9a-f]{40}', str(receipt.get('tree')))
            or not re.fullmatch(r'[0-9a-f]{64}', str(receipt.get('receipt_digest')))):
        raise ValueError('CORA_HANDOFF_PAIR_INVALID')
    slots = {
        'ESITO': 'BLOCKED_EXTERNAL: source replay reported; independent acceptance open.',
        'A': f"This CORA Handoff carries the comprehensive source receipt and its replay. Source status: {receipt.get('source_status', 'UNKNOWN')}. It is not target runtime or product acceptance.",
        'B': 'Receipt/replay pair projected; no target tests executed by this projection.',
        'PROVA': f"Git {receipt['commit']}; receipt {receipt['receipt_digest']}; run.json and replay.json.",
        'EDGE': 'Independent receipt acquisition, Project binding and target runtime remain separate; R0_RENDER_BLOCKED_EXTERNAL; DISCLOSURE_NOT_ATTESTED.',
        'NEXT': 'Verify the original receipt/replay against pinned Git; stop on mismatch or missing evidence.',
    }
    details = {
        'B': 'The projection is read-only. Source replay reports: ' + replay['status'],
        'PROVA': f"Tree: {receipt['tree']}\nProfile: {receipt['profile']}\nSource status: {receipt.get('source_status', 'UNKNOWN')}\nFull evidence remains in the original receipt and replay.",
        'EDGE': 'Authority NONE; release not authorized; R0_RENDER_BLOCKED_EXTERNAL; DISCLOSURE_NOT_ATTESTED until current Host witness.',
        'NEXT': 'Use the existing verify-process --one-run route. No adoption, approval, execution, redispatch or state change is implied.',
    }
    return slots, details


SCHEMA = "cora-chat-iteration/1"
TOMOGRAPHY_SCHEMA = "cora-chat-iteration/2"
TOMOGRAPHY_LENSES = frozenset({"ontological", "purpose", "static", "historical",
                               "dynamic", "causal", "economic", "epistemic", "governance"})
# Review questions, not a mandatory list of implementation domains.
TOMOGRAPHY_SCOPE_AXES = frozenset({"value", "experience", "domain", "data", "software",
                                  "repository", "runtime", "security", "operations",
                                  "economics", "governance", "legal-ethical"})
BUNDLE_SCHEMA = "cora-chat-bundle/1"
MAX_ROUNDS = 128
MAX_ARCHIVE_BYTES = 64 * 1024 * 1024
MAX_ENTRY_BYTES = 8 * 1024 * 1024
FILES = ("step.json", "source-receipt.json", "dod.json", "handoff.md", "manifest.json")
ID = re.compile(r"^[A-Za-z][A-Za-z0-9_.-]{0,63}$")
SESSION = re.compile(r"^[a-z][a-z0-9_-]{2,39}$")
SHA = re.compile(r"^[a-f0-9]{40}(?:[a-f0-9]{24})?$")


def _json(data: object) -> bytes:
    # RFC 8259 JSON excludes NaN and infinities. Do not write a cross-parser
    # ambiguity into the portable, append-only evidence chain.
    return (json.dumps(data, sort_keys=True, ensure_ascii=True, indent=2,
                       allow_nan=False) + "\n").encode("utf-8")


def _hash(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _strict_json(data: bytes) -> object:
    def pairs(items):
        result = {}
        for k, v in items:
            if k in result:
                raise ValueError("duplicate JSON field")
            result[k] = v
        return result
    def nonfinite(value):
        raise ValueError("nonfinite JSON number rejected: " + value)
    return json.loads(data.decode("utf-8"), object_pairs_hook=pairs,
                      parse_constant=nonfinite)


def _string(value: object, what: str, limit: int = 1500) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > limit or "\x00" in value:
        raise ValueError("invalid " + what)
    return value.strip()


def _rows(data: object, keys: set[str], what: str) -> list[dict]:
    if not isinstance(data, list) or not 1 <= len(data) <= 128:
        raise ValueError("missing/oversized " + what)
    ids = set()
    for item in data:
        if not isinstance(item, dict) or set(item) != keys:
            raise ValueError("invalid " + what + " fields")
        key = item["id"]
        if not isinstance(key, str) or not ID.fullmatch(key) or key in ids:
            raise ValueError("duplicate/invalid " + what + " identity")
        ids.add(key)
    return data


def validate_step(step: object) -> dict:
    fields = {"schema", "session_id", "iteration", "intent", "actions", "roadmap",
              "falsifiers", "dod", "gaps", "next_step"}
    if not isinstance(step, dict) or step.get("schema") not in (SCHEMA, TOMOGRAPHY_SCHEMA):
        raise ValueError("invalid chat iteration contract")
    if step["schema"] == TOMOGRAPHY_SCHEMA:
        fields.add("tomography")
    if set(step) != fields:
        raise ValueError("invalid chat iteration contract")
    if not isinstance(step["session_id"], str) or not SESSION.fullmatch(step["session_id"]):
        raise ValueError("invalid chat session id")
    if type(step["iteration"]) is not int or not 1 <= step["iteration"] <= MAX_ROUNDS:
        raise ValueError("invalid chat iteration number")
    _string(step["intent"], "intent")
    _string(step["next_step"], "next step")
    acts = _rows(step["actions"], {"id", "action", "status"}, "actions")
    for a in acts:
        _string(a["action"], "action")
        if a["status"] not in ("TODO", "DONE_REPORTED", "BLOCKED"):
            raise ValueError("action status cannot authorize work")
    fals = _rows(step["falsifiers"], {"id", "claim", "method", "oracle", "status"}, "falsifiers")
    for f in fals:
        for key in ("claim", "method", "oracle"):
            _string(f[key], "falsifier " + key)
        if f["status"] not in ("NOT_RUN", "PASS_REPORTED", "REFUTED_REPORTED"):
            raise ValueError("invalid falsification status")
    if not isinstance(step["dod"], dict) or set(step["dod"]) != {"goal", "nodes"}:
        raise ValueError("missing reticular DoD")
    nodes = _rows(step["dod"]["nodes"],
                  {"id", "depends_on", "scope", "acceptance", "observation", "evidence_refs"}, "DoD")
    node_ids = {n["id"] for n in nodes}
    for n in nodes:
        _string(n["acceptance"], "DoD acceptance")
        if n["scope"] not in ("SOURCE", "TARGET_RUNTIME", "EXTERNAL") or n["observation"] not in (
                "UNOBSERVED", "REPORTED_OBSERVED", "REFUTED"):
            raise ValueError("unsupported DoD state")
        if not isinstance(n["depends_on"], list) or any(
                not isinstance(k, str) or k not in node_ids for k in n["depends_on"]):
            raise ValueError("unresolved DoD dependency")
        if not isinstance(n["evidence_refs"], list) or len(n["evidence_refs"]) > 16 or any(
                not isinstance(e, str) or len(e) > 256 or not e.strip() for e in n["evidence_refs"]):
            raise ValueError("invalid evidence references")
        if n["depends_on"] and n["observation"] != "UNOBSERVED":
            raise ValueError("aggregate DoD nodes cannot self-report outcomes")
        if not n["depends_on"] and n["scope"] == "EXTERNAL" and n["observation"] == "REPORTED_OBSERVED":
            raise ValueError("external evidence cannot be self-approved")
        if not n["depends_on"] and n["observation"] == "REPORTED_OBSERVED" and not n["evidence_refs"]:
            raise ValueError("claimed observation needs a declared source reference")
    ordered = ordered_cut(nodes, step["dod"]["goal"])
    if set(ordered) != node_ids:
        raise ValueError("orphan DoD node")
    fals_ids = {f["id"] for f in fals}
    roads = _rows(step["roadmap"],
                  {"id", "action", "depends_on", "dod_refs", "falsifier_refs", "status"}, "roadmap")
    road_ids = {r["id"] for r in roads}
    for item in roads:
        _string(item["action"], "roadmap action")
        if item["status"] not in ("TODO", "IN_PROGRESS", "DONE_REPORTED", "BLOCKED"):
            raise ValueError("invalid roadmap state")
        for key, allowed in (("depends_on", road_ids), ("dod_refs", node_ids),
                             ("falsifier_refs", fals_ids)):
            values = item[key]
            if not isinstance(values, list) or len(values) > 32 or any(v not in allowed for v in values):
                raise ValueError("unresolved roadmap relation")
            if key != "depends_on" and not values:
                raise ValueError("roadmap action lacks DoD/falsifier trace")
    if set(ordered_cut(roads, roads[-1]["id"])) != road_ids:
        raise ValueError("orphan roadmap action")
    gaps = _rows(step["gaps"], {"id", "description", "blocks", "next_action"}, "gaps")
    covered = set()
    for g in gaps:
        _string(g["description"], "gap")
        _string(g["next_action"], "gap recovery")
        if not isinstance(g["blocks"], list) or not g["blocks"] or any(
                n not in node_ids for n in g["blocks"]):
            raise ValueError("gap lacks DoD relation")
        covered.update(g["blocks"])
    missing = {n["id"] for n in nodes if not n["depends_on"] and (
        n["scope"] == "EXTERNAL" or n["observation"] != "REPORTED_OBSERVED")}
    if not missing.issubset(covered):
        raise ValueError("unreported blocking DoD gap")
    actionable = {ref for action in roads if action["status"] != "DONE_REPORTED"
                  for ref in action["dod_refs"]}
    if not missing.issubset(actionable):
        raise ValueError("unresolved DoD obligations missing a live falsification roadmap")
    if step["schema"] == TOMOGRAPHY_SCHEMA:
        _validate_tomography(step)
    return step


def _validate_tomography(step: dict) -> None:
    """Check declared coverage, not the truth/completeness of host inference."""
    view = step["tomography"]
    if not isinstance(view, dict) or set(view) not in ({"context", "domains"}, {"context", "domains", "scope_review"}):
        raise ValueError("invalid tomography projection")
    context = view["context"]
    if not isinstance(context, dict) or set(context) != {"revision", "tree", "base", "focus"}:
        raise ValueError("invalid tomography context")
    for key in ("revision", "tree", "base"):
        if not isinstance(context[key], str) or not SHA.fullmatch(context[key]):
            raise ValueError("tomography requires exact Git identity")
    if context["focus"] is not None:
        _string(context["focus"], "tomography focus", 1024)
    leaves = {n["id"]: n for n in step["dod"]["nodes"] if not n["depends_on"]}
    if not any(n["scope"] == "EXTERNAL" for n in leaves.values()):
        raise ValueError("tomography requires external acceptance boundary")
    domains = _rows(view["domains"], {"id", "disposition", "reason", "owner", "rollback",
                                      "lenses", "dod_refs", "falsifier_refs"}, "tomography domains")
    lenses, covered = set(), set()
    falsifiers = {f["id"] for f in step["falsifiers"]}
    for domain in domains:
        for key in ("reason", "owner", "rollback"):
            _string(domain[key], "tomography " + key)
        refs, kinds = domain["dod_refs"], domain["lenses"]
        if (not isinstance(kinds, list) or not kinds or
                any(not isinstance(k, str) or k not in TOMOGRAPHY_LENSES for k in kinds) or
                len(set(kinds)) != len(kinds)):
            raise ValueError("invalid tomography lenses")
        if (not isinstance(refs, list) or any(not isinstance(r, str) or r not in leaves for r in refs)
                or len(set(refs)) != len(refs)):
            raise ValueError("invalid tomography leaf references")
        challenges = domain["falsifier_refs"]
        if (not isinstance(challenges, list) or not challenges or
                any(not isinstance(f, str) or f not in falsifiers for f in challenges) or
                len(set(challenges)) != len(challenges)):
            raise ValueError("tomography domain lacks falsifier reference")
        disposition = domain["disposition"]
        if disposition == "EXCLUDED":
            if refs:
                raise ValueError("excluded tomography domain cannot carry obligations")
        elif disposition in ("REQUIRED", "UNKNOWN"):
            if not refs:
                raise ValueError("unlinked tomography domain")
            if disposition == "UNKNOWN" and all(leaves[r]["observation"] == "REPORTED_OBSERVED" for r in refs):
                raise ValueError("unknown tomography domain lacks open obligation")
            if any(not any(ref in road["dod_refs"] and set(challenges) & set(road["falsifier_refs"])
                           for road in step["roadmap"]) for ref in refs):
                raise ValueError("tomography domain lacks linked falsification route")
            covered.update(refs)
        else:
            raise ValueError("invalid tomography disposition")
        lenses.update(kinds)
    if lenses != TOMOGRAPHY_LENSES or covered != set(leaves):
        raise ValueError("incomplete tomography lens or leaf coverage")
    # Old /2 receipts remain readable. The adopted method requests the explicit
    # review for new work; presence is not proof of semantic completeness.
    if "scope_review" in view:
        review = _rows(view["scope_review"], {"id", "reason", "domain_refs"},
                       "tomography scope review")
        if {row["id"] for row in review} != TOMOGRAPHY_SCOPE_AXES:
            raise ValueError("incomplete tomography scope review")
        domain_ids = {d["id"] for d in domains}
        reviewed = set()
        for row in review:
            _string(row["reason"], "scope review rationale")
            refs = row["domain_refs"]
            if (not isinstance(refs, list) or not refs or
                    any(not isinstance(ref, str) or ref not in domain_ids for ref in refs) or
                    len(set(refs)) != len(refs)):
                raise ValueError("invalid scope review domain reference")
            reviewed.update(refs)
        if reviewed != domain_ids:
            raise ValueError("unreviewed tomography domain")


def _bind_tomography(step: dict, receipt: dict) -> None:
    """Bind declared observation context; full native Git replay remains separate."""
    if step["schema"] != TOMOGRAPHY_SCHEMA:
        return
    baseline = receipt.get("baseline_pr36")
    if not isinstance(baseline, dict) or not isinstance(baseline.get("source_process"), dict):
        raise ValueError("tomography requires source process context")
    process = baseline["source_process"]
    context = step["tomography"]["context"]
    if ("focus" not in baseline or "focus" not in process or
            context != {"revision": receipt.get("commit"), "tree": receipt.get("tree"),
                    "base": process.get("change_base"), "focus": baseline.get("focus")} or
            process.get("commit") != context["revision"] or
            process.get("focus") != context["focus"] or
            baseline.get("commit") != context["revision"] or
            baseline.get("tree") != context["tree"]):
        raise ValueError("tomography receipt context mismatch")


def load_chat_step(path: Path) -> dict:
    """Load a bounded, unambiguous caller JSON; never silently accept duplicate keys."""
    source = Path(path)
    if source.is_symlink() or not source.is_file() or source.stat().st_size > MAX_ENTRY_BYTES:
        raise ValueError("invalid or oversized chat iteration input")
    return validate_step(_strict_json(source.read_bytes()))


def _derived(step: dict) -> dict:
    nodes = step["dod"]["nodes"]
    observations = {}
    for n in nodes:
        if n["depends_on"]:
            continue
        observations[n["id"]] = (EXTERNAL if n["scope"] == "EXTERNAL" else
                                  REFUTED if n["observation"] == "REFUTED" else
                                  MODEL if n["observation"] == "REPORTED_OBSERVED" else BLOCKED)
    result = assess_cut(nodes, step["dod"]["goal"], observations)
    return {
        "schema": "cora-chat-derived-dod/1", "goal": result["goal"],
        "dependency_order": result["ordered_cut"], "states": result["states"],
        "next_unresolved": result["next_unresolved"],
        "next_falsification_actions": [
            {"action_id": r["id"], "falsifier_ids": r["falsifier_refs"]}
            for r in step["roadmap"] if result["next_unresolved"] in r["dod_refs"]
            and r["status"] != "DONE_REPORTED"],
        "proof_level": "CALLER_REPORTED_FINITE_MODEL_NOT_ATTESTED",
        "product_status": "BLOCKED_EXTERNAL", "authorization": "NONE",
    }


def _handoff(step: dict, commit: str, trace: dict) -> bytes:
    def plain(x):
        return str(x).replace("\r", " ").replace("\n", " ").replace("`", "'").strip()
    lines = ["# CORA chat handoff (untrusted user-supplied plan)", "",
             "Session: " + step["session_id"] + " | iteration: " + str(step["iteration"]),
             "Git source: " + commit, "Intent: " + plain(step["intent"]),
             "DoD goal: " + trace["goal"] + " | status: " + trace["states"][trace["goal"]],
             "Next unresolved DoD: " + str(trace["next_unresolved"]),
             "Suggested next falsification actions (derived from unresolved DoD): " +
             ", ".join(v["action_id"] for v in trace["next_falsification_actions"]),
             "", "## Roadmap (caller statements; not verification)"]
    for r in step["roadmap"]:
        lines.append("- " + r["id"] + " [" + r["status"] + "]: " + plain(r["action"]))
    lines += ["", "## Falsification strategy"]
    for f in step["falsifiers"]:
        lines.append("- " + f["id"] + " [" + f["status"] + "]: " + plain(f["claim"]) +
                     " | oracle: " + plain(f["oracle"]))
    lines += ["", "## Explicit unresolved gaps"]
    for g in step["gaps"]:
        lines.append("- " + g["id"] + " -> " + ", ".join(g["blocks"]) + ": " +
                     plain(g["description"]) + " | next: " + plain(g["next_action"]))
    lines += ["", "Next step: " + plain(step["next_step"]), "",
              "REVIEW BOUNDARY: Git source observation is not target behavior; bundle hashes",
              "are not signatures; this handoff cannot grant merge, release or reviewer authority.", ""]
    return "\n".join(lines).encode("utf-8")


def _validate_receipt(receipt: object) -> dict:
    if not isinstance(receipt, dict) or (receipt.get("schema") != "cora-integrated-one-run/2"
            or receipt.get("product_status") != "BLOCKED_EXTERNAL"
            or receipt.get("authorization") != "NONE"
            or receipt.get("authority") != "NONE"
            or receipt.get("release_authorized") is not False
            or not isinstance(receipt.get("commit"), str)
            or not SHA.fullmatch(receipt["commit"])):
        raise ValueError("chat bundle requires unpromoted comprehensive One-Run receipt")
    return receipt


def _entry(prefix: str, name: str) -> str:
    return prefix + "/" + name


def _read_archive(path: Path) -> tuple[dict, int, str | None, str | None]:
    if path.is_symlink() or not path.is_file() or path.stat().st_size > MAX_ARCHIVE_BYTES:
        raise ValueError("invalid or oversized chat bundle")
    with zipfile.ZipFile(path) as z:
        records = z.infolist()
        if len(records) > 1 + MAX_ROUNDS * len(FILES) or len(records) < 1:
            raise ValueError("invalid chat bundle entry count")
        names = [v.filename for v in records]
        if len(names) != len(set(names)) or "meta/session.json" not in names:
            raise ValueError("duplicate or missing chat bundle entry")
        total = 0
        for v in records:
            total += v.file_size
            if (v.file_size > MAX_ENTRY_BYTES or total > MAX_ARCHIVE_BYTES
                    or v.flag_bits & 1 or v.is_dir() or v.filename.startswith("/")
                    or "\\" in v.filename or ".." in v.filename.split("/")
                    or (v.external_attr >> 16) & 0o170000 == 0o120000):
                raise ValueError("unsafe chat bundle entry")
        meta = _strict_json(z.read("meta/session.json"))
        if (not isinstance(meta, dict) or _json(meta) != z.read("meta/session.json") or
                set(meta) != {"schema", "session_id"}
                or meta["schema"] != BUNDLE_SCHEMA
                or not isinstance(meta["session_id"], str)
                or not SESSION.fullmatch(meta["session_id"])):
            raise ValueError("invalid chat session metadata")
        if (len(names) - 1) % len(FILES):
            raise ValueError("incomplete chat iteration")
        count = (len(names) - 1) // len(FILES)
        if not 1 <= count <= MAX_ROUNDS:
            raise ValueError("no chat iterations")
        expected = {"meta/session.json"}
        parent = None
        last_commit = None
        for i in range(1, count + 1):
            prefix = f"iterations/{i:06d}"
            expected.update(_entry(prefix, name) for name in FILES)
            step_bytes = z.read(_entry(prefix, "step.json"))
            step = validate_step(_strict_json(step_bytes))
            if step_bytes != _json(step) or step["session_id"] != meta["session_id"] or step["iteration"] != i:
                raise ValueError("noncanonical/misaligned chat iteration")
            receipt_bytes = z.read(_entry(prefix, "source-receipt.json"))
            receipt = _validate_receipt(_strict_json(receipt_bytes))
            _bind_tomography(step, receipt)
            if receipt_bytes != _json(receipt):
                raise ValueError("noncanonical source receipt")
            trace_bytes = z.read(_entry(prefix, "dod.json"))
            if trace_bytes != _json(_derived(step)):
                raise ValueError("reticular DoD was not derived from current step")
            handoff_bytes = z.read(_entry(prefix, "handoff.md"))
            if handoff_bytes != _handoff(step, receipt["commit"], _derived(step)):
                raise ValueError("handoff differs from step")
            manifest_bytes = z.read(_entry(prefix, "manifest.json"))
            manifest = _strict_json(manifest_bytes)
            entries = {name: {"sha256": _hash(z.read(_entry(prefix, name))),
                              "bytes": len(z.read(_entry(prefix, name)))} for name in FILES[:-1]}
            expected_manifest = {"schema": "cora-chat-manifest/1", "sequence": i,
                                 "session_id": meta["session_id"], "source_commit": receipt["commit"],
                                 "previous_sha256": parent, "entries": entries,
                                 "authority": "NONE", "product_status": "BLOCKED_EXTERNAL"}
            if manifest_bytes != _json(expected_manifest):
                raise ValueError("chat manifest/hash chain mismatch")
            parent = _hash(manifest_bytes)
            last_commit = receipt["commit"]
        if set(names) != expected:
            raise ValueError("unmanifested chat bundle entry")
    return meta, count, parent, last_commit




def _contract_fields(step: dict) -> dict:
    """One projection of declared intent, obligations and verification strategy."""
    fields = {('intent',): step['intent'], ('goal',): step['dod']['goal'],
              ('roadmap', 'order'): [r['id'] for r in step['roadmap']]}
    for group, rows, keys in (
            ('dod', step['dod']['nodes'], ('scope', 'acceptance', 'depends_on')),
            ('roadmap', step['roadmap'], ('action', 'depends_on', 'dod_refs', 'falsifier_refs')),
            ('falsifiers', step['falsifiers'], ('claim', 'method', 'oracle'))):
        for row in rows:
            for key in keys:
                fields[group, row['id'], key] = row[key]
    if step["schema"] == TOMOGRAPHY_SCHEMA:
        view = step["tomography"]
        fields[('tomography', 'domains')] = sorted(view['domains'], key=lambda d: d['id'])
        fields[('tomography', 'focus')] = view['context']['focus']
        fields[('tomography', 'base')] = view['context']['base']
        if 'scope_review' in view:
            fields[('tomography', 'scope_review')] = sorted(view['scope_review'], key=lambda r: r['id'])
    return fields


def _contract_meaning(path: tuple, value: object) -> tuple:
    # Deliberately tiny controlled language. Unknown prose is not equivalent.
    if value is None:
        return ('ABSENT',)
    if isinstance(value, str) and (path == ('intent',) or path[-1] in
                                   ('acceptance', 'action', 'claim', 'method', 'oracle')):
        for prefix, kind in (('preserve behavior of ', 'KEEP'),
                             ('preservare il comportamento di ', 'KEEP'),
                             ('may change behavior of ', 'CHANGE'),
                             ('puo cambiare il comportamento di ', 'CHANGE')):
            if value.startswith(prefix) and re.fullmatch(r'[a-z][a-z0-9_-]{0,39}', value[len(prefix):]):
                return (kind, value[len(prefix):])
        return ('UNKNOWN', value)
    return ('LITERAL', value)


def _reconcile_steps(steps: tuple) -> dict:
    """Compare two or three supplied plans; never synthesize a missing view."""
    from .reticulum import affected_cut
    fields = [_contract_fields(step) for step in steps]
    changes = []
    for path in sorted(set().union(*fields)):
        raw = [f.get(path) for f in fields]
        if all(v == raw[0] for v in raw):
            continue
        meanings = [_contract_meaning(path, v) for v in raw]
        if any(v[0] == 'UNKNOWN' for v in meanings):
            kind = 'REVIEW_UNKNOWN'
        elif all(v == meanings[0] for v in meanings):
            kind = 'EQUIVALENT'
        elif len(steps) == 2:
            kind = 'CHANGE'
        elif meanings[1] == meanings[2]:
            kind = 'AGREED_CHANGE'
        elif meanings[0] == meanings[1]:
            kind = 'SESSION_CHANGE'
        elif meanings[0] == meanings[2]:
            kind = 'REPOSITORY_CHANGE'
        else:
            kind = 'CONFLICT'
        changes.append({'path': list(path), 'kind': kind})
    review_nodes, review_leaves, evidence = set(), set(), set()
    for step in steps:
        nodes, goal = step['dod']['nodes'], step['dod']['goal']
        ids = {n['id'] for n in nodes}
        touched = set()
        for change in changes:
            path = change['path']
            if change['kind'] == 'EQUIVALENT':
                continue
            if path[0] in ('intent', 'goal', 'tomography'):
                touched.add(goal)
            elif path[0] == 'dod':
                if path[1] in ids:
                    touched.add(path[1])
            else:
                linked = [r for r in step['roadmap'] if
                          (path[0] == 'roadmap' and (len(path) == 2 or r['id'] == path[1]))
                          or (path[0] == 'falsifiers' and path[1] in r['falsifier_refs'])]
                touched.update(ref for r in linked for ref in r['dod_refs'])
                if not linked and path[0] == 'falsifiers':
                    touched.add(goal)  # unknown consumer: fail conservatively
        impact = affected_cut(nodes, goal, sorted(touched))
        review_nodes.update(impact['review_nodes'])
        review_leaves.update(impact['review_leaves'])
        evidence.update(ref for n in nodes if n['id'] in impact['review_nodes']
                        for ref in n['evidence_refs'])
    return {'changes': changes, 'review_nodes': sorted(review_nodes),
            'review_leaves': sorted(review_leaves), 'review_evidence_refs': sorted(evidence),
            'review_required': any(c['kind'] != 'EQUIVALENT' for c in changes),
            'proof_boundary': 'DECLARED_PLANS_AND_DEPENDENCIES_NOT_RUNTIME_OR_GIT_ATTESTATION',
            'authorization': 'NONE'}


def reconcile_contracts(base: dict, repository: dict, session: dict) -> dict:
    """Three-way advice for explicitly supplied, validated plan snapshots.

    The repository parameter is caller-reported, not an authenticated checkout.
    No merge, evidence promotion, roadmap rewrite or implicit chat sync occurs.
    """
    steps = tuple(validate_step(step) for step in (base, repository, session))
    if len({step['session_id'] for step in steps}) != 1:
        raise ValueError('cross-session contract reconciliation')
    return _reconcile_steps(steps)

def _value_projection(step: dict, receipt: dict) -> tuple[str | None, dict | None]:
    """One read-only decision over opt-in declared cuts; never semantic attestation.

    Compare identities, scopes, ordered AND prerequisites and exact oracle text.
    Caller reports cannot discharge the original planner's NOT_RUN obligations.
    Reuse the One-Run projection, not a second selection algorithm.
    """
    from .one_run import _value_next
    base = receipt.get("baseline_pr36")
    if not isinstance(base, dict) or "value_route" not in base:
        return None, None
    try:
        route = base["value_route"]
        contract, plan = route["contract"], route["plan"]
        version = contract["schema"]
        if version in ("cora-value-cut/2", "cora-value-cut/3") and plan["schema"] == "cora-value-plan/" + version[-1]:
            if version == "cora-value-cut/3":
                from .evidence import domain_hash
                graph_version = contract["graph_version"]
                if (type(graph_version) is not int or graph_version not in (1, 2)
                        or type(plan["graph_version"]) is not int or plan["graph_version"] != graph_version
                        or plan["contract_digest"] != domain_hash("CORA:value-contract:3", contract)
                        or plan["digest"] != domain_hash("CORA:value-plan:3", {k: v for k, v in plan.items() if k != "digest"})
                        or plan["authorization"] != "NONE" or plan["status"] != "NOT_RUN"
                        or plan["goal_status"] != "BLOCKED_EXTERNAL"):
                    return "version_or_plan", None
            value, shared = contract["value"], plan["shared_value"]
            chosen = plan["preferred_for_investigation"]
            selected = (next(r["plan"] for r in plan["alternatives"] if r["id"] == chosen)
                        if chosen is not None else shared)
        elif contract["schema"] == "cora-value-cut/1" and plan["schema"] == "cora-value-plan/1":
            value = contract
            shared = selected = plan
        else:
            return "intent", None
        if (value["schema"] != "cora-value-cut/1" or shared["schema"] != "cora-value-plan/1"
                or any(x["intent"] != step["intent"] for x in (value, shared, selected))
                or any(x["revision"] != receipt["commit"] for x in (value, shared, plan, selected))):
            return "intent", None
        if route["authorization"] != "NONE" or route["status"] != "PLANNING_ONLY":
            return "next", None
        projected = _value_next(plan, base["source_status"])
        if projected != route["next"]:
            return "next", None
        # When no alternative is admitted, the shared cut remains the necessary
        # contract; when selected, include every added forensic/external leaf.
        rows = selected["obligations"]
        if version == "cora-value-cut/3":
            if any(x["authorization"] != "NONE" or x["status"] != "NOT_RUN"
                   or x["goal_status"] != "BLOCKED_EXTERNAL" or x["poc_status"] != "NOT_RUN"
                   for x in (shared, selected)):
                return "version_or_plan", None
            if any(n["status"] != ("BLOCKED_EXTERNAL" if n["scope"] == "EXTERNAL" else "NOT_RUN")
                   for n in rows):
                return "version_or_plan", None
        declared = {n["id"]: (n["scope"], n["depends_on"], n["oracle"]) for n in rows}
        session = {n["id"]: (n["scope"], n["depends_on"], n["acceptance"])
                   for n in step["dod"]["nodes"]}
        if (selected["goal"] != step["dod"]["goal"] or len(declared) != len(rows)
                or declared != session):
            return "obligations", None
        if any(n["observation"] == "REFUTED" for n in step["dod"]["nodes"]):
            return "refuted", None
        if projected["obligation"] is not None and (projected["obligation"] not in session
                                                     or projected["oracle"] is None):
            return "next", None
        return None, projected
    except (KeyError, TypeError, AttributeError, StopIteration, ValueError):
        return "intent", None


def _value_route_review(step: dict, receipt: dict, reason: str | None = None) -> dict | None:
    """Conservative review of incompatible projections, retained across rounds."""
    if reason is None:
        reason, _ = _value_projection(step, receipt)
    if reason is None:
        return None
    nodes = step["dod"]["nodes"]
    return {"changes": [{"path": ["value_route", reason], "kind": "REVIEW_UNKNOWN"}],
            "review_nodes": sorted(n["id"] for n in nodes),
            "review_leaves": sorted(n["id"] for n in nodes if not n["depends_on"]),
            "review_evidence_refs": sorted({ref for n in nodes for ref in n["evidence_refs"]}),
            "review_required": True,
            "proof_boundary": "DECLARED_PLANS_AND_DEPENDENCIES_NOT_RUNTIME_OR_GIT_ATTESTATION",
            "authorization": "NONE"}


def _route_contract(receipt: dict) -> object:
    """Ignore only the Git epoch; a changed declared route needs review."""
    base = receipt.get("baseline_pr36")
    if not isinstance(base, dict) or "value_route" not in base:
        return None
    route = base["value_route"]
    if not isinstance(route, dict) or not isinstance(route.get("contract"), dict):
        return ("present", route)
    contract = route["contract"]
    if contract.get("schema") in ("cora-value-cut/2", "cora-value-cut/3") and isinstance(contract.get("value"), dict):
        return ("present", {**contract, "value": {k: v for k, v in contract["value"].items() if k != "revision"}})
    return ("present", {k: v for k, v in contract.items() if k != "revision"})


def _with_value_route_review(review: dict, step: dict, receipt: dict,
                             previous_receipt: dict | None = None) -> dict:
    drift = (previous_receipt is not None and
             _route_contract(previous_receipt) != _route_contract(receipt))
    extra = _value_route_review(step, receipt, "contract" if drift else None)
    if extra is None:
        return review
    return {**review, "changes": review["changes"] + extra["changes"],
            **{key: sorted(set(review[key]) | set(extra[key])) for key in (
                "review_nodes", "review_leaves", "review_evidence_refs")},
            "review_required": True}


def _continuation_from_verified_bundle(path: Path, count: int) -> dict:
    """Bounded next-step *advice* from already replayed, untrusted session records.

    N is observed a posteriori, never precomputed. Reworded roadmaps and
    DONE_REPORTED labels do not constitute behavioral or engineering progress.
    No tool execution, permission, source rewrite or release follows this hint.
    """
    recent = []
    with zipfile.ZipFile(path) as archive:
        anchor = _strict_json(archive.read("iterations/000001/step.json"))
        first_pending = None
        opted = False
        anchor_receipt = _strict_json(archive.read("iterations/000001/source-receipt.json"))
        for i in range(1, count + 1):
            prefix = f"iterations/{i:06d}"
            observed = _strict_json(archive.read(prefix + "/step.json"))
            receipt = _strict_json(archive.read(prefix + "/source-receipt.json"))
            opted = opted or _route_contract(receipt) is not None
            if first_pending is None:
                review = _with_value_route_review(_reconcile_steps((anchor, observed)), observed, receipt, anchor_receipt)
                if review["review_required"]:
                    first_pending = {"iteration": i, **review}
        for i in range(max(1, count - 2), count + 1):
            prefix = f"iterations/{i:06d}"
            step = _strict_json(archive.read(prefix + "/step.json"))
            receipt = _strict_json(archive.read(prefix + "/source-receipt.json"))
            # _read_archive has already validated these exact bounded entries.
            nodes = step["dod"]["nodes"]
            reports = sorted((n["id"], n["observation"],
                              tuple(sorted(n["evidence_refs"]))) for n in nodes
                             if not n["depends_on"])
            recent.append({"step": step, "receipt": receipt,
                           "source_evidence_hash": _hash(_json({
                               "commit": receipt["commit"], "reports": reports,
                           }))})
    last = recent[-1]
    derived = _derived(last["step"])
    next_id = derived["next_unresolved"]
    index = {n["id"]: n for n in last["step"]["dod"]["nodes"]}
    previous = recent[-2] if len(recent) > 1 else None
    contract_review = _with_value_route_review(
        _reconcile_steps((previous["step"] if previous else last["step"], last["step"])),
        last["step"], last["receipt"], previous["receipt"] if previous else None)
    historical_review = _with_value_route_review(_reconcile_steps((anchor, last["step"])),
                                                  last["step"], last["receipt"], anchor_receipt)
    contract_drift = contract_review["review_required"]
    changed_sha = bool(previous and previous["receipt"]["commit"] != last["receipt"]["commit"])
    self_reports_changed = bool(previous and not changed_sha and
                                previous["source_evidence_hash"] != last["source_evidence_hash"])
    no_progress_tail = (len(recent) == 3 and
                        len({r["receipt"]["commit"] for r in recent}) == 1)
    _, projected = _value_projection(last["step"], last["receipt"])
    if count >= MAX_ROUNDS:
        decision = "PAUSE_CAPACITY_AND_REBASE"
    elif contract_drift or first_pending is not None:
        decision = "REVIEW_CHANGED_CONTRACT"
    elif changed_sha:
        decision = "REVALIDATE_CHANGED_SOURCE"
    elif no_progress_tail:
        decision = "REPLAN_STALLED_REPORTS"
    elif projected is not None:
        decision = "FOLLOW_VALUE_ROUTE"
    elif next_id is None:
        decision = "REQUEST_INDEPENDENT_ACCEPTANCE"
    elif index[next_id]["scope"] == "EXTERNAL":
        decision = "REQUEST_EXTERNAL_WITNESS"
    else:
        decision = "PROPOSE_NEXT_SCOPED_STEP"
    return {
        "schema": "cora-chat-continuation-advice/1",
        "iterations_observed": count, "iteration_capacity_left": MAX_ROUNDS - count,
        "next_iteration_if_authorized": count + 1 if count < MAX_ROUNDS else None,
        "predetermined_total_N": None,
        "next_unresolved": (projected["obligation"] if decision == "FOLLOW_VALUE_ROUTE" else
                            None if opted else next_id),
        **({"reported_next_unresolved": next_id,
            "value_next": projected if decision == "FOLLOW_VALUE_ROUTE" else None} if opted else {}),
        "next_falsification_actions": ([] if opted or decision in ("REVIEW_CHANGED_CONTRACT",
            "REVALIDATE_CHANGED_SOURCE", "REPLAN_STALLED_REPORTS", "PAUSE_CAPACITY_AND_REBASE")
            else derived["next_falsification_actions"]),
        "contract_review": contract_review, "historical_contract_review": historical_review,
        "unreconciled_contract_history": first_pending is not None,
        "first_unreconciled_contract_review": first_pending,
        "reported_open_leaves": sum(
            1 for node in last["step"]["dod"]["nodes"]
            if not node["depends_on"] and
            derived["states"][node["id"]] != MODEL),
        "contract_drift": contract_drift,
        "source_revision_changed": changed_sha,
        "caller_only_evidence_delta": self_reports_changed,
        "repeated_no_progress_tail": no_progress_tail,
        "decision": decision, "automatic_execution": False,
        "product_accepted": False, "authorization": "NONE",
        "proof_boundary": "SOURCE_REPLAY_AND_CALLER_REPORTS_NOT_TARGET_ATTESTATION",
    }



# PR87: presentation is a *projection* of verified continuation metadata.
# No separate roadmap owner, untrusted user prose, timer, command runner or approval.
_COCKPIT_WHY = {
    "FOLLOW_VALUE_ROUTE": "The aligned value route supplies one planning choice; caller reports cannot discharge its native or external obligations.",
    "PAUSE_CAPACITY_AND_REBASE": "The portable session has reached its round limit; review the evidence before restarting.",
    "REVIEW_CHANGED_CONTRACT": "The declared goal, obligations or verification strategy changed; review affected evidence and the session baseline before rebasing.",
    "REVALIDATE_CHANGED_SOURCE": "The Git revision changed; source-bound evidence must be checked again.",
    "REPLAN_STALLED_REPORTS": "Recent reports show no new source evidence; reconsider the next falsification.",
    "REQUEST_INDEPENDENT_ACCEPTANCE": "No reported DoD leaf remains open; an independent decision is still required.",
    "REQUEST_EXTERNAL_WITNESS": "The next necessary observation belongs to an external reviewer or runtime.",
    "PROPOSE_NEXT_SCOPED_STEP": "A necessary reported DoD leaf remains unresolved; propose one reversible check.",
}


def _cockpit(continuation: dict, commit: str) -> dict:
    """Plain-language decision projection; not an engine or independent witness.

    The caller must first replay the ZIP with _read_archive. None of the
    choices executes actions, authorizes changes, or estimates elapsed time.
    """
    if (not isinstance(continuation, dict) or
            continuation.get("schema") != "cora-chat-continuation-advice/1" or
            continuation.get("decision") not in _COCKPIT_WHY or
            continuation.get("proof_boundary") !=
                "SOURCE_REPLAY_AND_CALLER_REPORTS_NOT_TARGET_ATTESTATION" or
            continuation.get("authorization") != "NONE" or
            continuation.get("product_accepted") is not False or
            continuation.get("automatic_execution") is not False or
            not isinstance(commit, str) or not SHA.fullmatch(commit) or
            type(continuation.get("reported_open_leaves")) is not int or
            not 0 <= continuation["reported_open_leaves"] <= 128 or
            (continuation.get("next_unresolved") is not None and
             (not isinstance(continuation["next_unresolved"], str) or
              not ID.fullmatch(continuation["next_unresolved"])))):
        raise ValueError("unsafe/unverified cockpit projection input")
    decision = continuation["decision"]
    why = _COCKPIT_WHY[decision]
    open_leaves = continuation["reported_open_leaves"]
    return {
        "schema": "cora-chat-cockpit/1",
        "source_commit": commit,
        "evidence_level": "REPLAYED_SOURCE_AND_CALLER_REPORTS_NOT_TARGET_ATTESTATION",
        "status": "HUMAN_DECISION_REQUIRED",
        "what_changed": why,
        "next_unresolved": continuation["next_unresolved"],
        **({"value_next": continuation["value_next"]} if "value_next" in continuation else {}),
        "reported_open_dod_leaves": open_leaves,
        "remaining_phases_estimate": None,
        "time_estimate": None,
        "recommended": ("REPLAN" if decision in (
            "PAUSE_CAPACITY_AND_REBASE", "REVIEW_CHANGED_CONTRACT", "REVALIDATE_CHANGED_SOURCE", "REPLAN_STALLED_REPORTS")
            or (decision == "FOLLOW_VALUE_ROUTE" and continuation["value_next"]["obligation"] is None)
            else "PROPOSE_NEXT_CHECK"),
        "choices": [
            {"id": "EXPLAIN", "label": "Explain what is blocking us"},
            {"id": "REPLAN", "label": "Recalculate the roadmap and explain why"},
            {"id": "PROPOSE_NEXT_CHECK", "label": "Propose one next check (do not execute)"},
        ],
        "execution": "NONE", "authorization": "NONE", "product_accepted": False,
    }



def verify_chat_bundle(path: Path, *, expected_receipt: dict | None = None) -> dict:
    meta, count, latest_hash, commit = _read_archive(Path(path))
    if expected_receipt is not None:
        with zipfile.ZipFile(path) as z:
            actual = _strict_json(z.read(f"iterations/{count:06d}/source-receipt.json"))
        if actual != expected_receipt:
            raise ValueError("chat bundle latest receipt does not match One-Run report")
    continuation = _continuation_from_verified_bundle(Path(path), count)
    return {"schema": "cora-chat-bundle-verification/1", "session_id": meta["session_id"],
            "iterations": count, "last_commit": commit, "last_manifest_sha256": latest_hash,
            "status": "PORTABLE_BYTES_REPLAYED_NOT_INDEPENDENTLY_ATTESTED",
            "authorization": "NONE", "product_status": "BLOCKED_EXTERNAL",
            "continuation": continuation, "cockpit": _cockpit(continuation, commit)}


def append_chat_iteration(bundle: Path, *, repo: Path, step: dict, receipt: dict) -> dict:
    validate_step(step)
    _validate_receipt(receipt)
    _bind_tomography(step, receipt)
    target = Path(bundle).absolute()
    source = Path(repo).resolve(strict=True)
    if target == source or source in target.parents or target.parent == source:
        raise ValueError("chat bundle must stay outside inspected repository")
    if not target.parent.is_dir() or target.is_symlink():
        raise ValueError("chat bundle parent must be a real directory")
    if target.exists() and target.stat().st_nlink > 1:
        raise ValueError("linked archive cannot be rewritten")
    lock = target.with_name(target.name + ".lock")
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError as exc:
        raise ValueError("concurrent chat bundle writer") from exc
    os.close(fd)
    tmp = None
    try:
        if target.exists():
            meta, count, parent, _ = _read_archive(target)
            if step["session_id"] != meta["session_id"] or step["iteration"] != count + 1:
                raise ValueError("append-only chat iteration sequence violation")
        else:
            meta = {"schema": BUNDLE_SCHEMA, "session_id": step["session_id"]}
            count, parent = 0, None
            if step["iteration"] != 1:
                raise ValueError("first chat step must be iteration 1")
        if count >= MAX_ROUNDS:
            raise ValueError("chat bundle round limit")
        if target.exists() and target.stat().st_size > MAX_ARCHIVE_BYTES // 2:
            raise ValueError("chat bundle growth limit")
        trace = _derived(step)
        prefix = f"iterations/{count + 1:06d}"
        contents = {"step.json": _json(step), "source-receipt.json": _json(receipt),
                    "dod.json": _json(trace), "handoff.md": _handoff(step, receipt["commit"], trace)}
        manifest = {"schema": "cora-chat-manifest/1", "sequence": count + 1,
                    "session_id": step["session_id"], "source_commit": receipt["commit"],
                    "previous_sha256": parent,
                    "entries": {n: {"sha256": _hash(b), "bytes": len(b)} for n, b in contents.items()},
                    "authority": "NONE", "product_status": "BLOCKED_EXTERNAL"}
        contents["manifest.json"] = _json(manifest)
        if any(len(v) > MAX_ENTRY_BYTES for v in contents.values()):
            raise ValueError("chat iteration entry too large")
        fd, name = tempfile.mkstemp(prefix=".cora-chat-", suffix=".zip", dir=target.parent)
        os.close(fd)
        tmp = Path(name)
        if target.exists():
            shutil.copyfile(target, tmp)
        with zipfile.ZipFile(tmp, "a", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
            if count == 0:
                z.writestr("meta/session.json", _json(meta))
            for part, content in contents.items():
                z.writestr(_entry(prefix, part), content)
        result = verify_chat_bundle(tmp, expected_receipt=receipt)
        if tmp.stat().st_size > MAX_ARCHIVE_BYTES:
            raise ValueError("chat archive exceeds maximum size")
        os.replace(tmp, target)
        tmp = None
        return result
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)
        lock.unlink(missing_ok=True)


from html import escape


def _render_verified_snapshot(bundle: Path, *, expected_receipt: dict | None = None) -> str:
    """Replay bytes before projecting HTML. No JavaScript, network, or execution."""
    bundle = Path(bundle)
    report = verify_chat_bundle(bundle, expected_receipt=expected_receipt)
    prefix = f'iterations/{report["iterations"]:06d}/'
    with zipfile.ZipFile(bundle) as z:
        step = _strict_json(z.read(prefix + "step.json"))
        trace = _strict_json(z.read(prefix + "dod.json"))
        receipt = _strict_json(z.read(prefix + "source-receipt.json"))
    cockpit = report["cockpit"]
    continuation = report["continuation"]

    def h(value: object) -> str:
        return escape(str(value), quote=True)

    tomography = ""
    reviewed_view = step.get("tomography", {}).get("scope_review")
    if step["schema"] == TOMOGRAPHY_SCHEMA:
        domains = step["tomography"]["domains"]
        tomography = ('<details><summary>Engineering domains and evidence lenses (caller-declared)</summary><ul>' +
                      ''.join('<li>' + h(d['id']) + ' [' + h(d['disposition']) + ']: ' +
                              h(d['reason']) + ' | owner: ' + h(d['owner']) + ' | lenses: ' +
                              h(', '.join(d['lenses'])) + ' | DoD: ' + h(', '.join(d['dod_refs'])) +
                              ' | falsifiers: ' + h(', '.join(d['falsifier_refs'])) + ' | rollback: ' + h(d['rollback']) + '</li>' for d in domains) + '</ul></details>')
    if reviewed_view:
        tomography += ('<details><summary>Scope questions and declared reasons</summary><ul>' +
                       ''.join('<li>' + h(r['id']) + ': ' + h(r['reason']) + ' | domains: ' +
                               h(', '.join(r['domain_refs'])) + '</li>' for r in reviewed_view) + '</ul></details>')
    anchors = {n["id"]: f'dod-{i + 1}' for i, n in enumerate(step["dod"]["nodes"])}
    rows = []
    for node in step["dod"]["nodes"]:
        rows.append(
            f'<tr id="{anchors[node["id"]]}"><th>{h(node["id"])}</th>'
            f'<td>{h(node["acceptance"])}</td><td>{h(node["scope"])}</td>'
            f'<td>{h(trace["states"][node["id"]])}</td>'
            f'<td>{h(", ".join(node["depends_on"]) or "none")}</td></tr>')
    roads = []
    for item in step["roadmap"]:
        links = " ".join(f'<a href="#{anchors[ref]}">{h(ref)}</a>'
                         for ref in item["dod_refs"] if ref in anchors)
        roads.append(f'<li><strong>{h(item["id"])}</strong>: {h(item["action"])} '
                     f'[{h(item["status"])}] {links}</li>')
    gaps = []
    for item in step["gaps"]:
        links = " ".join(f'<a href="#{anchors[ref]}">{h(ref)}</a>'
                         for ref in item["blocks"] if ref in anchors)
        gaps.append(f'<li><strong>{h(item["id"])}</strong>: {h(item["description"])} '
                    f'({links}). Next: {h(item["next_action"])}</li>')
    nav = "".join(f'<a href="#{key}">{label}</a>' for key, label in (
        ("start", "Start here"), ("overview", "Overview"),
        ("dod", "DoD & evidence"), ("roadmap", "Roadmap"),
        ("gaps", "Blockers"), ("actions", "Choices")))
    # One owner: derive copy-only choices from the already replayed ZIP
    # metadata, never from independently unverified target or host claims.
    next_checks = ", ".join(
        f'{a["action_id"]}: {", ".join(a["falsifier_ids"])}'
        for a in continuation["next_falsification_actions"]
    ) or "none selected; follow the current review decision"
    review = continuation["contract_review"]
    historical = continuation["historical_contract_review"]
    pending = continuation["first_unreconciled_contract_review"]
    review_leaves = sorted(set(review["review_leaves"]) | set(historical["review_leaves"])
                           | set(pending["review_leaves"] if pending else []))
    review_text = "; ".join("/".join(c["path"]) + " (" + c["kind"] + ")"
                            for c in review["changes"]) or "none"
    # An instruction for the user to paste, not host execution or an owner.
    shell_instruction = (
        "Reply only in six ordered OneShell sections ESITO | A | B | PROVA | "
        "EDGE | NEXT. A is the proposed answer, B is observed tool work or "
        "NOT_RUN, PROVA is real evidence or NOT_ATTESTED, EDGE is the first "
        "unresolved AND-DoD leaf and NEXT is one reversible action. "
        "Never imply native UI or approval. "
    )
    context = (
        f"Git SHA {receipt['commit']}; first unresolved DoD "
        f"{continuation['next_unresolved'] or 'NONE_REPORTED'}; "
        f"{continuation['reported_open_leaves']} caller-reported open leaves. "
        f"Decision {continuation['decision']}; review obligations "
        f"{', '.join(review_leaves) or 'none'}. "
        "ZIP integrity is not target attestation or release approval. "
        + shell_instruction
    )
    value_next = continuation.get("value_next")
    if value_next is not None:
        # Display exactly the existing One-Run action, not an independently
        # selected caller roadmap action. All text is escaped below.
        context += "Value route NEXT: " + (value_next["question"] or value_next["action"]) + ". "
        if value_next["oracle"]:
            context += " | ".join(str(v) for v in value_next["oracle"].values()) + ". "
        next_checks = "none; follow only the Value Route NEXT above"
    elif "value_next" in continuation:
        # A null projection can mean review, new Git epoch, stall or capacity.
        # Use the existing decision explanation, not a second selection policy.
        context += "Value route suspended; " + cockpit["what_changed"] + " "
        next_checks = "none selected; follow the current continuation decision"
    choices = (
        ("explain", "EXPLAIN",
         context + "Explain A0 and its first unresolved AND-DoD leaf in plain language; "
         "separate SOURCE, TARGET_RUNTIME and EXTERNAL evidence, and identify missing "
         "independent witnesses. Do not approve or execute."),
        ("replan", "REPLAN",
         context + ("Explain or challenge the current unified decision; reconcile before proposing a different NEXT. Do not execute."
                    if "value_next" in continuation else
                    "Re-derive backwards from A0 all AND acceptance leaves and the "
                    "next unresolved leaf; challenge stale assumptions using observed counterexamples, "
                    "reorder one reversible next slice and name its oracle and rollback. Do not execute.")),
        ("propose", "PROPOSE_NEXT_CHECK",
         context + (("Use only that NEXT as a copy-only proposal; do not select a separate caller check. "
                     if value_next is not None else
                     "No ordinary check is selected; resolve the continuation decision first. ") +
                    "Do not execute, merge, or grant release." if "value_next" in continuation else
                    "Caller-proposed check IDs: " + next_checks + ". Select one "
                    "bounded, reversible falsifier for human authorization with expected oracle, affected consumers, "
                    "rollback and pinned Git SHA. Send it only as a proposed coding-agent task "
                    "for explicit authorization. Do not execute, merge, or grant release.")),
    )
    actions = "".join(f'<a class="choice" href="#{key}">{label}</a>'
                      for key, label, _ in choices)
    instructions = "".join(
        f'<section id="{key}"><h3>{label}</h3><p>Copy this into your authorized chat:</p>'
        f'<blockquote>{h(instruction)}</blockquote></section>'
        for key, label, instruction in choices)
    compact = ""
    close_details = ""
    responsive = ""
    if reviewed_view:
        # One visible next derived from existing continuation, never a new choice.
        next_text = (value_next["question"] or value_next["action"]) if value_next else cockpit["recommended"] + ": " + cockpit["what_changed"]
        first = cockpit["next_unresolved"]
        blocker = (cockpit["what_changed"] if cockpit["recommended"] == "REPLAN" else
                   next((n["acceptance"] for n in step["dod"]["nodes"] if n["id"] == first),
                        cockpit["what_changed"]))
        compact = f'''<section id="oneshell" aria-label="CORA OneShell">
<h2>CORA OneShell</h2>
<p data-slot="ESITO"><strong>ESITO</strong> | BLOCKED_EXTERNAL: independent acceptance is still open.</p>
<div data-slot="A"><h3>A | Your goal</h3><p>{h(step['intent'])}</p><p>{h(cockpit['what_changed'])}</p>
<p>Scope review: {len(reviewed_view)} questions considered; reasons are caller-declared, not proof of completeness.</p></div>
<p data-slot="B"><strong>B</strong> | Archive checked. This reader executes no target tests.</p>
<p data-slot="PROVA"><strong>PROVA</strong> | Git <code>{h(receipt['commit'])}</code>. Source receipt and caller reports; independent runtime proof not established.</p>
<p data-slot="EDGE"><strong>EDGE</strong> | {h(blocker)} Independent acceptance remains open.</p>
<p data-slot="NEXT"><strong>NEXT</strong> | {h(next_text)} Copy-only; authorization is separate.</p>
</section><details id="technical"><summary>Technical evidence and roadmap</summary>'''
        close_details = "</details>"
        responsive = """
*{box-sizing:border-box}body{width:100%;padding:1rem;overflow-wrap:anywhere}
section,details,table,td,th,blockquote{min-width:0;max-width:100%;overflow-wrap:anywhere}
table{table-layout:fixed}td,th{padding:.35rem}summary{cursor:pointer;color:#155e75;font-weight:600}
:focus-visible{outline:3px solid #155e75;outline-offset:3px}
#oneshell{border:1px solid #64748b}#oneshell h3{font-size:1.1rem}#oneshell [data-slot]{border-top:1px solid #d6d3d1;padding-top:.5rem}
@media(max-width:600px){table,thead,tbody,tr,th,td{display:block;width:100%}thead{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}tbody tr{border:1px solid #d6d3d1;margin:.5rem 0}td,th{border:0}
tbody td::before{display:block;font-weight:600}tbody td:nth-of-type(1)::before{content:"Acceptance"}tbody td:nth-of-type(2)::before{content:"Scope"}tbody td:nth-of-type(3)::before{content:"State"}tbody td:nth-of-type(4)::before{content:"Depends on"}}
"""
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>CORA verified ZIP navigator</title>
<style>
body{{font:16px/1.5 system-ui,sans-serif;color:#1f2937;background:#f7f6f3;max-width:1000px;margin:auto;padding:1rem 1.5rem}}
nav{{display:flex;gap:1rem;flex-wrap:wrap;margin:1rem 0}}a{{color:#155e75}}
section{{background:white;border:1px solid #d6d3d1;border-radius:.5rem;margin:1rem 0;padding:1rem}}
table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d6d3d1;text-align:left;padding:.5rem;vertical-align:top}}
th{{background:#f2f4f7}}.choice{{display:inline-block;border:1px solid #475569;padding:.5rem;margin:.3rem;border-radius:.4rem}}
code{{overflow-wrap:anywhere}}blockquote{{border-left:3px solid #334155;padding:.5rem 1rem}}:target{{outline:2px solid #0e7490}}
{responsive}
</style></head><body>
<header><h1>CORA — verified ZIP decision navigator</h1>
<p><strong>Read-only, offline and non-executing.</strong> Not a live ChatGPT plugin. Links navigate only within this document.</p>
{('<nav aria-label="Decision navigation">' + nav + '</nav>') if not reviewed_view else ""}</header><main>
{compact}
{('<nav aria-label="Decision navigation">' + nav + '</nav>') if reviewed_view else ""}
<section id="start"><h2>Start here — four beginner steps</h2>
<ol><li><strong>Read Overview:</strong> note the exact Git SHA, the reported state and the first open condition.</li>
<li><strong>Inspect DoD, Roadmap and Blockers:</strong> each necessary AND condition needs evidence; a caller's report is not independent proof.</li>
<li><strong>Open Choices:</strong> EXPLAIN explains the blocker, REPLAN challenges the backwards roadmap, PROPOSE_NEXT_CHECK offers one copy-only test for your chat.</li>
<li><strong>Before any change:</strong> authorize a separate agent and runner for the selected reversible slice. Review tests, remaining risks and rollback; clicking this file never executes.</li></ol>
<p><strong>Path A:</strong> use a ChatGPT Project for a proposed plan; no runner = METHOD_ONLY / NOT_RUN.
<strong>Path B:</strong> only an authorized coding tool and real target tests can materialize and check a slice. This HTML is a source-bound handoff, not an approval.</p></section>
<section id="overview"><h2>Current decision</h2>
<p><strong>Declared intent:</strong> {h(step["intent"])}</p>
<p><strong>Status:</strong> {h(cockpit["status"])} |
<strong>Recommended:</strong> {h(cockpit["recommended"])} |
<strong>Reported open leaves:</strong> {h(cockpit["reported_open_dod_leaves"])}</p>
<p><strong>Why:</strong> {h(cockpit["what_changed"])}</p>
<p><strong>Next unresolved:</strong> {h(cockpit["next_unresolved"])}</p>
{('<p><strong>Value route NEXT:</strong> ' + h(value_next['question'] or value_next['action']) + '</p>') if value_next else ''}
<p><strong>Latest contract changes:</strong> {h(review_text)}</p>
<p><strong>Baseline obligations requiring review:</strong> {h(", ".join(review_leaves) or "none")}. Review is not revalidation or authorization.</p>
<p><strong>Git SHA:</strong> <code>{h(receipt["commit"])}</code> |
<strong>Session:</strong> {h(report["session_id"])} |
<strong>Round:</strong> {h(report["iterations"])}</p>
<p><strong>Unknown:</strong> remaining time, remaining phases, product acceptance, reviewer and host authority.</p></section>
<section id="dod"><h2>AND obligations and evidence</h2>
<p>States are derived from caller reports in a verified ZIP, not independently witnessed target behavior.</p>
{tomography}<table><thead><tr><th>ID</th><th>Acceptance</th><th>Scope</th><th>State</th><th>Depends on</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table></section>
<section id="roadmap"><h2>Reported roadmap</h2>{('<p>Caller history, not the combined NEXT.</p>') if "value_next" in continuation else ''}<ol>{''.join(roads)}</ol></section>
<section id="gaps"><h2>Unresolved gaps</h2><ul>{''.join(gaps)}</ul></section>
<section id="actions"><h2>Human choices — none executes</h2>{actions}
<p><strong>Suggested check:</strong> {h(next_checks)}</p></section>
{instructions}
<section id="boundary"><h2>Proof boundary</h2><p>{h(report["status"])}</p>
<p>Authorization: NONE. Product: BLOCKED_EXTERNAL. No link writes Git, runs tests, approves a release or automatically replans. Reverify and reopen the latest ZIP after each iteration.</p></section>
{close_details}</main></body></html>
"""

def render_verified_cockpit(bundle: Path, *, expected_receipt: dict | None = None) -> str:
    """Copy once into a private snapshot; verify and render the same ZIP bytes."""
    source = Path(bundle)
    if source.is_symlink() or not source.is_file() or source.stat().st_size > MAX_ARCHIVE_BYTES:
        raise ValueError("invalid or oversized chat archive")
    with tempfile.TemporaryDirectory(prefix="cora-cockpit-snapshot-") as temp:
        stable = Path(temp) / "verified-session.zip"
        shutil.copyfile(source, stable)
        return _render_verified_snapshot(stable, expected_receipt=expected_receipt)
