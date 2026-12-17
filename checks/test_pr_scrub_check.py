#!/usr/bin/env python3
"""Tests for pr_scrub_check.py. Standard library only; needs git on PATH.

Every value is made up. Bad values are joined from parts at run time so this
file never matches a scrub pattern itself (the check scans added lines,
this file included).

Run:  python3 test_pr_scrub_check.py
"""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pr_scrub_check as pc  # noqa: E402


def j(*parts):
    return "".join(parts)


WORDS = [j("Zephy", "rine"), j("Quil", "lon")]
REPOS = [j("alpha", "-notes"), j("beta", "-lab"), "home-repo"]
C = pc.compile_patterns("acme-owner", "home-repo", WORDS, REPOS)


def hits(line):
    return pc.line_hits(line, C)


GOOD = [
    ("plain summary", "Add retry to the upload step"),
    ("conventional type", "fix: handle empty config file"),
    ("branch", "docs/install-steps"),
    ("version-ish words", "UTF-8 COVID-19 HTTP-200 array-12 err-12"),
    ("log as a verb", "Log in to the app and Log 12 lines"),
    ("issue number", "Closes #12"),
    ("human co-author without email", "Co-authored-by: Pat Lee"),
    ("ai credit, claude", j("Assisted", "-by: Claude")),
    ("ai credit, chatgpt", j("Assisted", "-by: ChatGPT")),
    ("own repo name allowed", "home-repo docs"),
    ("shared check reference", j("      - uses: acme-owner/alpha", "-notes/tools/pr-scrub@abc123")),
    ("public doc link", "https://docs.github.com/en/actions"),
]

BAD = [
    ("upper tracker id", j("Fix R", "R-11", "70 check"), "tracker-id"),
    ("lower branch id", j("r", "r-12/add-tests"), "tracker-id"),
    ("no-hyphen tag", j("r", "r1170-session-tag"), "tracker-id"),
    ("decision id", j("see D", "C-32", "14."), "tracker-id"),
    ("packet code", j("R", "R-1113-P14-Q3"), "tracker-id"),
    ("idea id", j("ide", "a-105"), "tracker-id"),
    ("finding id", j("F", "-0014 note"), "finding-id"),
    ("log ref", j("Lo", "g 95", "37"), "log-ref"),
    ("log range", j("Lo", "gs 9404/9405"), "log-ref"),
    ("claude session link", j("https://cla", "ude.ai/code/session_x"), "session-link"),
    ("chatgpt link", j("https://chat", "gpt.com/c/abc"), "session-link"),
    ("session trailer", j("Clau", "de-Session: x"), "ai-trailer"),
    ("ai co-author", j("Co-authored-by: Clau", "de <noreply", "@", "anthropic.com>"), "ai-trailer"),
    ("ai footer", j("Generated with [Clau", "de Code](x)"), "ai-footer"),
    ("drive link", j("https://dri", "ve.google.com/file/d/abc"), "private-link"),
    ("private word", j("thanks Zephy", "rine"), "word-list"),
    ("other private repo name", j("see alpha", "-notes"), "private-repo-name"),
    ("other repo link", j("https://git", "hub.com/acme-owner/beta", "-lab"), "same-owner-other-repo"),
    ("email", j("pat", "@", "example.org"), "email-address"),
    ("token shape", j("gh", "p_", "A" * 24), "key-or-token-shape"),
]


class Patterns(unittest.TestCase):
    def test_good(self):
        for name, line in GOOD:
            with self.subTest(name):
                self.assertEqual(hits(line), [], name)

    def test_bad(self):
        for name, line, pattern in BAD:
            with self.subTest(name):
                self.assertIn(pattern, hits(line), name)

    def test_uses_line_allows_only_the_home_repo(self):
        line = j("  - uses: acme-owner/alpha", "-notes/tools/x@1 # beta", "-lab")
        self.assertIn("private-repo-name", hits(line))

    def test_this_file_is_clean(self):
        for n, line in enumerate(Path(__file__).read_text(encoding="utf-8").splitlines(), 1):
            with self.subTest(line=n):
                self.assertEqual(hits(line), [])


def sh(cwd, *args):
    return subprocess.run(args, cwd=cwd, capture_output=True, check=True, text=True).stdout.strip()


class GitRuns(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        d = self.d = self.tmp.name
        sh(d, "git", "init", "-q", "-b", "main")
        sh(d, "git", "config", "user.email", j("t", "@", "example.invalid"))
        sh(d, "git", "config", "user.name", "Test")
        Path(d, "old.txt").write_text(j("legacy R", "R-1 line\n"), encoding="utf-8")
        sh(d, "git", "add", "."); sh(d, "git", "commit", "-qm", "Start")
        self.base = sh(d, "git", "rev-parse", "HEAD")

    def tearDown(self):
        self.tmp.cleanup()

    def commit(self, msg, name, text):
        Path(self.d, name).write_text(text, encoding="utf-8")
        sh(self.d, "git", "add", "."); sh(self.d, "git", "commit", "-qm", msg)
        return sh(self.d, "git", "rev-parse", "HEAD")

    def env(self, head, **kw):
        e = {"EVENT_NAME": "pull_request", "GITHUB_REPOSITORY": "acme-owner/home-repo",
             "BASE_SHA": self.base, "HEAD_SHA": head, "PR_TITLE": "Add notes", "PR_BODY": "Adds notes.",
             "HEAD_REF": "docs/notes", "SCRUB_WORDS": ",".join(WORDS), "SCRUB_PRIVATE_REPOS": ",".join(REPOS)}
        e.update(kw)
        return e

    def test_clean_pr_passes_and_legacy_lines_are_ignored(self):
        head = self.commit("Add notes", "notes.txt", "plain words\n")
        verdict, rep = pc.run(self.env(head), self.d)
        self.assertEqual((verdict, rep["hits"]), ("PASS", []))

    def test_author_name_may_be_a_listed_word_but_text_may_not(self):
        sh(self.d, "git", "config", "user.name", WORDS[0])
        head = self.commit("Add notes", "notes.txt", "plain\n")
        self.assertEqual(pc.run(self.env(head), self.d)[0], "PASS")
        head = self.commit("Thanks " + WORDS[0], "more.txt", "plain\n")
        self.assertEqual(pc.run(self.env(head), self.d)[0], "STOP")

    def test_seeded_bad_pr_stops_on_every_source(self):
        msg = j("Add notes\n\nClau", "de-Session: x\n")
        head = self.commit(msg, "notes.txt", j("see D", "C-9\n"))
        e = self.env(head, PR_TITLE=j("R", "R-7 notes"), PR_BODY=j("https://cla", "ude.ai/code/s"),
                     HEAD_REF=j("r", "r-7/notes"))
        verdict, rep = pc.run(e, self.d)
        self.assertEqual(verdict, "STOP")
        srcs = {h["source"].split(" ")[0] for h in rep["hits"]}
        self.assertEqual(srcs, {"pr-title", "pr-body", "branch", "commit", "file"})
        self.assertNotIn(j("R", "R-7"), str(rep))

    def test_bad_file_name_is_withheld(self):
        head = self.commit("Add file", j("r", "r-5-notes.txt"), "plain\n")
        verdict, rep = pc.run(self.env(head), self.d)
        self.assertEqual(verdict, "STOP")
        self.assertNotIn(j("r", "r-5"), str(rep))

    def test_missing_lists_unsure(self):
        head = self.commit("Add notes", "notes.txt", "plain\n")
        verdict, _ = pc.run(self.env(head, SCRUB_WORDS="", SCRUB_PRIVATE_REPOS=""), self.d)
        self.assertEqual(verdict, "UNSURE")

    def test_push_event(self):
        head = self.commit(j("Fix R", "R-3"), "a.txt", "x\n")
        e = {"EVENT_NAME": "push", "GITHUB_REPOSITORY": "acme-owner/home-repo", "BEFORE_SHA": self.base,
             "AFTER_SHA": head, "SCRUB_WORDS": "a", "SCRUB_PRIVATE_REPOS": "b"}
        self.assertEqual(pc.run(e, self.d)[0], "STOP")

    def test_event_file_is_read(self):
        import json as _json
        head = self.commit("Add notes", "notes.txt", "plain\n")
        ev = Path(self.d, "..", "ev.json").resolve()
        ev.write_text(_json.dumps({"pull_request": {"title": j("R", "R-2 notes"), "body": "", "head": {
            "ref": "docs/x", "sha": head}, "base": {"sha": self.base}}}), encoding="utf-8")
        e = {"GITHUB_EVENT_NAME": "pull_request", "GITHUB_EVENT_PATH": str(ev), "GITHUB_REPOSITORY": "acme-owner/home-repo",
             "SCRUB_WORDS": "a", "SCRUB_PRIVATE_REPOS": "b"}
        verdict, rep = pc.run(e, self.d)
        ev.unlink()
        self.assertEqual((verdict, [h["source"] for h in rep["hits"]]), ("STOP", ["pr-title"]))

    def test_exit_codes(self):
        head = self.commit("Add notes", "notes.txt", "plain\n")
        with open(os.devnull, "w") as dn:
            old, sys.stdout = sys.stdout, dn
            try:
                self.assertEqual(pc.main(["x", self.d], self.env(head)), 0)
                self.assertEqual(pc.main(["x", self.d], self.env(head, PR_TITLE=j("R", "R-1"))), 1)
                self.assertEqual(pc.main(["x", self.d], self.env(head, SCRUB_WORDS="")), 2)
                self.assertEqual(pc.main(["x", self.d], self.env(head, BASE_SHA="")), 3)
            finally:
                sys.stdout = old


if __name__ == "__main__":
    unittest.main(verbosity=1)
