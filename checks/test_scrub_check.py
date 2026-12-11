#!/usr/bin/env python3
"""Tests for checks/scrub_check.py public-shape allowances. Standard library only.

Every case is made up. Good cases are public shapes that must not stop the check; bad cases
must still stop it. Bad values are built by joining parts at run time, so this file itself
never matches a scrub pattern (the scrub check scans every file in the repo, this one included).

Run:  python3 checks/test_scrub_check.py
"""
import re
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scrub_check as sc  # noqa: E402

COMPILED = {k: re.compile(v) for k, v in sc.PATTERNS.items()}


def j(*parts):
    return "".join(parts)


def hits(line):
    return sc.line_hits(line, COMPILED)


GOOD = [
    ("Linear pricing page", "https://linear.app/pricing"),
    ("Linear pricing page with query", "https://linear.app/pricing?plan=business"),
    ("Linear help page (unchanged)", "https://linear.app/docs/triage"),
    ("numbered Google help article", "https://support.google.com/" + j("acc", "ounts/answer/1", "2345678")),
    ("numbered Google help article, nested path and query",
     "https://support.google.com/a/users/answer/" + j("98765", "432") + "?hl=en"),
    ("date-style version tag with v", "release v1.0." + j("2025", "1231")),
    ("date-style version tag in a link query", "https://git.example.org/tool/plain/README?h=v1.0." + j("2025", "0101")),
    ("date-style version tag with build", "app 0.18." + j("2025", "113005")),
    ("date-style version in JSON", '"version": "2.3.' + j("2026", "0228") + '"'),
    ("short number", "port 8080 and 1234567"),
]

BAD = [
    ("Linear workspace link", j("https://linear.app/", "acme-team/issue/ABC-1"), "private-link"),
    ("Linear path starting with pricing", j("https://linear.app/", "pricing-team/view"), "private-link"),
    ("Google Docs link", j("https://docs.google", ".com/document/d/abc"), "private-link"),
    ("account-like number", j("account 1234", "5678", "90"), "long-digit-run"),
    ("help article on another host", j("https://support.example.com/answer/", "1234", "5678"), "long-digit-run"),
    ("Google help article number over nine digits", j("https://support.google.com/a/answer/", "12345", "67890"),
     "long-digit-run"),
    ("number after a help article on the same line",
     j("https://support.google.com/a/answer/1234 card ", "4111", "1111", "1111", "1111"), "long-digit-run"),
    ("bare date-like number", j("build ", "2025", "1231"), "long-digit-run"),
    ("version tag with month 13", j("v1.0.", "2025", "1301"), "long-digit-run"),
    ("version tag with day 32", j("v1.0.", "2025", "0132"), "long-digit-run"),
    ("version tag with a three-digit build", j("1.0.", "2025", "0101", "123"), "long-digit-run"),
    ("fourth version part after the date", j("1.0.", "2025", "0101", ".5"), "long-digit-run"),
    ("date run inside a longer dotted number", j("1.2.3.", "2025", "0101"), "long-digit-run"),
]


class PublicShapes(unittest.TestCase):
    def test_good_cases_pass(self):
        for name, line in GOOD:
            with self.subTest(name):
                self.assertEqual(hits(line), [], name)

    def test_bad_cases_still_stop(self):
        for name, line, pattern in BAD:
            with self.subTest(name):
                self.assertIn(pattern, hits(line), name)

    def test_allowance_only_covers_its_own_pattern(self):
        # A token shape inside a help-article line still stops the check.
        line = "https://support.google.com/a/answer/12345 " + j("gh", "p_", "A" * 24)
        self.assertIn("key-or-token-shape", hits(line))

    def test_this_file_is_clean(self):
        text = Path(__file__).read_text(encoding="utf-8")
        for n, line in enumerate(text.splitlines(), 1):
            with self.subTest(line=n):
                self.assertEqual(hits(line), [])


if __name__ == "__main__":
    unittest.main(verbosity=1)
