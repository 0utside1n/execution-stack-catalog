#!/usr/bin/env python3
"""Tests for checks/asset_checks.py and its use in checks/esc_check.py. Standard library only.

Every case is made up from the three example assets (copied, then broken in one place) or from
small made-up entry lists. A broken case must produce its problem (the check stops); the good
cases must produce none. Canary strings planted in bad values must never appear in any output
(names, never values).

Run:  python3 checks/test_asset_checks.py
"""
import copy
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))
import asset_checks as ac  # noqa: E402

CANARY = "CANARY-5b7e20"
LAYERS = {x["id"] for x in json.loads((REPO / "formats" / "layers.json").read_text(encoding="utf-8"))["layers"]}
EXAMPLES = ("claude-code-bash-guard", "git-secret-scan-hooks", "build-tracking-kit", "claude-code-control-level-profiles",
            "claude-code-family-core-guard", "claude-code-core-skills", "claude-code-reviewer-agent")


def load_asset(name):
    return json.loads((REPO / "assets" / f"{name}.json").read_text(encoding="utf-8"))


ENTRY_IDS = {e for n in EXAMPLES for e in load_asset(n)["serves"].get("entries", [])}
ASSET_IDS = set(EXAMPLES)


def problems(a, own=None):
    return ac.asset_problems(a, LAYERS, ENTRY_IDS, ASSET_IDS, own or a.get("id"))


def guard():
    return load_asset("claude-code-bash-guard")


def user_test(result="pass", by="the owner", on="2026-11-20"):
    return {"what": "w", "how": "h", "expected": "e", "result": result, "run_by": by, "run_on": on}


def set_tests(a, tests, status):
    a["verification"]["tests"] = tests
    a["verification"]["status"] = status
    return a


# (name, change to a copy of the guard asset, text a problem must contain)
ASSET_CASES = [
    ("pass without run_by", lambda a: set_tests(a, [dict(user_test(), run_by=None)], "untested") and a["verification"]["tests"][0].pop("run_by"), "no run_by"),
    ("pass without run_on", lambda a: set_tests(a, [user_test()], "partly-tested") and a["verification"]["tests"][0].pop("run_on"), "no run_on"),
    ("fail without run_on", lambda a: set_tests(a, [user_test("fail")], "failed") and a["verification"]["tests"][0].pop("run_on"), "no run_on"),
    ("run_on not a real date", lambda a: set_tests(a, [user_test(on="2026-13-40")], "partly-tested"), "real date"),
    ("run_on wrong shape", lambda a: set_tests(a, [user_test(on="23 Nov 2026")], "partly-tested"), "real date"),
    ("a test failed, status says partly-tested", lambda a: set_tests(a, [user_test("pass"), user_test("fail")], "partly-tested"), "a test failed but verification.status is not failed"),
    ("status failed, nothing failed", lambda a: set_tests(a, [user_test("pass")], "failed"), "status is failed but no test failed"),
    ("tested with a CI pass but a failed user test", lambda a: set_tests(a, [user_test("fail"), user_test("pass", by="source repo CI")], "tested"), "a test failed but verification.status is not failed"),
    ("tested with a CI pass and a user test that was not run", lambda a: set_tests(a, [user_test("pass", by="source repo CI"), {"what": "w", "how": "h", "expected": "e", "result": "not-run", "run_by": "a user"}], "tested"), "status tested needs at least one test run outside"),
    ("tested with a CI failure only", lambda a: set_tests(a, [user_test("pass"), user_test("fail", by="source repo CI")], "tested"), "a test failed but verification.status is not failed"),
    ("tested with a not-run test", lambda a: set_tests(a, [user_test("pass"), {"what": "w", "how": "h", "expected": "e", "result": "not-run"}], "tested"), "status tested needs at least one test run outside"),
    ("tested on CI passes only", lambda a: set_tests(a, [user_test("pass", by="source repo CI")], "tested"), "status tested needs at least one test run outside"),
    ("partly-tested on CI pass only", lambda a: set_tests(a, [user_test("pass", by="source repo CI")], "partly-tested"), "partly-tested needs at least one user-side pass"),
    ("partly-tested with nothing run", lambda a: set_tests(a, [{"what": "w", "how": "h", "expected": "e", "result": "not-run"}], "partly-tested"), "partly-tested needs at least one user-side pass"),
    ("untested with a user-side pass", lambda a: set_tests(a, [user_test("pass")], "untested"), "status untested but a user-side test has a result"),
    ("guard with low risk", lambda a: a["verification"].update(risk_if_wrong="low"), "needs risk_if_wrong medium or high"),
    ("guard with no known gaps", lambda a: a["verification"].update(known_gaps=[]), "non-empty known_gaps"),
    ("guard with the gate none", lambda a: a["enable_gate"].update(needs="none"), "enable gate other than none"),
    ("guard without the outside-review gate", lambda a: a["enable_gate"].update(needs="user-yes"), "user-yes-after-outside-review"),
    ("scanner with the gate none", lambda a: a.update(safety_role="scanner") or a["enable_gate"].update(needs="none"), "enable gate other than none"),
    ("hardening with low risk", lambda a: a.update(safety_role="hardening") or a["verification"].update(risk_if_wrong="low"), "needs risk_if_wrong medium or high"),
    ("reviewed not a date", lambda a: a["quality"].update(reviewed="soon"), "quality.reviewed"),
    ("unknown layer", lambda a: a["serves"].update(layers=["no-such-layer"]), "serves.layers names a layer"),
    ("unknown entry", lambda a: a["serves"].update(entries=["no-such-entry"]), "serves.entries names an entry"),
    ("unknown related asset", lambda a: a.update(related_assets=["no-such-asset"]), "related_assets names an asset that does not exist"),
    ("related to itself", lambda a: a.update(related_assets=["claude-code-bash-guard"]), "related_assets names the asset itself"),
]


class AssetRules(unittest.TestCase):
    def test_unavailable_source_is_not_a_fabricated_revision(self):
        a = guard()
        a["source"].update(repo=None, path=None, commit=None, copied_into_esc=False)
        self.assertEqual(problems(a), [])
        a["source"]["commit"] = "abcdef0"
        self.assertTrue(any("unavailable source" in p for p in problems(a)))
        a["source"].update(commit=None, copied_into_esc=True)
        self.assertTrue(any("unavailable source" in p for p in problems(a)))

    def test_the_example_assets_have_no_problems(self):
        for name in EXAMPLES:
            with self.subTest(name):
                self.assertEqual(problems(load_asset(name)), [])

    def test_each_broken_asset_stops(self):
        for name, change, expect in ASSET_CASES:
            with self.subTest(name):
                a = guard()
                change(a)
                got = problems(a)
                self.assertTrue(any(expect in m for m in got), f"{name}: no problem containing {expect!r}; got {got}")

    def test_good_variants_have_no_problems(self):
        a = guard()
        set_tests(a, [user_test("pass"), user_test("pass", by="a user")], "tested")
        self.assertEqual(problems(a), [])
        a = guard()
        set_tests(a, [user_test("pass"), user_test("pass", by="source repo CI")], "tested")  # CI rows are ignored
        self.assertEqual(problems(a), [])
        a = guard()
        set_tests(a, [user_test("pass"), {"what": "w", "how": "h", "expected": "e", "result": "not-run", "run_by": "source repo CI"}], "tested")
        self.assertEqual(problems(a), [])
        a = guard()
        set_tests(a, [user_test("pass"), user_test("pass", by="source repo CI", on="2026-11-21")], "tested")
        self.assertEqual(problems(a), [])
        a = guard()
        set_tests(a, [user_test("pass"), {"what": "w", "how": "h", "expected": "e", "result": "not-run", "run_by": "source repo CI"}], "partly-tested")
        self.assertEqual(problems(a), [])
        a = guard()
        set_tests(a, [user_test("fail"), user_test("pass")], "failed")
        self.assertEqual(problems(a), [])
        a = guard()
        set_tests(a, [user_test("pass", by="source repo CI", on="2026-11-20")], "untested")
        self.assertEqual(problems(a), [])
        a = load_asset("build-tracking-kit")  # safety_role none: no gate rules
        a["enable_gate"]["needs"] = "none"
        self.assertEqual(problems(a), [])

    def test_scanner_and_hardening_with_a_real_gate_have_no_problems(self):
        for role, gate in (("scanner", "user-yes"), ("scanner", "user-yes-after-test"), ("hardening", "user-yes-after-outside-review")):
            with self.subTest(role + " " + gate):
                a = load_asset("git-secret-scan-hooks")
                a["safety_role"] = role
                a["enable_gate"]["needs"] = gate
                a["verification"]["risk_if_wrong"] = "medium"
                a["verification"]["known_gaps"] = ["one gap"]
                self.assertEqual(problems(a), [])

    def test_guard_with_known_gaps_missing_stops(self):
        a = guard()
        a["verification"].pop("known_gaps")
        self.assertTrue(any("non-empty known_gaps" in m for m in problems(a)))

    def test_wrong_types_do_not_crash(self):
        for bad in ({}, {"verification": []}, {"verification": {"tests": "x", "status": []}},
                    {"verification": {"tests": [None, 3]}, "serves": "x", "related_assets": 5, "safety_role": ["guard"]},
                    {"enable_gate": [], "safety_role": "guard", "quality": []}):
            with self.subTest(str(bad)[:30]):
                self.assertIsInstance(problems(bad, "x"), list)

    def test_names_never_values(self):
        a = guard()
        a["verification"]["tests"] = [dict(user_test("pass"), run_by=f"{CANARY}-by", run_on=f"{CANARY}-on")]
        a["verification"]["status"] = f"{CANARY}-status"
        a["safety_role"] = "guard"
        a["enable_gate"]["needs"] = f"{CANARY}-gate"
        a["verification"]["risk_if_wrong"] = f"{CANARY}-risk"
        a["serves"] = {"layers": [f"{CANARY}-layer"], "entries": [f"{CANARY}-entry"]}
        a["related_assets"] = [f"{CANARY}-asset"]
        a["quality"]["reviewed"] = f"{CANARY}-day"
        got = problems(a)
        self.assertTrue(got)
        self.assertNotIn(CANARY, json.dumps(got))


# ----------------------------------------------------------------------------- requires

def ent(requires=None):
    e = {"id": "x"}
    if requires is not None:
        e["requires"] = requires
    return e


REQ_CASES = [
    ("unknown target", {"a": ent(["nope"])}, "neither an entry nor a layer"),
    ("duplicate target", {"a": ent(["b", "b"]), "b": ent()}, "lists a target twice"),
    ("self", {"a": ent(["a"])}, "names the entry itself"),
    ("two-entry cycle", {"a": ent(["b"]), "b": ent(["a"])}, "part of a cycle"),
    ("three-entry cycle", {"a": ent(["b"]), "b": ent(["c"]), "c": ent(["a"])}, "part of a cycle"),
]


class Format02Checks(unittest.TestCase):
    """Asset format 0.2: parts, module, generator and source.version."""

    def profiles(self):
        return load_asset("claude-code-control-level-profiles")

    def module(self):
        a = load_asset("build-tracking-kit")
        a.update(format_version="0.2", kind="module", module={"applies_when": ["any"], "undo": "Revert its commit.", "must_refuse": ["A version that opens a port."]})
        return a

    def test_good_0_2_assets_pass(self):
        self.assertEqual(problems(self.profiles()), [])
        self.assertEqual(problems(self.module()), [])
        g = load_asset("build-tracking-kit")
        g.update(format_version="0.2", kind="generator")
        self.assertEqual(problems(g), [])

    def test_each_broken_0_2_asset_stops(self):
        cases = [
            ("parts in 0.1", lambda a: a.update(format_version="0.1"), "format_version is not 0.2"),
            ("duplicate part", lambda a: a["parts"].append(dict(a["parts"][0])), "same part id twice"),
            ("no core or variants", lambda a: [p.update(role="add-on") for p in a["parts"]], "core part or a set of variants"),
            ("part path without source", lambda a: a["parts"][0].update(path="x/y.json"), "source is not distributed"),
        ]
        for name, change, expect in cases:
            with self.subTest(name):
                a = self.profiles()
                change(a)
                self.assertTrue(any(expect in m for m in problems(a)), f"{name}: {problems(a)}")
        m = self.module()
        m.pop("module")
        self.assertIn("kind module needs a module block", problems(m))
        m = self.module()
        m["module"]["conflicts"] = ["no-such-asset"]
        self.assertIn("module.conflicts names an asset that does not exist", problems(m))
        g = load_asset("build-tracking-kit")
        g["module"] = self.module()["module"]
        g["format_version"] = "0.2"
        self.assertIn("a module block belongs only to kind module", problems(g))


class RequiresRules(unittest.TestCase):
    def test_good_lists_have_no_problems(self):
        entries = {"a": ent(["b", "storage-db"]), "b": ent(["c"]), "c": ent([]), "d": ent(), "e": ent(["c", "b"])}
        self.assertEqual(ac.requires_problems(entries, LAYERS), [])

    def test_each_broken_list_stops(self):
        for name, entries, expect in REQ_CASES:
            with self.subTest(name):
                got = ac.requires_problems(entries, LAYERS)
                self.assertTrue(any(expect in m for _, m in got), f"{name}: {got}")

    def test_a_cycle_is_reported_on_each_member_and_not_on_a_bystander(self):
        entries = {"a": ent(["b"]), "b": ent(["a"]), "c": ent(["a"])}
        got = {e for e, m in ac.requires_problems(entries, LAYERS) if "cycle" in m}
        self.assertEqual(got, {"a", "b"})

    def test_wrong_types_do_not_crash(self):
        entries = {"a": {"requires": "x"}, "b": {"requires": [1, None, ["c"]]}, "c": "text", "d": {"requires": [["a"]]}}
        self.assertIsInstance(ac.requires_problems(entries, LAYERS), list)

    def test_canary_target_is_not_echoed(self):
        got = ac.requires_problems({"a": ent([f"{CANARY}-target"])}, LAYERS)
        self.assertTrue(got)
        self.assertNotIn(CANARY, json.dumps(got))


# --------------------------------------------------------------------- the command line

def run_cli(root):
    p = subprocess.run([sys.executable, "-B", str(HERE / "esc_check.py"), str(root)], capture_output=True, text=True)
    return p.returncode, p.stdout


_BASE = {}


def make_root(tmp):
    """A copy of the parts of ESC the check reads: formats, guide template, assets and the whole catalog."""
    if "dir" not in _BASE:
        _BASE["tmp"] = tempfile.TemporaryDirectory()
        base = Path(_BASE["tmp"].name) / "base"
        for d in ("formats", "guides", "assets"):
            shutil.copytree(REPO / d, base / d)
        shutil.copytree(REPO / "catalog" / "entries", base / "catalog" / "entries")
        _BASE["dir"] = base
    root = Path(tmp) / "esc"
    shutil.copytree(_BASE["dir"], root)
    return root


def edit_json(path, change):
    d = json.loads(path.read_text(encoding="utf-8"))
    change(d)
    path.write_text(json.dumps(d, indent=2), encoding="utf-8", newline="\n")


class CommandLine(unittest.TestCase):
    def test_small_checkout_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, out = run_cli(make_root(tmp))
        self.assertEqual(code, 0, out[-600:])
        self.assertEqual(out.strip().splitlines()[-1], "PASS")
        self.assertNotIn("assets/ files against the asset format", out)
        self.assertIn(f'"assets": {len(EXAMPLES)}', out)

    def test_assets_files_folder_and_readme_are_accepted(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            for stray in (".gitkeep", ".DS_Store", "notes.txt", "Thumbs.db"):  # stray top-level files are ignored
                (root / "assets" / stray).write_text("x", encoding="utf-8")
            (root / "assets" / "files" / "some-id").mkdir(parents=True)
            (root / "assets" / "files" / "some-id" / "guard.json").write_text("not an asset record", encoding="utf-8")
            (root / "assets" / "files" / "some-id" / "run.sh").write_text("echo hi\n", encoding="utf-8")
            code, out = run_cli(root)
        self.assertEqual(code, 0, out[-600:])
        self.assertEqual(out.strip().splitlines()[-1], "PASS")

    def test_each_broken_checkout_stops_with_its_reason(self):
        guard_file = lambda r: r / "assets" / "claude-code-bash-guard.json"  # noqa: E731
        cases = [
            ("guard gate none", lambda r: edit_json(guard_file(r), lambda d: d["enable_gate"].update(needs="none")), "enable gate other than none"),
            ("status tested on CI only", lambda r: edit_json(guard_file(r), lambda d: (d["verification"].update(status="tested"), d["verification"]["tests"][:] .__setitem__(slice(None), [{"what": "w", "how": "h", "expected": "e", "result": "pass", "run_by": "source repo CI", "run_on": "2026-11-20"}]))), "status tested needs at least one test run outside"),
            ("schema: missing required key", lambda r: edit_json(guard_file(r), lambda d: d.pop("privacy")), "missing required 'privacy'"),
            ("schema: unknown key", lambda r: edit_json(guard_file(r), lambda d: d.update(owner_name="x")), "unexpected property"),
            ("id differs from file name", lambda r: edit_json(guard_file(r), lambda d: d.update(id="other-name")), "id must equal the file name"),
            ("unknown layer", lambda r: edit_json(guard_file(r), lambda d: d["serves"].update(layers=["no-such-layer"])), "serves.layers names a layer"),
            ("run_by is not a role", lambda r: edit_json(guard_file(r), lambda d: d["verification"]["tests"][0].update(run_by="someone", result="pass", run_on="2026-11-20")), "is not one of the allowed values"),
            ("asset file is a list", lambda r: (r / "assets" / "listy.json").write_text("[]", encoding="utf-8"), "must be a JSON object"),
            ("asset file is null", lambda r: (r / "assets" / "nully.json").write_text("null", encoding="utf-8"), "must be a JSON object"),
            ("asset in a sub-folder", lambda r: ((r / "assets" / "extra").mkdir(), (r / "assets" / "extra" / "evil.json").write_text("{}", encoding="utf-8")), "not in sub-folders"),
            ("unknown entry in serves", lambda r: edit_json(guard_file(r), lambda d: d["serves"].update(entries=["no-such-entry"])), "serves.entries names an entry"),
            ("unknown related asset", lambda r: edit_json(guard_file(r), lambda d: d.update(related_assets=["no-such-asset"])), "related_assets names an asset"),
            ("asset that is not JSON", lambda r: (r / "assets" / "broken.json").write_text("{not json", encoding="utf-8"), "cannot read JSON"),
            ("entry requires an unknown target", lambda r: edit_json(r / "catalog/entries/cloudflare-containers.json", lambda d: d.update(requires=["no-such-thing"])), "neither an entry nor a layer"),
            ("entry requires cycle", lambda r: (edit_json(r / "catalog/entries/cloudflare-containers.json", lambda d: d.update(requires=["cloudflare-workers"])), edit_json(r / "catalog/entries/cloudflare-workers.json", lambda d: d.update(requires=["cloudflare-containers"]))), "part of a cycle"),
            ("entry requires lists a target twice", lambda r: edit_json(r / "catalog/entries/cloudflare-containers.json", lambda d: d.update(requires=["cloudflare-workers", "cloudflare-workers"])), "lists a target twice"),
        ]
        for name, change, reason in cases:
            with self.subTest(name):
                with tempfile.TemporaryDirectory() as tmp:
                    root = make_root(tmp)
                    change(root)
                    code, out = run_cli(root)
                self.assertEqual(code, 1, out[-400:])
                self.assertEqual(out.strip().splitlines()[-1], "STOP")
                self.assertIn(reason, out)

    def test_canary_values_are_not_echoed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)

            def plant(d):
                d["enable_gate"]["needs"] = f"{CANARY}-gate"
                d["verification"]["risk_if_wrong"] = f"{CANARY}-risk"
                d["serves"]["layers"] = [f"{CANARY}-layer"]
                d["related_assets"] = [f"{CANARY}-asset"]
                d["quality"]["reviewed"] = f"{CANARY}-day"
                d["name"] = [f"{CANARY}-name"]
            edit_json(root / "assets" / "claude-code-bash-guard.json", plant)
            edit_json(root / "catalog/entries/cloudflare-containers.json", lambda d: d.update(requires=[f"{CANARY}-target"]))
            code, out = run_cli(root)
        self.assertEqual(code, 1)
        self.assertNotIn(CANARY, out)


def tearDownModule():
    if "tmp" in _BASE:
        _BASE["tmp"].cleanup()


if __name__ == "__main__":
    unittest.main(verbosity=1)
