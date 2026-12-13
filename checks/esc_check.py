#!/usr/bin/env python3
"""ESC format check (read-only). Standard library only, Python 3.10+.

Checks every catalog entry, lens and stack spec against its schema in formats/
(a small JSON Schema subset; specs are read from stacks/, from each guides/**/stack-spec.json and from the
spec a --plan names) and cross-checks ids (layers, hosting modes,
maturity levels, relations, lens assumptions). It also checks the guide template
in guides/template (checks/guide_checks.py) and, for each --plan given, one
generated guide plan and its checkpoints.

Output: sorted JSON, then PASS or STOP on the last line. Exit 0 only on PASS.
Run from anywhere:  python3 checks/esc_check.py [repo_root] [--plan path/to/guide/plan.yaml ...]
"""
import argparse
from datetime import date
import math
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import asset_checks  # noqa: E402  (sits beside this file)
import guide_checks  # noqa: E402  (sits beside this file)

ROOT = Path(__file__).resolve().parent.parent
errors = []


def err(path, msg):
    errors.append({"file": str(path), "problem": msg})


def no_dupes(pairs):
    keys = [k for k, _ in pairs]
    if len(keys) != len(set(keys)):
        raise ValueError("duplicate key")
    return dict(pairs)


def load(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=no_dupes)
    except Exception as e:  # unreadable or invalid JSON
        err(shown_path(Path(path)), "cannot read JSON (invalid or duplicate keys)" if isinstance(e, ValueError) else f"cannot read JSON: {type(e).__name__}")
        return None


TYPES = {"object": dict, "array": list, "string": str, "boolean": bool,
         "number": (int, float), "integer": int, "null": type(None)}


def is_type(value, name):
    if name in ("number", "integer") and isinstance(value, bool):
        return False
    return isinstance(value, TYPES[name])


def validate(value, schema, where, path):
    """Validate value against the schema subset used by formats/*.schema.json."""
    if "const" in schema and value != schema["const"]:
        err(path, f"{where}: has the wrong fixed value")
    if "enum" in schema and value not in schema["enum"]:
        err(path, f"{where}: is not one of the allowed values")
    t = schema.get("type")
    if t:
        names = t if isinstance(t, list) else [t]
        if not any(is_type(value, n) for n in names):
            err(path, f"{where}: expected {t}")
            return
    if "minimum" in schema and is_type(value, "number") and value < schema["minimum"]:
        err(path, f"{where}: below {schema['minimum']}")
    if isinstance(value, str):
        if "\n" in value and "pattern" in schema:
            err(path, f"{where}: contains a line break")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            err(path, f"{where}: does not match pattern {schema['pattern']}")
        if "maxLength" in schema and len(value) > schema["maxLength"]:
            err(path, f"{where}: longer than {schema['maxLength']} characters")
        if schema.get("format") == "uri" and not re.match(r"^https?://\S+$", value):
            err(path, f"{where}: not an http(s) link")
    if isinstance(value, list):
        if "minItems" in schema and len(value) < schema["minItems"]:
            err(path, f"{where}: needs at least {schema['minItems']} item(s)")
        if schema.get("uniqueItems") and len({json.dumps(v, sort_keys=True) for v in value}) != len(value):
            err(path, f"{where}: lists the same item twice")
        if "items" in schema:
            for i, item in enumerate(value):
                validate(item, schema["items"], f"{where}[{i}]", path)
    if isinstance(value, dict):
        props = schema.get("properties", {})
        for key in schema.get("required", []):
            if key not in value:
                err(path, f"{where}: missing required '{key}'")
        if schema.get("additionalProperties") is False:
            for key in value:
                if key not in props:
                    err(path, f"{where}: unexpected property '{key}'")
        for key, sub in props.items():
            if key in value:
                validate(value[key], sub, f"{where}.{key}", path)


DATE_FIELDS = {"checked": r"^\d{4}-\d{2}-\d{2}$", "created": r"^\d{4}-\d{2}-\d{2}$",
               "accessed": r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2} Pacific$"}


def check_dates(node, path, where="$"):
    """The schemas describe these formats in prose only; enforce them here."""
    if isinstance(node, dict):
        for k, v in node.items():
            if k in DATE_FIELDS and isinstance(v, str) and not re.match(DATE_FIELDS[k], v):
                err(path, f"{where}.{k}: wrong date format")
            check_dates(v, path, f"{where}.{k}")
    elif isinstance(node, list):
        for i, v in enumerate(node):
            check_dates(v, path, f"{where}[{i}]")


def rel(p):
    return p.relative_to(ROOT)


def shown_path(p):
    """The path as printed in messages: inside the repo it is relative to the root; a plan's spec may sit outside."""
    try:
        return p.relative_to(ROOT)
    except ValueError:
        return p


def as_list(x):
    return x if isinstance(x, list) else []


def as_dict(x):
    return x if isinstance(x, dict) else {}


def strs(x):
    """Only hashable strings take part in id cross-checks; wrong types are reported by validate()."""
    return [i for i in as_list(x) if isinstance(i, str)]


ENTRY_V02 = ("plan_required", "quota", "data_use", "retired", "stale_after")
ENTRY_V03 = ("floors", "acts_on_accounts", "deterministic", "llm_role", "feed", "asset_classes")
ENTRY_V04 = ('capture_role', 'terms_url', 'access_rights', 'status', 'blocked_by', 'rights', 'rights_evidence', 'ai_preferences', 'runtime', 'lifecycle')
RELATIONS_V04 = ('runs_inside', 'depends_on', 'part_of', 'cross_checks')
CHECKS_V04 = ('rights-cover-use', 'component-without-host', 'runtime-range-overlap', 'two-engines', 'agent-without-rules-gate', 'flow-incomplete', 'link-contract-match')


def check_entry_facets(e, path):
    """Semantic checks not covered by the small JSON Schema subset."""
    if any(k in e for k in ENTRY_V02) and e.get("format_version") not in ("0.2", "0.3", "0.4"):
        err(path, "uses a format 0.2 entry facet but format_version is not 0.2 or later")
    if any(k in e for k in ENTRY_V03) and e.get("format_version") not in ("0.3", "0.4"):
        err(path, "uses a format 0.3 entry facet but format_version is not 0.3")
    uses_v04 = (any(k in e for k in ENTRY_V04) or e.get("kind") == "source"
                or any(k in as_dict(e.get("relations")) for k in RELATIONS_V04))
    if uses_v04 and e.get("format_version") != "0.4":
        err(path, "uses a format 0.4 entry facet but format_version is not 0.4")
    if e.get("kind") == "source":
        for k in ("status", "rights", "rights_evidence"):
            if k not in e:
                err(path, f"source is missing {k}")
    if e.get("status") == "blocked" and "blocked_by" not in e:
        err(path, "blocked source needs blocked_by")
    piece_names = {p.get("piece") for p in as_list(e.get("pieces")) if isinstance(p, dict)}
    seen_floor = set()
    for raw in as_list(e.get("floors")):
        f = as_dict(raw)
        piece = f.get("piece")
        if isinstance(piece, str) and piece not in piece_names:
            err(path, "entry.floors: piece is not one of the entry's pieces")
        if piece is None and len(piece_names) > 1:
            err(path, "entry.floors: name the piece when the entry has more than one")
        key = (piece if isinstance(piece, str) else None, f.get("min") if isinstance(f.get("min"), str) else None)
        if key in seen_floor:
            err(path, "entry.floors: the same piece and minimum appear twice")
        seen_floor.add(key)
        if as_dict(f.get("source")).get("type") in ("prior-report", "lead"):
            err(path, "entry.floors: a floor needs an official source, not a prior report or lead")
    evidence = as_dict(e.get("evidence"))
    if evidence.get("sources") == [] and evidence.get("grade") != "unchecked":
        err(path, "entry.evidence: empty sources require unchecked grade")
    retired = e.get("retired")
    if isinstance(retired, str):
        try:
            date.fromisoformat(retired)
        except ValueError:
            err(path, "entry.retired: not a real calendar date")
    quota = e.get("quota")
    rows = [quota] if isinstance(quota, dict) else as_list(quota)
    seen = set()
    for raw in rows:
        q = as_dict(raw)
        unit, scope = q.get("unit"), q.get("scope")
        if isinstance(unit, str) and isinstance(scope, str):
            reset = q.get("reset")
            key = (scope, unit, reset if isinstance(reset, str) else None)
            if key in seen:
                err(path, "entry.quota: duplicate scope, unit and reset")
            seen.add(key)
        amount = q.get("amount")
        if isinstance(amount, float) and not math.isfinite(amount):
            err(path, "entry.quota.amount: must be finite")


def is_retired(e):
    # An explicit retirement marker excludes the whole entry from selection.
    # Malformed markers independently fail entry validation.
    return isinstance(as_dict(e).get("retired"), str)


V02_TOP = ("environments", "instances", "agent_level_default")
V02_CHOICE = ("excluded_pieces", "pending_pieces", "build_after", "approval_tier", "assets", "when")


def sid(x):
    """Only strings take part in id lookups; wrong types are reported by validate()."""
    return x if isinstance(x, str) else None


def entry_pieces(e):
    """Piece name -> set of hosting-mode ids the entry lists for it."""
    out = {}
    for pc in map(as_dict, as_list(as_dict(e).get("pieces"))):
        name = pc.get("piece")
        if isinstance(name, str):
            out[name] = {as_dict(m).get("mode") for m in as_list(pc.get("modes"))}
    return out


def trading_layers(layers):
    """Layer ids under the trading layer (any depth), from formats/layers.json rows."""
    parent = {as_dict(x).get("id"): as_dict(x).get("parent") for x in as_list(layers)}
    out = set()
    for lid in parent:
        n, seen = lid, set()
        while isinstance(n, str) and n not in seen:
            seen.add(n)
            if n == "trading":
                out.add(lid)
                break
            n = parent.get(n)
    return out


def asset_class_coverage(s, choices, entries, layers):
    """Per spec asset class: ok (a chosen trading entry lists it), fail (every chosen trading entry
    records its asset classes and none lists it) or unknown. Returns {class: result}."""
    tl = trading_layers(layers)
    chosen = [entries.get(c.get("entry")) for c in choices
              if c.get("status") == "chosen" and c.get("layer") in tl and isinstance(c.get("entry"), str)]
    chosen = [e for e in chosen if e is not None]
    out = {}
    for cls in strs(s.get("asset_classes")):
        if any(cls in strs(e.get("asset_classes")) for e in chosen):
            out[cls] = "ok"
        elif chosen and all("asset_classes" in e for e in chosen):
            out[cls] = "fail"
        else:
            out[cls] = "unknown"
    return out


def check_asset_classes(s, path, choices, entries, layers):
    """A 0.3 spec with asset_classes states one asset-classes-covered check whose result matches the catalog."""
    if "asset_classes" not in s or layers is None:
        return
    cov = asset_class_coverage(s, choices, entries, layers)
    want = "fail" if "fail" in cov.values() else "unknown" if "unknown" in cov.values() else "ok"
    rows = [as_dict(x) for x in as_list(s.get("checks")) if as_dict(x).get("check") == "asset-classes-covered"]
    if len(rows) != 1:
        err(path, "a spec with asset_classes needs exactly one asset-classes-covered check")
    elif rows[0].get("result") != want:
        err(path, "asset-classes-covered result does not match the chosen trading entries")


def fitness_04(spec, entries, layer_metadata=None, spec_index=None):
    """Read-only fitness results for 0.4. No absent fact is treated as permission.

    Return (checks, unknown-rights entry IDs). The latter are for validating
    gap records; emitted diagnostics contain no supplied data values.
    """
    if spec.get("format_version") != "0.4":
        return [], set()
    choices = [c for c in map(as_dict, as_list(spec.get("choices")))
               if c.get("status") == "chosen"]
    selected = {sid(c.get("entry")) for c in choices}
    selected.discard(None)
    missing = any(sid(c.get("entry")) not in entries for c in choices)
    facts = {eid: as_dict(entries[eid]) for eid in selected if eid in entries}
    out = []

    def emit(name, result, level, msg):
        out.append({"check": name, "result": result,
                    "severity": level if result in ("warn", "fail") else "info", "msg": msg})

    # Hosts are alternatives, not a requirement to select every host.
    hosts = [strs(as_dict(e.get("relations")).get("runs_inside")) for e in facts.values()]
    absent_host = any(h and not (set(h) & selected) for h in hosts)
    emit("component-without-host", "fail" if absent_host else "unknown" if missing else "ok", "error",
         "a selected component lacks a selected host" if absent_host else
         "some selected entry facts are missing" if missing else "no recorded host requirement is unmet")

    # PEP 440 intersection, not sampled versions or lexical comparisons.
    ranges = [as_dict(e.get("runtime")).get("python") for e in facts.values() if "runtime" in e]
    if not ranges:
        emit("runtime-range-overlap", "unknown", "error", "no recorded Python ranges to intersect")
    else:
        try:
            from packaging.specifiers import SpecifierSet, InvalidSpecifier
            from packaging.version import Version
            from packaging import __version__
            if Version(__version__) < Version("26.3") or not hasattr(SpecifierSet, "is_unsatisfiable"):
                raise ImportError("range API unavailable")
            intersection = SpecifierSet()
            for value in ranges:
                if not isinstance(value, str) or not value.strip():
                    raise ValueError("missing range")
                intersection &= SpecifierSet(value)
            incompatible = intersection.is_unsatisfiable()
            emit("runtime-range-overlap", "fail" if incompatible else "unknown" if missing else "ok", "error",
                 "recorded Python ranges have empty intersection" if incompatible else
                 "some selected entry facts are missing" if missing else "recorded Python ranges overlap; unstated runtimes are not certified")
        except (ImportError, AttributeError):
            emit("runtime-range-overlap", "unknown", "error", "UNRUN: packaging >=26.3 range API unavailable")
        except (ValueError, InvalidSpecifier, TypeError):
            emit("runtime-range-overlap", "unknown", "error", "one or more recorded Python ranges cannot be interpreted")

    engines = {sid(c.get("entry")) for c in choices if c.get("layer") == "trading-backtest"}
    engine_facts = [facts.get(eid, {}) for eid in engines]
    deterministic = [e for e in engine_facts if e.get("deterministic") is True]
    classes = [frozenset(strs(e.get("asset_classes"))) for e in deterministic]
    duplicate = any(a and a == b for i, a in enumerate(classes) for b in classes[i+1:])
    uncertain = len(engines) > 1 and any(e.get("deterministic") not in (True, False) or
                (e.get("deterministic") is True and not strs(e.get("asset_classes"))) for e in engine_facts)
    emit("two-engines", "warn" if duplicate else "unknown" if uncertain else "ok", "warning",
         "two deterministic engines cover the same asset classes" if duplicate else
         "engine determinism or asset classes are unstated" if uncertain else "no recorded duplicate deterministic engines")
    covered = {sid(c.get("layer")) for c in choices if sid(c.get("entry")) in facts}
    agent = any(e.get("llm_role") in ("research", "core") for e in facts.values())
    no_rules = agent and "trading-rules" not in covered
    emit("agent-without-rules-gate", "warn" if no_rules else "unknown" if missing else "ok", "warning",
         "a selected research/core agent has no selected trading-rules layer" if no_rules else
         "some selected entry facts are missing" if missing else "no recorded agent lacks a rules layer")
    domain = sid(spec.get("domain"))
    domains = [d for d in map(as_dict, as_list(as_dict(layer_metadata).get("domains"))) if d.get("id") == domain]
    if domain is None or len(domains) != 1:
        emit("flow-incomplete", "unknown", "warning", "explicit domain metadata is missing or ambiguous")
    else:
        required = set(strs(domains[0].get("required_layers")))
        flow = as_list(as_dict(layer_metadata).get("flow"))
        relevant = [(sid(e.get("from")), sid(e.get("to"))) for e in map(as_dict, flow)
                    if sid(e.get("from")) in required and sid(e.get("to")) in required]
        incomplete = any(a not in covered or b not in covered for a, b in relevant)
        emit("flow-incomplete", "warn" if incomplete else "unknown" if not relevant else "ok", "warning",
             "a required domain flow endpoint is unfilled" if incomplete else
             "no required domain flow edges are recorded" if not relevant else "recorded required flow endpoints are selected")

    unknown_rights, denied = set(), False
    operations = {"fetch", "retain", "extract", "embed", "export", "publish"}
    for c in choices:
        eid = sid(c.get("entry"))
        e = facts.get(eid, {})
        if e.get("kind") != "source":
            continue
        planned = strs(c.get("source_operations"))
        if not planned or e.get("status") not in ("usable", "blocked"):
            unknown_rights.add(eid)
        if e.get("status") == "blocked":
            denied = True
        for operation in planned:
            status = as_dict(as_dict(e.get("rights")).get(operation)).get("status")
            if status == "disallowed":
                denied = True
            elif operation not in operations or status != "allowed":
                unknown_rights.add(eid)
    emit("rights-cover-use", "fail" if denied else "unknown" if unknown_rights or missing else "ok", "error",
         "a selected source is blocked or a planned operation is disallowed" if denied else
         "source operation scope or rights are not established" if unknown_rights or missing else "no recorded planned source operation lacks permission")

    unmatched = unknown_link = False
    for link in map(as_dict, as_list(spec.get("links"))):
        peer_id = sid(link.get("to_spec"))
        peers = as_list(as_dict(spec_index).get(peer_id))
        if peer_id == spec.get("spec_id"):
            unmatched = True
            continue
        if len(peers) != 1:
            unknown_link = True
            continue
        peer = as_dict(peers[0])
        direction = {"export": "import", "import": "export"}.get(sid(link.get("direction")))
        matches = [p for p in map(as_dict, as_list(peer.get("links")))
                   if p.get("to_spec") == spec.get("spec_id") and p.get("dataset") == link.get("dataset")
                   and p.get("direction") == direction]
        if len(matches) != 1 or any(matches[0].get(k) != link.get(k) for k in ("contract_ref", "version")):
            unmatched = True
            continue
        def pins(doc):
            return [c for w in map(as_dict, as_list(doc.get("custom_work")))
                    for c in map(as_dict, as_list(w.get("contracts")))
                    if c.get("path") == link.get("contract_ref") and c.get("version") == link.get("version")]
        a, b = pins(spec), pins(peer)
        if len(a) != 1 or len(b) != 1:
            unknown_link = True
        else:
            ha, hb = a[0].get("sha256"), b[0].get("sha256")
            if not all(isinstance(h, str) and re.fullmatch(r"[a-fA-F0-9]{64}", h) for h in (ha, hb)):
                unknown_link = True
            elif ha.lower() != hb.lower() or a[0].get("kind") != b[0].get("kind"):
                unmatched = True
    emit("link-contract-match", "fail" if unmatched else "unknown" if unknown_link else "ok", "error",
         "a local peer link is missing, ambiguous or has a different contract/version/hash" if unmatched else
         "peer spec or contract pin absent or ambiguous; no remote lookup performed" if unknown_link else "recorded peer link declarations and contract pins match; actual bytes require verification")
    return out, unknown_rights


def check_fitness_04(spec, path, entries, layer_metadata=None, spec_index=None, fitness=None):
    rows, rights_unknown = fitness_04(spec, entries, layer_metadata, spec_index)
    if not rows:
        return
    for row in rows:
        name, result = row["check"], row["result"]
        declared = [x for x in map(as_dict, as_list(spec.get("checks"))) if x.get("check") == name]
        if len(declared) > 1 or (declared and declared[0].get("result") != result):
            err(path, name + ": declared result differs from recomputation or is duplicated")
        if row["severity"] == "error":
            err(path, name + ": " + row["msg"])
        if fitness is not None:
            fitness.append({"file": str(path), **row})
    gap_ids = {eid for g in map(as_dict, as_list(spec.get("gaps"))) if g.get("kind") == "rights-unknown"
               for eid in strs(g.get("between"))}
    if rights_unknown - gap_ids:
        err(path, "rights-unknown: a selected source with unstated rights needs a gap identifying that source")
    if fitness is not None and rights_unknown:
        fitness.append({"file": str(path), "gap": "rights-unknown", "count": len(rights_unknown),
                        "msg": "one or more selected sources have unstated rights"})
    for field in ("never_store", "egress_allow"):
        items = strs(spec.get(field))
        if any(not x.strip() or x != x.strip() for x in items):
            err(path, field + ": empty or padded list item")
        if field == "egress_allow" and len({x.lower() for x in items}) != len(items):
            err(path, "egress_allow: duplicate case-insensitive domain")
        enforcement = as_dict(as_dict(spec.get("policy_enforcement")).get(field))
        if enforcement and (field not in spec or not str(enforcement.get("enforced_by", "")).strip()):
            err(path, field + ": enforcement requires a stated list and nonempty enforcer")
    for c in map(as_dict, as_list(spec.get("choices"))):
        if "source_operations" in c and as_dict(entries.get(sid(c.get("entry")))).get("kind") != "source":
            err(path, "source_operations: choice must name a source entry")
        if "admit_when" in c:
            gate = as_dict(c["admit_when"])
            if any(not isinstance(gate.get(k), str) or not gate[k].strip() for k in ("baseline", "evaluation", "metric")):
                err(path, "admit_when: baseline, evaluation and metric must be nonempty")
            threshold = gate.get("threshold")
            if not isinstance(threshold, (int, float)) or isinstance(threshold, bool) or (isinstance(threshold, float) and not math.isfinite(threshold)):
                err(path, "admit_when: threshold must be finite")


def check_stack(s, path, entries, layer_ids, mode_ids, asset_ids, layers=None, layer_metadata=None, spec_index=None, fitness=None):
    """Cross-checks for one stack spec (format 0.1 and 0.2). Messages never echo values."""
    v02 = s.get("format_version") in ("0.2", "0.3", "0.4")
    v03 = s.get("format_version") in ("0.3", "0.4")
    uses_v03 = "asset_classes" in s or any(as_dict(x).get("check") == "asset-classes-covered" for x in as_list(s.get("checks")))
    if uses_v03 and not v03:
        err(path, "uses a format 0.3 field or value but format_version is not 0.3")
    choices = [as_dict(c) for c in as_list(s.get("choices"))]
    uses_v04 = (any(k in s for k in ("links", "never_store", "egress_allow", "domain", "policy_enforcement"))
                or any(k in c for c in choices for k in ("admit_when", "source_operations"))
                or any(isinstance(x, dict) for x in as_list(s.get("custom_work")))
                or any(as_dict(x).get("check") in CHECKS_V04 for x in as_list(s.get("checks")))
                or any(as_dict(x).get("kind") == "rights-unknown" for x in as_list(s.get("gaps"))))
    if uses_v04 and s.get("format_version") != "0.4":
        err(path, "uses a format 0.4 field or value but format_version is not 0.4")
    uses_v02 = any(k in s for k in V02_TOP) or any(k in c for c in choices for k in V02_CHOICE) \
        or any("instance" in as_dict(pm) for c in choices for pm in as_list(c.get("piece_modes"))) \
        or any(as_dict(x).get("check") == "restore-drill-planned" for x in as_list(s.get("checks")))
    if uses_v02 and not v02:
        err(path, "uses a format 0.2 field or value but format_version is not 0.2 or later")
    for m in strs(s.get("preferred_modes")):
        if m not in mode_ids:
            err(path, "unknown hosting mode id")

    envs = {}
    for env in map(as_dict, as_list(s.get("environments"))):
        eid = sid(env.get("id"))
        if eid in envs:
            err(path, "duplicate environment id")
        if isinstance(eid, str):
            envs[eid] = env
        if sid(env.get("mode")) not in mode_ids:
            err(path, "environment names an unknown hosting mode")

    instances = {}
    for ins in map(as_dict, as_list(s.get("instances"))):
        iid = sid(ins.get("id"))
        if iid in instances:
            err(path, "duplicate instance id")
        if isinstance(iid, str):
            instances[iid] = ins
        e = entries.get(sid(ins.get("entry")))
        if e is None:
            err(path, "instance names an entry that does not exist")
            continue
        if is_retired(e):
            err(path, "instance names a retired entry")
        pcs = entry_pieces(e)
        if sid(ins.get("piece")) not in pcs:
            err(path, "instance names a piece its entry does not have")
        elif sid(ins.get("mode")) not in pcs[ins["piece"]]:
            err(path, "instance mode is not listed for that piece")
        if "environment" in ins:
            env = envs.get(sid(ins["environment"]))
            if env is None:
                err(path, "instance names an environment that does not exist")
            elif env.get("mode") != ins.get("mode"):
                err(path, "instance mode differs from its environment's mode")

    spec_layers = {sid(c.get("layer")) for c in choices}
    referenced = set()
    seen_chosen = set()
    after = {}
    for c in choices:
        layer = sid(c.get("layer"))
        if layer not in layer_ids:
            err(path, "choice names an unknown layer")
        val = c.get("entry")
        e = None
        if isinstance(val, str):
            e = entries.get(val)
            if e is None:
                err(path, "choice names an entry that does not exist")
        for eid in strs(c.get("entries")):
            if eid not in entries:
                err(path, "choice names an entry that does not exist")
        if c.get("status") == "undecided" and e is not None and is_retired(e):
            err(path, "undecided choice names a retired entry")
        if c.get("status") == "chosen":
            if e is not None and is_retired(e):
                err(path, "chosen choice names a retired entry")
            if "entry" not in c:
                err(path, "chosen choice has no entry")
            key = (layer, val)
            if isinstance(layer, str) and isinstance(val, str):
                if key in seen_chosen:
                    err(path, "two chosen rows name the same entry for the same layer")
                seen_chosen.add(key)
        has_pieces = any(k in c for k in ("piece_modes", "excluded_pieces", "pending_pieces"))
        if has_pieces and "entry" not in c:
            err(path, "piece fields need an entry")
        if e is not None:
            pcs = entry_pieces(e)
            used, excluded, pending, pairs = set(), set(), set(), set()
            for pm in map(as_dict, as_list(c.get("piece_modes"))):
                piece = sid(pm.get("piece"))
                if piece not in pcs:
                    err(path, "piece_modes names a piece the entry does not have")
                    continue
                used.add(piece)
                pair = (piece, sid(pm.get("mode")))
                if pair in pairs:
                    err(path, "piece_modes lists the same piece and mode twice")
                pairs.add(pair)
                if pair[1] not in pcs[piece]:
                    err(path, "piece_modes mode is not listed for that piece")
                if "instance" in pm:
                    referenced.add(sid(pm["instance"]))
                    ins = instances.get(sid(pm["instance"]))
                    if ins is None:
                        err(path, "piece_modes names an instance that does not exist")
                    elif (ins.get("entry"), ins.get("piece"), ins.get("mode")) != (val, piece, pm.get("mode")):
                        err(path, "piece_modes instance does not match its entry, piece and mode")
            for key, bucket in (("excluded_pieces", excluded), ("pending_pieces", pending)):
                for x in map(as_dict, as_list(c.get(key))):
                    piece = sid(x.get("piece"))
                    if piece not in pcs:
                        err(path, f"{key} names a piece the entry does not have")
                        continue
                    if piece in bucket:
                        err(path, f"{key} lists a piece twice")
                    bucket.add(piece)
            if (used & excluded) or (used & pending) or (excluded & pending):
                err(path, "a piece is in more than one of piece_modes, excluded_pieces and pending_pieces")
            if v02 and c.get("status") == "chosen" and set(pcs) - used - excluded - pending:
                err(path, "format 0.2: a piece of the chosen entry is not stated (use, exclude or mark pending)")
        if e is not None and e.get("acts_on_accounts") is True and "approval_tier" in c and c.get("approval_tier") != "C":
            err(path, "a choice whose entry can act on accounts needs approval_tier C")
        for a in map(as_dict, as_list(c.get("assets"))):
            if sid(a.get("asset")) not in asset_ids:
                err(path, "choice names an asset that does not exist")
        targets = strs(c.get("build_after"))
        for t in targets:
            if t not in spec_layers:
                err(path, "build_after names a layer with no choice in this spec")
        if isinstance(layer, str):
            after.setdefault(layer, set()).update(targets)

    if set(instances) - referenced:
        err(path, "an instance is not used by any piece_modes row")
    state = {}

    def cyclic(n):
        if state.get(n) == 1:
            return True
        if state.get(n) == 2:
            return False
        state[n] = 1
        hit = any(cyclic(m) for m in after.get(n, ()))
        state[n] = 2
        return hit
    if any(cyclic(n) for n in list(after)):
        err(path, "build_after has a cycle")

    check_asset_classes(s, path, choices, entries, layers)
    check_fitness_04(s, path, entries, layer_metadata, spec_index, fitness)
    assessment = guide_checks.catalog_prerequisites(s.get("choices"), entries, layers)
    for problem in guide_checks.prerequisite_check_problems(s, assessment):
        err(path, problem)

    for chk in map(as_dict, as_list(s.get("checks"))):
        for eid in strs(chk.get("entries")):
            if eid not in entries:
                err(path, "check names an entry that does not exist")
    for g in map(as_dict, as_list(s.get("gaps"))):
        for b in strs(g.get("between")):
            if b not in entries and b not in layer_ids:
                err(path, "gap between names neither an entry nor a layer")



def main(argv=None):
    global ROOT
    ap = argparse.ArgumentParser(description="ESC format check (read-only).")
    ap.add_argument("root", nargs="?", help="repository root (default: the repository this file is in)")
    ap.add_argument("--plan", action="append", default=[], metavar="PLAN_YAML",
                    help="also check this generated guide plan, its spec hash and its checkpoints.yaml")
    args = ap.parse_args(sys.argv[1:] if argv is None else argv)
    if args.root:
        ROOT = Path(args.root)
    f = ROOT / "formats"
    schemas = {n: load(f / f"{n}.schema.json") for n in ("entry", "lens", "stack-spec", "asset")}
    layers, modes, maturity = (as_dict(load(f / n)) for n in ("layers.json", "hosting-modes.json", "maturity.json"))
    layer_ids = {x.get("id") for x in as_list(layers.get("layers")) if isinstance(x, dict)}
    if "flow" in layers or "domains" in layers:
        if layers.get("format_version") != "0.4":
            err(f / "layers.json", "flow and domains require layer format 0.4")
        flow_schema = {"type": "array", "items": {"type": "object", "required": ["from", "to", "direction"],
            "additionalProperties": False, "properties": {"from": {"type": "string"}, "to": {"type": "string"},
            "direction": {"enum": ["outbound", "inbound", "bi-directional", "unknown"]}}}}
        domain_schema = {"type": "array", "items": {"type": "object", "required": ["id", "required_layers"],
            "additionalProperties": False, "properties": {"id": {"type": "string"},
            "required_layers": {"type": "array", "items": {"type": "string"}, "uniqueItems": True}}}}
        if "flow" in layers:
            validate(layers["flow"], flow_schema, "flow", f / "layers.json")
        if "domains" in layers:
            validate(layers["domains"], domain_schema, "domains", f / "layers.json")
        for edge in map(as_dict, as_list(layers.get("flow"))):
            if any(sid(edge.get(k)) not in layer_ids for k in ("from", "to")):
                err(f / "layers.json", "flow edge names unknown layer")
        seen_domains = set()
        for domain in map(as_dict, as_list(layers.get("domains"))):
            did = sid(domain.get("id"))
            if did in seen_domains:
                err(f / "layers.json", "duplicate domain id")
            seen_domains.add(did)
            if any(l not in layer_ids for l in strs(domain.get("required_layers"))):
                err(f / "layers.json", "domain names unknown layer")
    mode_ids = {x.get("id") for x in as_list(modes.get("modes")) if isinstance(x, dict)}
    custom_levels = {x.get("id") for x in as_list(maturity.get("custom_levels")) if isinstance(x, dict)}
    statuses = {x.get("id") for x in as_list(maturity.get("project_status")) if isinstance(x, dict)}
    if not (layer_ids and mode_ids and custom_levels and statuses):
        err(f, "layers, hosting modes or maturity levels (custom_levels, project_status) could not be read")
    for name, sch in schemas.items():
        if not sch:
            err(f, f"schema {name} could not be read")

    entries = {}
    for p in sorted((ROOT / "catalog" / "entries").rglob("*")):
        if not p.is_file():
            continue
        if p.suffix != ".json":
            err(rel(p), "only .json files belong in catalog/entries")
            continue
        e = load(p)
        if not isinstance(e, dict) or not schemas["entry"]:
            continue
        validate(e, schemas["entry"], "entry", rel(p))
        check_dates(e, rel(p))
        check_entry_facets(e, rel(p))
        eid = e.get("id")
        if eid != p.stem:
            err(rel(p), "id must equal the file name")
        if p.parent != ROOT / "catalog" / "entries":
            err(rel(p), "entries sit directly in catalog/entries, not in sub-folders")
        if eid in entries:
            err(rel(p), "duplicate id")
        if isinstance(eid, str):
            entries[eid] = e
        for l in strs(e.get("layers")):
            if l not in layer_ids:
                err(rel(p), "unknown layer id")
        for piece in as_list(e.get("pieces")):
            for m in as_list(as_dict(piece).get("modes")):
                mode = as_dict(m).get("mode")
                if not isinstance(mode, str) or mode not in mode_ids:
                    err(rel(p), "unknown hosting mode id")
        mat = as_dict(e.get("maturity"))
        custom = e.get("kind") in ("custom-build", "pattern")
        if custom:
            if mat.get("custom_level") not in custom_levels:
                err(rel(p), "custom work needs a valid maturity.custom_level")
            if "project_status" in mat:
                err(rel(p), "custom work must not carry maturity.project_status")
        else:
            if mat.get("project_status") not in statuses:
                err(rel(p), "third-party entry needs a valid maturity.project_status")
            if "custom_level" in mat:
                err(rel(p), "third-party entry must not carry maturity.custom_level")
            if "links" not in e:
                err(rel(p), "links is required for this kind")

    for eid, e in entries.items():
        for k, ids in as_dict(e.get("relations")).items():
            for other in strs(ids):
                if other not in entries:
                    err(Path("catalog/entries") / f"{eid}.json", f"relations.{k}: names an entry that does not exist")
    for eid, msg in asset_checks.requires_problems(entries, layer_ids):
        err(Path("catalog/entries") / f"{eid}.json", msg)

    lens_ids = set()
    for p in sorted((ROOT / "lenses").rglob("*")):
        if not p.is_file():
            continue
        if p.suffix != ".json":
            err(rel(p), "only .json files belong in lenses")
            continue
        lens = load(p)
        if not isinstance(lens, dict) or not schemas["lens"]:
            continue
        validate(lens, schemas["lens"], "lens", rel(p))
        check_dates(lens, rel(p))
        if lens.get("id") != p.stem:
            err(rel(p), "id must equal the file name")
        lens_ids.add(lens.get("id"))
        ids = [as_dict(a).get("id") for a in as_list(lens.get("assumptions"))]
        if len(ids) != len(set(i for i in ids if isinstance(i, str))) + len([i for i in ids if not isinstance(i, str)]):
            err(rel(p), "duplicate assumption id")
        assumptions = set(i for i in ids if isinstance(i, str))
        scale = set(strs(lens.get("grade_scale")))
        for g in map(as_dict, as_list(lens.get("grades"))):
            if g.get("entry") not in entries:
                err(rel(p), "grade for an entry that does not exist")
            if scale and g.get("grade") not in scale:
                err(rel(p), "grade not in grade_scale")
            for a in strs(g.get("rests_on")):
                if a not in assumptions:
                    err(rel(p), "grade rests on an assumption the lens does not have")
        for c in map(as_dict, as_list(lens.get("context_labels"))):
            if c.get("entry") not in entries:
                err(rel(p), "label for an entry that does not exist")
            for a in strs(c.get("rests_on")):
                if a not in assumptions:
                    err(rel(p), "label rests on an assumption the lens does not have")

    asset_ids = {p.stem for p in (ROOT / "assets").glob("*.json")}
    for p in sorted((ROOT / "assets").rglob("*")):
        parts = p.relative_to(ROOT / "assets").parts
        if parts[0] == "files":
            continue  # assets/files/<id>/ holds copied code, not asset records
        if p.is_dir():
            err(rel(p), "only assets/files/ may be a folder inside assets/")
            continue
        if len(parts) > 1:
            err(rel(p), "asset files sit directly in assets/, not in sub-folders")
            continue
        if p.suffix != ".json":
            continue  # README.md and any other stray top-level file are ignored (owner pick)
        before = len(errors)
        a = load(p)
        if not isinstance(a, dict):
            if len(errors) == before:  # read fine but is not an object (load reports unreadable files itself)
                err(rel(p), "an asset file must be a JSON object")
            continue
        if not schemas["asset"]:
            continue
        validate(a, schemas["asset"], "asset", rel(p))
        check_dates(a, rel(p))
        if a.get("id") != p.stem:
            err(rel(p), "id must equal the file name")
        for msg in asset_checks.asset_problems(a, layer_ids, set(entries), asset_ids, p.stem):
            err(rel(p), msg)
    # Stack specs: everything under stacks/, each guides/**/stack-spec.json (T4), and the spec a --plan names.
    spec_files, seen_specs = [], set()
    for p in (sorted((ROOT / "stacks").rglob("*.json")) + sorted((ROOT / "guides").rglob("stack-spec.json"))
              + [guide_checks.plan_spec_file(x) for x in args.plan]):
        if p is None or p.resolve() in seen_specs:
            continue
        seen_specs.add(p.resolve())
        spec_files.append(p)
    loaded_specs, spec_index, fitness = [], {}, []
    for p in spec_files:
        before = len(errors)
        s = load(p)
        shown = shown_path(p)
        if not isinstance(s, dict):
            if len(errors) == before:  # read fine but is not an object (load reports unreadable files itself)
                err(shown, "a stack spec must be a JSON object")
            continue
        loaded_specs.append((p, s))
        if isinstance(s.get("spec_id"), str):
            spec_index.setdefault(s["spec_id"], []).append(s)
    for p, s in loaded_specs:
        shown = shown_path(p)
        if not schemas["stack-spec"]:
            continue
        validate(s, schemas["stack-spec"], "stack-spec", shown)
        check_dates(s, shown)
        check_stack(s, shown, entries, layer_ids, mode_ids, asset_ids, as_list(layers.get("layers")), layers, spec_index, fitness)
        if isinstance(s.get("lens"), str) and s["lens"] and s["lens"] not in lens_ids:
            err(shown, "stack names a lens that does not exist")

    guide_steps, guide_lib, guide_version = 0, {}, None
    if not (ROOT / "guides" / "template").is_dir():
        err(Path("guides/template"), "the guide template folder is missing")
    else:
        problems, guide_lib, guide_steps = guide_checks.check_template(ROOT, {i for i in layer_ids if isinstance(i, str)})
        for fpath, msg in problems:
            err(Path(fpath), msg)
        try:
            guide_version = (ROOT / "guides" / "template" / "TEMPLATE_VERSION").read_text(encoding="utf-8").strip()
        except (OSError, UnicodeDecodeError):
            pass
    parent_layers = {x["parent"] for x in as_list(layers.get("layers")) if isinstance(x, dict) and isinstance(x.get("parent"), str)} & layer_ids
    plan_notes = []
    for plan in args.plan:
        if not guide_lib:
            err(Path(plan), "no guide template steps were read, so the plan cannot be checked")
            continue
        problems, notes = guide_checks.check_plan(Path(plan), guide_lib, guide_version, entries, parent_layers, as_list(layers.get("layers")))
        for msg in problems:
            err(Path(plan), msg)
        plan_notes += notes

    result = {"checked": {"assets": len(asset_ids), "entries": len(entries), "lenses": len(lens_ids),
                          "guide_steps": guide_steps, "guide_plans": len(args.plan),
                          "stack_specs": len(spec_files)},
              "fitness": fitness,
              "errors": sorted(errors, key=lambda x: (x["file"], x["problem"])),
              "not_checked": sorted(set(["lens piece_mode ids", "checks other than prerequisites, asset-classes-covered and format 0.4 fitness are stated, not recomputed; legacy missing prerequisites rows remain allowed",
                                         "asset facts against their sources (licence, commit and tests are stated, not rerun)",
                                         "guide template prose, links and secret patterns in tracking files",
                                         "stack specs not named stack-spec.json under guides/ and not named by a --plan"]
                                        + ([] if args.plan else ["guide plans (none given with --plan)"]) + plan_notes))}
    verdict = "PASS" if not errors and entries else "STOP"
    print(json.dumps(result, indent=2, sort_keys=True))
    print(verdict)
    return 0 if verdict == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())

