#!/usr/bin/env python3
"""PR scrub check (read-only). Standard library only, Python 3.10+.

Blocks private bookkeeping in pull request metadata and in what a change adds:
tracker and finding IDs, log references, chat session links, AI attribution
trailers and footers, private document links, other private repo names, private
words, and the personal-data and key shapes of the owner's file scrub check.

Scanned (pull_request): PR title, PR body, head branch name, every commit in
base...head (message, author name, committer name), added lines of the diff and
added or renamed file paths. Scanned (push): commits and added lines in
before..after. Deleted and unchanged lines are never scanned.

Output: sorted JSON (source, line, pattern; the matched text is never printed),
then PASS, STOP or UNSURE. Exit 0 PASS, 1 STOP, 2 UNSURE (word list or repo list
missing), 3 ERROR (event or git data unreadable).

Inputs: GITHUB_EVENT_NAME and the event file at GITHUB_EVENT_PATH (PR title,
body, head ref, base and head SHAs; push before and after). Without an event
file the same fields are read from PR_TITLE, PR_BODY, HEAD_REF, BASE_SHA,
HEAD_SHA, BEFORE_SHA, AFTER_SHA (used by the tests). SCRUB_WORDS and
SCRUB_PRIVATE_REPOS (comma lists, from repository secrets); GITHUB_REPOSITORY.
Optional GITHUB_STEP_SUMMARY receives the same table.

Run:  python3 pr_scrub_check.py [repo_root]
"""
import json
import os
import re
import subprocess
import sys

ZERO = "0" * 40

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
    "private-link": (
        r"(?i)https?://(?:(?:drive|docs|sheets|mail|calendar|meet|forms)\.google\.com|forms\.gle|"
        r"(?:www\.)?notion\.so|(?:www\.)?dropbox\.com/s|1drv\.ms|airtable\.com/app|"
        r"(?:www\.)?figma\.com/(?:file|design|board)|linear\.app(?!/(?:docs|pricing)(?![\w-]))|[\w-]+\.atlassian\.net|"
        r"app\.slack\.com|claude\.ai/(?:chat|code|artifact))(?:/\S*)?"
    ),
    "local-path": r"(?:/home/[A-Za-z][\w-]*/|/Users/[A-Za-z][\w-]*/|/ro{2}t/|[A-Za-z]:\\{1,2}Users\\{1,2}|[A-Za-z]:/Users/)",
    "tracker-id": r"(?i)(?<![\w-])(?:RR-?|DC-|OC-|IDEA-|CX-|SJ-|PT-)\d+(?!\w)",
    "finding-id": r"(?i)(?<![\w-])F-\d{4}(?!\d)",
    "log-ref": r"(?<![\w-])Logs? \d{3,}(?:[-/,] ?\d+)*",
    "session-link": (
        r"(?i)https?://(?:claude\.ai/(?:chat|code|share|project)|chatgpt\.com/(?:c|g|codex|share)"
        r"|chat\.openai\.com/(?:c|share))/\S*"
    ),
    "ai-trailer": (
        r"(?im)^\s*(?:(?:Claude|Agent)-Session:|Co-authored-by:.*(?:claude|anthropic|openai|chatgpt|codex|"
        r"\bgpt|gemini|copilot))"
    ),
    "ai-footer": r"(?i)generated (?:with|by) \[?(?:claude|chatgpt|codex|copilot|gemini)",
}
PUBLIC_HOME_OK = re.compile(r"(?i)^https?://[\w.-]+/?$")
PUBLIC_SPANS = {
    "long-digit-run": [
        re.compile(r"(?i)https?://support\.google\.com/[\w-]+(?:/[\w-]+)*/answer/\d{1,9}(?![\w-])"),
        re.compile(r"(?<![\w.-])v?\d{1,4}\.\d{1,4}\.20\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])(?:\d{2})?"
                   r"(?![\w-]|\.\d)"),
    ],
}
# Author and committer names are public commit metadata, so the private word list does not apply to them.
PUBLIC_NAME = frozenset({"word-list"})
# A workflow line that calls this shared check names its home repo; that reference is allowed.
USES_LINE = re.compile(r"^\s*-?\s*uses:\s*[\w.-]+/([\w.-]+)/")


def compile_patterns(owner, repo, words, private_repos):
    c = {k: re.compile(v) for k, v in PATTERNS.items()}
    if owner:
        c["same-owner-other-repo"] = re.compile(
            r"(?i)github\.com[:/]%s/(?!%s(?![\w.-]))[\w.-]+" % (re.escape(owner), re.escape(repo or "-")))
    if words:
        c["word-list"] = re.compile(r"(?<![A-Za-z])(?:%s)(?![A-Za-z])" % "|".join(re.escape(w) for w in words), re.I)
    names = [n for n in private_repos if n.lower() != (repo or "").lower()]
    if names:
        c["private-repo-name"] = re.compile(
            r"(?i)(?<![\w.-])(?:%s)(?![\w-])" % "|".join(re.escape(n) for n in sorted(names, key=len, reverse=True)))
    return c


def line_hits(line, compiled):
    """Names of the patterns that flag this line, after the public-shape allowances."""
    names = []
    uses = USES_LINE.match(line)
    for name, rx in compiled.items():
        found = list(rx.finditer(line))
        if name == "private-link":
            found = [m for m in found if not PUBLIC_HOME_OK.match(m.group(0).rstrip("\"',)]"))]
        if name in ("private-repo-name", "same-owner-other-repo") and uses:
            found = [m for m in found if not (uses.start(1) <= m.start() < uses.end(1) + 1)]
        spans = [(a.start(), a.end()) for ok in PUBLIC_SPANS.get(name, []) for a in ok.finditer(line)]
        found = [m for m in found if not any(s <= m.start() and m.end() <= e for s, e in spans)]
        if found:
            names.append(name)
    return names


def scan_text(source, text, compiled, skip=frozenset()):
    """Hits for one text source, line by line."""
    hits = []
    for n, line in enumerate(text.splitlines(), 1):
        for name in line_hits(line, compiled):
            if name in skip:
                continue
            hits.append({"source": source, "line": n, "pattern": name})
    return hits


def split_list(value):
    return [w.strip() for w in (value or "").split(",") if w.strip()]


def git(root, *args):
    r = subprocess.run(["git", "-C", root, *args], capture_output=True)
    if r.returncode != 0:
        raise RuntimeError("git %s failed: %s" % (args[0], r.stderr.decode(errors="replace")[:200]))
    return r.stdout.decode("utf-8", errors="replace")


def commits(root, rng):
    out = git(root, "log", "--format=%H%x1f%an%x1f%cn%x1f%B%x1e", rng)
    rows = []
    for rec in out.split("\x1e"):
        rec = rec.strip("\n")
        if not rec:
            continue
        sha, an, cn, body = (rec.split("\x1f") + ["", "", "", ""])[:4]
        rows.append((sha[:7], an, cn, body))
    return rows


def added_lines(root, rng):
    """(path, new-file line number, text) for every added line; binary files listed by path."""
    out = git(root, "diff", "--unified=0", "--no-color", "--no-ext-diff", "-M", rng)
    rows, binary, path, n = [], [], None, 0
    for line in out.splitlines():
        if line.startswith("+++ "):
            path = None if line[4:] == "/dev/null" else line[4:].removeprefix("b/")
        elif line.startswith("Binary files ") and " and b/" in line:
            binary.append(line.rsplit(" and b/", 1)[1].removesuffix(" differ"))
        elif line.startswith("@@"):
            m = re.search(r"\+(\d+)", line)
            n = int(m.group(1)) if m else 0
        elif line.startswith("+") and path is not None:
            rows.append((path, n, line[1:]))
            n += 1
    return rows, binary


def new_paths(root, rng):
    return [p for p in git(root, "diff", "--name-only", "--diff-filter=AR", "-M", rng).splitlines() if p]


def event_env(env):
    """Fill PR and push fields from GitHub's event file, so they never appear in the step's env echo."""
    path = env.get("GITHUB_EVENT_PATH")
    if not path:
        return env
    with open(path, encoding="utf-8") as f:
        ev = json.load(f)
    pr = ev.get("pull_request") or {}
    filled = {"PR_TITLE": pr.get("title") or "", "PR_BODY": pr.get("body") or "",
              "HEAD_REF": (pr.get("head") or {}).get("ref") or "", "BASE_SHA": (pr.get("base") or {}).get("sha") or "",
              "HEAD_SHA": (pr.get("head") or {}).get("sha") or "", "BEFORE_SHA": ev.get("before") or "",
              "AFTER_SHA": ev.get("after") or ""}
    return {**env, **filled}


def run(env, root):
    env = event_env(env)
    owner, _, repo = env.get("GITHUB_REPOSITORY", "").partition("/")
    words = split_list(env.get("SCRUB_WORDS"))
    repos = split_list(env.get("SCRUB_PRIVATE_REPOS"))
    compiled = compile_patterns(owner, repo, words, repos)
    event = env.get("EVENT_NAME") or env.get("GITHUB_EVENT_NAME", "")
    hits, binary = [], []
    if event == "pull_request":
        base, head = env.get("BASE_SHA", ""), env.get("HEAD_SHA", "")
        hits += scan_text("pr-title", env.get("PR_TITLE", ""), compiled)
        hits += scan_text("pr-body", env.get("PR_BODY", ""), compiled)
        hits += scan_text("branch", env.get("HEAD_REF", ""), compiled)
        log_rng, diff_rng = "%s..%s" % (base, head), "%s...%s" % (base, head)
    elif event == "push":
        base, head = env.get("BEFORE_SHA", ""), env.get("AFTER_SHA", "")
        log_rng, diff_rng = "%s..%s" % (base, head), "%s..%s" % (base, head)
    else:
        raise RuntimeError("unsupported event: %r" % event)
    if not re.fullmatch(r"[0-9a-f]{40}", base or "") or base == ZERO or not re.fullmatch(r"[0-9a-f]{40}", head or ""):
        raise RuntimeError("base or head commit missing")
    for sha, an, cn, body in commits(root, log_rng):
        hits += scan_text("commit %s message" % sha, body, compiled)
        hits += scan_text("commit %s author" % sha, an, compiled, skip=PUBLIC_NAME)
        hits += scan_text("commit %s committer" % sha, cn, compiled, skip=PUBLIC_NAME)
    bad_names = {p for p in new_paths(root, diff_rng) if line_hits(p, compiled)}
    hits += [{"source": "file (name withheld)", "line": 0, "pattern": "match-in-file-name"} for _ in bad_names]
    rows, binary = added_lines(root, diff_rng)
    for path, n, text in rows:
        label = "file (name withheld)" if path in bad_names else "file " + path
        for name in line_hits(text, compiled):
            hits.append({"source": label, "line": n, "pattern": name})
    binary = sorted("(name withheld)" if p in bad_names else p for p in binary)
    hits.sort(key=lambda h: (h["source"], h["line"], h["pattern"]))
    verdict = "STOP" if hits else ("PASS" if words and repos else "UNSURE")
    return verdict, {"event": event, "hits": hits, "binary_skipped": binary,
                     "word_list_used": bool(words), "repo_list_used": bool(repos),
                     "note": "Matched text is never printed."}


def summary_table(verdict, report):
    lines = ["### PR scrub check: %s" % verdict, ""]
    if report.get("hits"):
        lines += ["| Source | Line | Pattern |", "|---|---|---|"]
        lines += ["| %s | %s | %s |" % (h["source"], h["line"], h["pattern"]) for h in report["hits"]]
    if verdict == "UNSURE":
        lines.append("Word list or repo list secret missing: not a pass.")
    return "\n".join(lines) + "\n"


def main(argv, env):
    root = argv[1] if len(argv) > 1 else "."
    try:
        verdict, report = run(env, root)
    except Exception as ex:
        print(json.dumps({"error": str(ex)[:300]}, sort_keys=True))
        print("ERROR")
        return 3
    print(json.dumps(report, indent=2, sort_keys=True))
    print(verdict)
    if env.get("GITHUB_STEP_SUMMARY"):
        with open(env["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(summary_table(verdict, report))
    return {"PASS": 0, "STOP": 1, "UNSURE": 2}[verdict]


if __name__ == "__main__":
    sys.exit(main(sys.argv, dict(os.environ)))
