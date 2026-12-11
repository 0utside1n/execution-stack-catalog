#!/usr/bin/env python3
"""ESC scrub check (read-only). Standard library only, Python 3.10+.

Looks for material that must not be in this repo: email addresses, phone
numbers, long digit runs (account numbers), key and token shapes, private
links, links to other repos of the same owner, and any words on a private
word list (for example personal names).

It prints the pattern name, file and line, never the matched text, so a secret
is not echoed into a log. Output: sorted JSON, then PASS, STOP or UNSURE.
Exit 0 only on PASS.

Word list: set ESC_SCRUB_WORDS (comma separated) or put one word per line in
checks/scrub-words.local.txt (git-ignored). With no word list the check still
runs but ends UNSURE, because personal names cannot be checked without one.
UNSURE is not a pass.

Scope: every tracked or untracked-but-not-ignored file in the working tree.
Binary files are not read; they are listed under "binary_skipped" so a skipped
file is visible. Git history is not scanned.

The repo owner's login is read at run time (GITHUB_REPOSITORY or the git
origin URL), never written in this file.

Run:  python3 checks/scrub_check.py [repo_root]
"""
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent

PATTERNS = {
    "email-address": r"[A-Za-z0-9._%+-]+(?:@|%40|\\u0040)[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}\b",
    "phone-number": r"(?<![\w.])(?:\+\d{1,3}[ .-]?\(?\d{1,4}\)?(?:[ .-]?\d{2,4}){2,4}|\(?\d{2,5}\)?[ .-]\d{3,4}[ .-]\d{3,4})(?!\w)",
    "long-digit-run": r"(?<![\w-])\d{8,}(?![\w-])",
    "key-or-token-shape": (
        r"(?:(?<![\w-])sk-[A-Za-z0-9_-]{16,}|(?<![\w-])[sr]k_(?:live|test)_[A-Za-z0-9]{10,}"
        r"|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|glpat-[A-Za-z0-9_-]{15,}"
        r"|A(?:KIA|SIA)[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{30,}|ya29\.[0-9A-Za-z_-]{20,}|GOCSPX-[0-9A-Za-z_-]{20,}"
        r"|xox[abprs]-[A-Za-z0-9-]{10,}|xapp-[A-Za-z0-9-]{10,}|hooks\.slack\.com/services/\S+"
        r"|npm_[A-Za-z0-9]{30,}|hf_[A-Za-z0-9]{30,}|SG\.[A-Za-z0-9_-]{16,}\.[A-Za-z0-9_-]{16,}"
        r"|-----BEGIN [A-Z ]*PRIVATE KEY(?: BLOCK)?-----|eyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}\."
        r"|(?i:bearer)\s+[A-Za-z0-9._~+/=-]{20,}"
        r"|(?i:pass(?:word|wd)?|secret|api[_-]?key)[\"']?\s*[:=]\s*[\"']?[^\s\"',;]{8,}"
        r"|\b[a-z][a-z0-9+.-]*://[^\s/:@]+:[^\s/@]+@)"
    ),
    # Linear's public help and pricing pages (linear.app/docs/..., linear.app/pricing) are not private;
    # Linear workspace links stay flagged.
    "private-link": (
        r"(?i)https?://(?:(?:drive|docs|sheets|mail|calendar|meet|forms)\.google\.com|forms\.gle|"
        r"(?:www\.)?notion\.so|(?:www\.)?dropbox\.com/s|1drv\.ms|airtable\.com/app|"
        r"(?:www\.)?figma\.com/(?:file|design|board)|linear\.app(?!/(?:docs|pricing)(?![\w-]))|[\w-]+\.atlassian\.net|"
        r"app\.slack\.com|claude\.ai/(?:chat|code|artifact))(?:/(?:[^\\\s\"']|\\(?![\"']))*)?"
    ),
    "local-path": r"(?:/home/[A-Za-z][\w-]*/|/Users/[A-Za-z][\w-]*/|/ro{2}t/|[A-Za-z]:\\{1,2}Users\\{1,2}|[A-Za-z]:/Users/)",
}
# A bare product home page is public, not a private link.
PUBLIC_HOME_OK = re.compile(r"(?i)^https?://[\w.-]+/?$")
# Public shapes that a pattern would otherwise flag. A hit is dropped only when it lies wholly
# inside one of these spans on the same line; any other hit on that line still stops the check.
# Every shape has good and bad made-up cases in checks/test_scrub_check.py.
PUBLIC_SPANS = {
    "long-digit-run": [
        # Numbered public help article: support.google.com/<product>/answer/<number>.
        re.compile(r"(?i)https?://support\.google\.com/[\w-]+(?:/[\w-]+)*/answer/\d{1,9}(?![\w-])"),
        # Date-style version tag: <major>.<minor>.<YYYYMMDD>, optional leading v and two-digit build,
        # for example v1.0.20260223 or 0.18.2026112100. A bare date-like number is still flagged.
        re.compile(r"(?<![\w.-])v?\d{1,4}\.\d{1,4}\.20\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])(?:\d{2})?"
                   r"(?![\w-]|\.\d)"),
    ],
}
SKIP_DIRS = {".git"}


def own_owner_and_repo():
    """Owner login and repo name of this checkout, read at run time."""
    slug = os.environ.get("GITHUB_REPOSITORY", "")
    if not slug:
        try:
            url = subprocess.run(["git", "-C", str(ROOT), "remote", "get-url", "origin"],
                                 capture_output=True, check=True).stdout.decode().strip()
            m = re.search(r"github\.com[:/]([^/]+)/([^/]+?)(?:\.git)?/?$", url)
            slug = f"{m.group(1)}/{m.group(2)}" if m else ""
        except Exception:
            slug = ""
    owner, _, repo = slug.partition("/")
    return owner, repo


def tracked_files():
    try:
        out = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                             capture_output=True, check=True).stdout.decode(errors="replace")
        return [ROOT / n for n in out.split("\0") if n]
    except Exception:
        return [p for p in ROOT.rglob("*") if p.is_file() and not (set(p.parts) & SKIP_DIRS)
                and p.name != "scrub-words.local.txt"]


def word_list():
    words = [w.strip() for w in os.environ.get("ESC_SCRUB_WORDS", "").split(",") if w.strip()]
    local = ROOT / "checks" / "scrub-words.local.txt"
    if local.is_file():
        words += [w.strip() for w in local.read_text(encoding="utf-8").splitlines() if w.strip() and not w.startswith("#")]
    return words


def line_hits(line, compiled):
    """Names of the patterns that flag this line, after the public-shape allowances."""
    names = []
    for name, rx in compiled.items():
        found = [m for m in rx.finditer(line)]
        if name == "private-link":
            found = [m for m in found if not PUBLIC_HOME_OK.match(m.group(0).rstrip("\"',)]"))]
        spans = [(a.start(), a.end()) for ok in PUBLIC_SPANS.get(name, []) for a in ok.finditer(line)]
        found = [m for m in found if not any(s <= m.start() and m.end() <= e for s, e in spans)]
        if found:
            names.append(name)
    return names


def strict_inventory(root, manifest):
    """Exact, plain snapshot directory, with no excluded directories or fallback."""
    if root.is_symlink() or root.resolve() != root.absolute() or not root.is_dir():
        raise ValueError("invalid scan root")
    def pairs(items):
        result = {}
        for k, v in items:
            if k in result:
                raise ValueError("duplicate manifest key")
            result[k] = v
        return result
    expected = json.loads(manifest.read_text(encoding="utf-8"), object_pairs_hook=pairs)
    if not isinstance(expected, dict) or not expected:
        raise ValueError("expected nonempty exact path/hash map")
    found = {}
    def walk_error(exc):
        raise ValueError("unreadable directory") from exc
    for directory, dirs, files in os.walk(root, followlinks=False, onerror=walk_error):
        for name in dirs + files:
            p = Path(directory) / name
            if p.is_symlink() or (hasattr(p, "is_junction") and p.is_junction()) or p.resolve() != p.absolute():
                raise ValueError("nonregular path")
            if name.casefold() in {".git", "scrub-words.local.txt"}:
                raise ValueError("forbidden path")
        for name in files:
            p = Path(directory) / name
            if not p.is_file():
                raise ValueError("nonregular file")
            raw = p.read_bytes()
            if b"\0" in raw:
                raise ValueError("binary input")
            raw.decode("utf-8", errors="strict")
            found[p.relative_to(root).as_posix()] = raw
    if {n: hashlib.sha256(raw).hexdigest() for n, raw in found.items()} != expected:
        raise ValueError("inventory mismatch")
    return found


def main():
    strict = len(sys.argv) == 4 and sys.argv[2] == "--strict-manifest"
    if len(sys.argv) > 2 and not strict:
        print("UNSURE")
        return 1
    if strict:
        slug = os.environ.get("GITHUB_REPOSITORY", "")
        if not re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9_.-]+", slug):
            print(json.dumps({"coverage": "repository identity missing or invalid", "files_scanned": 0,
                              "hits": [], "binary_skipped": [], "word_list_used": False}))
            print("UNSURE")
            return 1
        try:
            snapshot = strict_inventory(ROOT, Path(sys.argv[3]))
        except (ValueError, OSError, UnicodeError):
            print(json.dumps({"coverage": "incomplete", "files_scanned": 0, "hits": [],
                              "binary_skipped": [], "word_list_used": False}))
            print("UNSURE")
            return 1
        words = [w.strip() for w in os.environ.get("ESC_SCRUB_WORDS", "").split(",") if w.strip()]
    else:
        words = word_list()
    compiled = {k: re.compile(v) for k, v in PATTERNS.items()}
    owner, repo = own_owner_and_repo()
    if owner:
        # Links to this owner's other repos (any case); this repo's own name, and names that start with it, are matched exactly.
        compiled["same-owner-other-repo"] = re.compile(
            r"(?i)github\.com[:/]%s/(?!%s(?![\w.-]))[\w.-]+" % (re.escape(owner), re.escape(repo or "-")))
    if words:
        # Letters on either side break a match; underscores, digits and punctuation do not.
        compiled["word-list"] = re.compile(r"(?<![A-Za-z])(?:%s)(?![A-Za-z])" % "|".join(re.escape(w) for w in words), re.I)
    hits, scanned, binary = [], 0, []
    for p in sorted((ROOT / n for n in snapshot) if strict else tracked_files()):
        if not strict and not p.is_file():
            continue
        rel = p.relative_to(ROOT).as_posix()
        name_bad = any(rx.search(rel) for rx in compiled.values())
        if name_bad:  # file names are scanned too; the name itself is not printed
            hits.append({"file": "(file name withheld)", "line": 0, "pattern": "match-in-file-name"})
        data = snapshot[rel] if strict else p.read_bytes()
        if b"\0" in data:
            binary.append("(name withheld)" if name_bad else rel)
            continue
        text = data.decode("utf-8", errors="strict" if strict else "replace")  # non-UTF-8 text is still scanned
        scanned += 1
        for n, line in enumerate(text.splitlines(), 1):
            for name in line_hits(line, compiled):
                hits.append({"file": "(file name withheld)" if name_bad else rel, "line": n, "pattern": name})
    hits.sort(key=lambda h: (h["file"], h["line"], h["pattern"]))
    verdict = "STOP" if hits else ("PASS" if words else "UNSURE")
    print(json.dumps({"files_scanned": scanned, "binary_skipped": sorted(binary), "hits": hits,
                      "word_list_used": bool(words),
                      "note": "Matched text is never printed. Binary files are not read; they are listed."},
                     indent=2, sort_keys=True))
    print(verdict)
    return 0 if verdict == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
