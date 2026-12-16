"""Shared catalog projection; original local viewer behavior retained."""
import json
import re
from pathlib import Path

def read_all(root, folder):
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted((root / folder).glob("*.json"))]


def checked_out_commit(root):
    """Commit the repo folder has checked out, read from .git files (no git binary).

    Returns a 40-character id or None (no .git folder, a worktree, or an
    unreadable ref). Uncommitted local edits are not detected.
    """
    git = root / ".git"
    try:
        head = (git / "HEAD").read_text(encoding="utf-8").strip()
        if not head.startswith("ref: "):
            sha = head
        else:
            ref = head[5:].strip()
            loose = git / ref
            sha = loose.read_text(encoding="utf-8").strip() if loose.is_file() else None
            if sha is None and (git / "packed-refs").is_file():
                for line in (git / "packed-refs").read_text(encoding="utf-8").splitlines():
                    parts = line.split(" ")
                    if len(parts) == 2 and parts[1] == ref:
                        sha = parts[0]
        return sha if sha and len(sha) == 40 and all(c in "0123456789abcdef" for c in sha) else None
    except OSError:
        return None


ASSET_STATUS = {"untested", "partly-tested", "tested", "failed"}
ASSET_GATE = {"none", "user-yes", "user-yes-after-test",
              "user-yes-after-outside-review"}
ASSET_ROLE = {"none", "guard", "check", "scanner", "hardening"}
ASSET_RISK = {"low", "medium", "high"}
ASSET_VERDICT = {"keep", "rework", "drop"}
ASSET_PERSONAL = {"none-seen", "present", "scrubbed"}

def asset_data(root):
    folder = root / "assets"
    try:
        if folder.is_symlink() or not folder.is_dir():
            raise ValueError("asset catalog unavailable")
        assets = []
        for p in sorted(folder.glob("*.json")):
            if p.is_symlink() or not p.is_file():
                raise ValueError("asset file unavailable")
            a = json.loads(p.read_text(encoding="utf-8"))
            aid, name = a["id"], a["name"]
            v = a["verification"]
            verification, risk = v["status"], v["risk_if_wrong"]
            gate, role = a["enable_gate"]["needs"], a["safety_role"]
            if (a["format_version"] not in ("0.1", "0.2")
                    or not isinstance(aid, str) or aid != p.stem
                    or not re.fullmatch(r"[a-z0-9][a-z0-9-]*", aid)
                    or not isinstance(name, str) or not name.strip()
                    or verification not in ASSET_STATUS
                    or gate not in ASSET_GATE or role not in ASSET_ROLE
                    or risk not in ASSET_RISK):
                raise ValueError("asset display fields invalid")
            if role in {"guard", "scanner", "hardening"}:
                gaps = v.get("known_gaps")
                if (risk not in {"medium", "high"} or gate == "none"
                        or not isinstance(gaps, list) or not gaps
                        or not all(isinstance(g, str) and g.strip() for g in gaps)):
                    raise ValueError("inconsistent safety asset")
            if role == "guard" and gate != "user-yes-after-outside-review":
                raise ValueError("guard gate too weak")
            q, pv = a.get("quality"), a.get("privacy")
            verdict = q.get("verdict") if isinstance(q, dict) else None
            personal = pv.get("personal_material") if isinstance(pv, dict) else None
            assets.append({"id": aid, "name": name,
                           "verification_status": verification,
                           "enable_gate": gate, "safety_role": role,
                           "risk_if_wrong": risk,
                           # display only; missing or odd values show as "not recorded"
                           "quality_verdict": verdict if verdict in ASSET_VERDICT else None,
                           "personal_material": personal if personal in ASSET_PERSONAL else None})
        if len({a["id"] for a in assets}) != len(assets):
            raise ValueError("duplicate asset id")
        return {"available": True, "items": assets}
    except (OSError, ValueError, KeyError, TypeError):
        return {"available": False, "items": []}

TEMPLATE_FIELDS = {"id", "name", "purpose", "tested", "not_tested", "guide", "setup"}


def template_inputs(root):
    """Repo paths the template list reads: the list itself and each listed stack spec."""
    index = root / "guides" / "examples" / "index.json"
    if not index.exists() and not index.is_symlink():
        return []
    paths = ["guides/examples/index.json"]
    paths += sorted(p.relative_to(root).as_posix() for p in (root / "guides" / "examples").glob("*/stack-spec.json"))
    return paths


def template_data(root):
    """Pre-built templates for the Templates tab. Any invalid row makes the whole list unavailable."""
    base = root / "guides" / "examples"
    try:
        paths = [root / p for p in template_inputs(root)]
        if not paths or any(q.is_symlink() for p in paths for q in (p, p.parent)) or base.is_symlink():
            raise ValueError("template list unavailable")
        listed = json.loads((base / "index.json").read_text(encoding="utf-8"))
        if set(listed) != {"format", "templates"} or listed["format"] != 1 or not isinstance(listed["templates"], list):
            raise ValueError("unknown template list format")
        items = []
        for t in listed["templates"]:
            if set(t) != TEMPLATE_FIELDS or not re.fullmatch(r"[a-z0-9][a-z0-9-]*", t["id"]):
                raise ValueError("template row invalid")
            if any(not isinstance(t[k], str) or not t[k].strip() for k in TEMPLATE_FIELDS - {"setup"}):
                raise ValueError("template text missing")
            folder = base / t["id"]
            for k in ("guide", "setup"):
                if t[k] is None and k == "setup":
                    continue
                if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*(/[A-Za-z0-9][A-Za-z0-9._-]*)*", t[k]) or not (folder / t[k]).is_file():
                    raise ValueError("template link invalid")
            spec = json.loads((folder / "stack-spec.json").read_text(encoding="utf-8"))
            if not isinstance(spec, dict) or not isinstance(spec.get("choices"), list):
                raise ValueError("template spec invalid")
            items.append({**t, "path": f"guides/examples/{t['id']}", "spec": spec})
        folders = {p.parent.name for p in base.glob("*/stack-spec.json")}
        if {t["id"] for t in items} != folders or len(items) != len(folders):
            raise ValueError("template list and example folders differ")
        return {"available": True, "items": items}
    except (OSError, ValueError, KeyError, TypeError):
        return {"available": False, "items": []}


def data(root, commit):
    f = root / "formats"
    layers = json.loads((f / "layers.json").read_text(encoding="utf-8"))
    # "areas" is display only and stays outside the catalog data that drafts are tied to.
    return {"layers": layers["layers"],
            "areas": {"domains": layers.get("domains", []), "flow": layers.get("flow", [])},
            "modes": json.loads((f / "hosting-modes.json").read_text(encoding="utf-8"))["modes"],
            "entries": read_all(root, "catalog/entries"), "lenses": read_all(root, "lenses"),
            "assetCatalog": asset_data(root), "templates": template_data(root),
            "commit": commit}

