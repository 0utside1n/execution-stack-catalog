"""Asset and entry-prerequisite checks for ESC (read-only). Standard library only, Python 3.10+.

Used by checks/esc_check.py.

* asset_problems(asset, layer_ids, entry_ids, asset_ids, own_id): the rules that
  formats/asset.schema.json states in prose and the small schema checker cannot (a test
  result needs who and when; tested needs user-side passes (source-repo CI rows are ignored for
  this); a guard, scanner or hardening
  asset needs risk, known gaps and an enable gate; referenced layers, entries and assets exist).
* requires_problems(entries, layer_ids): the 'requires' list of catalog entries names an
  entry or a layer, lists no target twice, and has no cycle.

Messages name the problem, never a value from the file.
"""
import re
from datetime import date

SAFETY_ROLES = ("guard", "scanner", "hardening")
CI = "source repo CI"
ISO_DAY = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _dict(x):
    return x if isinstance(x, dict) else {}


def _list(x):
    return x if isinstance(x, list) else []


def _strs(x):
    return [i for i in _list(x) if isinstance(i, str)]


def _real_day(value):
    if not (isinstance(value, str) and ISO_DAY.match(value)):
        return False
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


def asset_problems(a, layer_ids, entry_ids, asset_ids, own_id=None):
    """Return a sorted list of messages for one asset dict (shape errors are the schema's job)."""
    out = []
    a = _dict(a)
    source = _dict(a.get("source"))
    location = ("repo", "path", "commit")
    if any(k in source and source[k] is None for k in location):
        if not all(k in source and source[k] is None for k in location) or source.get("copied_into_esc") is not False:
            out.append("unavailable source needs three null location fields and copied_into_esc false")
    if (any(k in a for k in ("parts", "module")) or "version" in source or a.get("kind") in ("module", "generator")) \
            and a.get("format_version") != "0.2":
        out.append("uses a format 0.2 asset field or kind but format_version is not 0.2")
    if a.get("kind") == "module" and "module" not in a:
        out.append("kind module needs a module block")
    if "module" in a and a.get("kind") != "module":
        out.append("a module block belongs only to kind module")
    part_ids = [p.get("id") for p in _list(a.get("parts")) if isinstance(p, dict)]
    if len(part_ids) != len(set(part_ids)):
        out.append("parts lists the same part id twice")
    if _list(a.get("parts")) and not any(isinstance(p, dict) and p.get("role") == "core" for p in _list(a.get("parts"))) \
            and not any(isinstance(p, dict) and p.get("role") == "variant" for p in _list(a.get("parts"))):
        out.append("parts needs a core part or a set of variants")
    if source.get("repo") is None and any(isinstance(p, dict) and p.get("path") for p in _list(a.get("parts"))):
        out.append("a part names a path but the source is not distributed")
    conflicts = _strs(_dict(a.get("module")).get("conflicts"))
    if any(x not in asset_ids for x in conflicts):
        out.append("module.conflicts names an asset that does not exist")
    v = _dict(a.get("verification"))
    tests = [t for t in _list(v.get("tests")) if isinstance(t, dict)]

    for t in tests:
        result = t.get("result")
        if result in ("pass", "fail"):
            if not t.get("run_by"):
                out.append("a test with a result has no run_by (a role)")
            if not t.get("run_on"):
                out.append("a test with a result has no run_on (a date)")
        if "run_on" in t and not _real_day(t["run_on"]):
            out.append("a test's run_on is not a real date written YYYY-MM-DD")

    user_side = [t for t in tests if t.get("run_by") not in (None, CI)]
    failed = any(t.get("result") == "fail" for t in tests)
    status = v.get("status")
    if failed and status != "failed":
        out.append("a test failed but verification.status is not failed")
    if status == "failed" and not failed:
        out.append("verification.status is failed but no test failed")
    if status == "tested":
        # Source-repo CI rows are listed but ignored here: every other test must
        # have passed with a run_by, and at least one such test must exist. A failed CI row still
        # means status failed (above).
        own = [t for t in tests if t.get("run_by") != CI]
        if not own or any(t.get("result") != "pass" or not t.get("run_by") for t in own):
            out.append("status tested needs at least one test run outside the source repo CI, and every such test passed with a run_by")
    if status == "partly-tested":
        if not any(t.get("result") == "pass" for t in user_side) or failed:
            out.append("status partly-tested needs at least one user-side pass and no failed test")
    if status == "untested":
        if any(t.get("result") in ("pass", "fail") for t in user_side):
            out.append("status untested but a user-side test has a result")

    role = a.get("safety_role")
    gate = _dict(a.get("enable_gate")).get("needs")
    if role in SAFETY_ROLES:
        if v.get("risk_if_wrong") not in ("medium", "high"):
            out.append("a guard, scanner or hardening asset needs risk_if_wrong medium or high")
        if not _list(v.get("known_gaps")):
            out.append("a guard, scanner or hardening asset needs a non-empty known_gaps")
        if gate in (None, "none"):
            out.append("a guard, scanner or hardening asset needs an enable gate other than none")
    if role == "guard" and gate != "user-yes-after-outside-review":
        out.append("a guard needs the enable gate user-yes-after-outside-review")

    if "reviewed" in _dict(a.get("quality")) and not _real_day(a["quality"]["reviewed"]):
        out.append("quality.reviewed is not a real date written YYYY-MM-DD")

    serves = _dict(a.get("serves"))
    if any(x not in layer_ids for x in _strs(serves.get("layers"))):
        out.append("serves.layers names a layer that formats/layers.json does not have")
    if any(x not in entry_ids for x in _strs(serves.get("entries"))):
        out.append("serves.entries names an entry that does not exist")
    related = _strs(a.get("related_assets"))
    if any(x not in asset_ids for x in related):
        out.append("related_assets names an asset that does not exist")
    if own_id is not None and own_id in related:
        out.append("related_assets names the asset itself")
    return sorted(set(out))


def requires_problems(entries, layer_ids):
    """entries: id -> entry dict. Return a sorted list of (entry id, message)."""
    out, graph = [], {}
    for eid, e in entries.items():
        req = _list(_dict(e).get("requires"))
        targets = [t for t in req if isinstance(t, str)]
        if len(set(targets)) != len(targets):
            out.append((eid, "requires lists a target twice"))
        for t in set(targets):
            if t == eid:
                out.append((eid, "requires names the entry itself"))
            elif t not in entries and t not in layer_ids:
                out.append((eid, "requires names a target that is neither an entry nor a layer"))
        graph[eid] = sorted({t for t in targets if t in entries and t != eid})
    for eid in sorted(graph):
        # a cycle exists through eid when eid can be reached again from its own targets
        seen, stack = set(), list(graph[eid])
        while stack:
            n = stack.pop()
            if n == eid:
                out.append((eid, "requires is part of a cycle"))
                break
            if n in seen:
                continue
            seen.add(n)
            stack.extend(graph.get(n, ()))
    return sorted(set(out))

