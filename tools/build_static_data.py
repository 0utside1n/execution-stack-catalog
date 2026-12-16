#!/usr/bin/env python3
"""Offline static builder: private preview or exact committed release candidate. Never deploys."""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def no_dupes(pairs):
    d = {}
    for k, v in pairs:
        if k in d:
            raise ValueError("duplicate manifest key")
        d[k] = v
    return d
def exact_revision(root, revision):
    if not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise ValueError("expected full Git revision")
    def git(*args):
        return subprocess.check_output(["git", "-C", str(root), *args])
    if git("rev-parse", "HEAD").decode().strip() != revision:
        raise ValueError("release revision is not HEAD")
    if git("status", "--porcelain", "--untracked-files=all") or git("ls-files", "--others", "-z"):
        raise ValueError("release source must have no changed or untracked files")
    paths = {}
    for row in git("ls-tree", "-r", "-z", revision).split(b"\0"):
        if not row:
            continue
        info, name = row.split(b"\t", 1)
        mode, kind, blob = info.split()
        rel = name.decode("utf-8")
        p = root / rel
        if mode not in (b"100644", b"100755") or kind != b"blob" or not p.is_file() or any(q.is_symlink() for q in (p, *p.parents) if q.is_relative_to(root)):
            raise ValueError("non-regular release input")
        raw = p.read_bytes()
        if hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest().encode() != blob:
            raise ValueError("release checkout bytes differ from Git tree")
        if Path(rel).name.casefold() == "scrub-words.local.txt":
            raise ValueError("forbidden private word-list path")
        paths[rel] = hashlib.sha256(raw).hexdigest()
    return paths

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", type=Path)
    ap.add_argument("manifest", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("--release-revision", help="full committed revision; local candidate only")
    a = ap.parse_args()
    root = a.root.absolute()
    if root.is_symlink() or root.resolve() != root or not root.is_dir():
        raise ValueError("candidate root must be a real directory")
    output = a.output.absolute()
    if output.exists() or output.is_symlink() or output.parent.resolve() != output.parent or output.is_relative_to(root):
        raise ValueError("output must be a new directory outside the candidate")
    release = a.release_revision is not None
    tracked = exact_revision(root, a.release_revision) if release else None
    required = {"viewer/index.html", "viewer/catalog_data.py", "formats/layers.json", "formats/hosting-modes.json"}
    permitted = set(required)
    for folder in ("catalog/entries", "lenses", "assets"):
        base = root / folder
        if any(p.is_symlink() for p in (base, *base.parents) if p.is_relative_to(root)):
            raise ValueError("symlink in projection input")
        if base.exists() and not base.is_dir():
            raise ValueError("projection input folder is not a directory")
        if base.is_dir():
            for p in base.glob("*.json"):
                permitted.add(p.relative_to(root).as_posix())
    # Template list and listed stack specs. Found here, not by importing viewer code,
    # so nothing from the candidate runs before its hash is checked.
    examples = root / "guides/examples"
    if any(p.is_symlink() for p in (examples, examples.parent)):
        raise ValueError("symlink in projection input")
    if (examples / "index.json").exists():
        permitted.add("guides/examples/index.json")
        permitted.update(p.relative_to(root).as_posix() for p in examples.glob("*/stack-spec.json"))
    if release:
        permitted.update({"LICENSE.md", "THIRD_PARTY_NOTICES.md"})
        if any(Path(n).suffix == ".json" and n.startswith(("catalog/entries/", "lenses/", "assets/")) and n not in permitted for n in tracked):
            raise ValueError("nested or omitted JSON projection input")
        if not permitted <= tracked.keys():
            raise ValueError("untracked projection input")
        manifest_path = a.manifest.absolute()
        if (manifest_path.parent.resolve() != manifest_path.parent or manifest_path.resolve().is_relative_to(root)
                or manifest_path.is_symlink() or manifest_path == output or manifest_path.is_relative_to(output)):
            raise ValueError("release manifest must be outside candidate")
        expected = {"format": 2, "scope": "release-candidate", "revision": a.release_revision,
                    "files": {name: sha(root / name) for name in sorted(permitted)}}
        if not a.manifest.exists():
            with a.manifest.open("x", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps(expected, sort_keys=True, indent=2) + "\n")
        m = json.loads(a.manifest.read_text(encoding="utf-8"), object_pairs_hook=no_dupes)
        if m != expected:
            raise ValueError("release manifest differs from exact inputs or revision")
    else:
        m = json.loads(a.manifest.read_text(encoding="utf-8"), object_pairs_hook=no_dupes)
        if set(m) != {"format", "scope", "files"} or m["format"] != 1 or m["scope"] != "private-preview" or not isinstance(m["files"], dict):
            raise ValueError("expected explicit private-preview manifest")
    if set(m["files"]) != permitted:
        raise ValueError("manifest does not exactly match projection input paths")
    for name in sorted(permitted):
        p = root / name
        if not p.is_file() or any(q.is_symlink() for q in (p, *p.parents) if q.is_relative_to(root)):
            raise ValueError("missing or symlinked input")
        if sha(p) != m["files"][name]:
            raise ValueError("projection input hash mismatch")
    if not any(p.startswith("catalog/entries/") for p in permitted):
        raise ValueError("empty catalog")
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(root / "viewer"))
    from catalog_data import data
    d = data(root, a.release_revision if release else None)
    if any((e.get("evidence") or {}).get("prior_reports") for e in d["entries"]):
        raise ValueError("private research locators not permitted in static preview")
    if not d["layers"] or not d["modes"] or not d["entries"]:
        raise ValueError("empty required projection")
    if any(p.startswith("assets/") for p in permitted) and not d["assetCatalog"]["available"]:
        raise ValueError("invalid asset projection")
    if "guides/examples/index.json" in permitted and not d["templates"]["available"]:
        raise ValueError("invalid template projection")
    encoded = json.dumps(d, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)
    encoded = encoded.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    index = (root / "viewer/index.html").read_text(encoding="utf-8")
    tag = '<meta name="esc-data-mode" content="local">'
    if index.count(tag) != 1 or index.count("<script>") != 1:
        raise ValueError("unexpected viewer source layout")
    index = index.replace(tag, '<meta name="esc-data-mode" content="static">', 1)
    index = index.replace("<script>", '<script src="data.js"></script>\n<script>', 1)
    files = {"index.html":index.encode("utf-8"),"data.js":("window.ESC_DATA = JSON.parse("+json.dumps(encoded, ensure_ascii=True)+");\n").encode("utf-8"),
             "README-local.txt":(b"RELEASE CANDIDATE. Open index.html in a browser. This build alone does not establish public deployment or clearance.\n" if release else b"PRIVATE PREVIEW ONLY. Open index.html in a browser. No public revision, licensing or release clearance is claimed.\n")}
    if release:
        for n in ("LICENSE.md", "THIRD_PARTY_NOTICES.md"):
            files[n] = (root / n).read_bytes()
        if exact_revision(root, a.release_revision) != tracked:
            raise ValueError("source changed during build")
    files["SHA256SUMS"] = "".join(hashlib.sha256(files[n]).hexdigest()+"  "+n+"\n" for n in sorted(files)).encode("ascii")
    output.mkdir()
    for n,b in files.items():
        (output/n).write_bytes(b)
    print("RELEASE_CANDIDATE_BUILT" if release else "PRIVATE_PREVIEW_BUILT",len(files))
if __name__ == "__main__":
    main()
