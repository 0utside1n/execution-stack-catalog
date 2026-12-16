#!/usr/bin/env python3
"""Tests for checks/guide_checks.py and its use in checks/esc_check.py. Standard library only.

Every case is made up: a small good template, a good plan, and one broken copy for each rule.
A broken case must produce its problem (the check stops); the good cases must produce none.
Canary strings planted in bad values must never appear in any message (names, never values).

Run:  python3 checks/test_guide_checks.py
"""
import hashlib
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
import guide_checks as g  # noqa: E402

CANARY = "CANARY-8f3a91"
LAYERS = ["alpha", "beta", "gamma", "delta", "backup", "hosting-provider"]


# ------------------------------------------------------------------ made-up template

def step(sid, phase="build", kind="core", requires=(), adds=False, tier="B", layers=(), tag="B", decisions=()):
    fm = (f'---\nid: "{sid}"\ntitle: "Title of {sid}"\nphase: {phase}\nkind: {kind}\n'
          f'layers: [{", ".join(layers)}]\nentries: []\ndecisions: [{", ".join(decisions)}]\n'
          f'requires: [{", ".join(requires)}]\nadds_data: {"true" if adds else "false"}\nassets: []\n'
          f'tier_max: {tier}\nlevel: {{recommended: 1, highest: 2}}\n'
          f'template: {{id: "{sid}", version: "0.1.0"}}\nbasis: "made-up case"\n---\n')
    parts = [f"# Title of {sid}\n"]
    for sec in g.SECTIONS:
        body = f"1. ({tag}) Do the thing.\n" if sec == "Steps" else "Text.\n"
        parts.append(f"## {sec}\n\n{body}")
    return fm + "\n".join(parts)


def good_files():
    s = "guides/template/steps/"
    return {
        "formats/layers.json": json.dumps({"layers": [{"id": x} for x in LAYERS]}),
        "guides/template/TEMPLATE_VERSION": "0.1.0\n",
        s + "foundation/F1-first.md": step("F1", "foundation", tier="A", tag="A", decisions=["gamma"]),
        s + "foundation/F2-second.md": step("F2", "foundation", requires=["F1"]),
        s + "foundation/F3-third.md": step("F3", "foundation", requires=["F2"]),
        s + "safety/S-backup-restore-drill.md": step("S-backup-restore-drill", requires=["F3"], decisions=["backup"]),
        s + "safety/S-decide-backup.md": step("S-decide-backup", requires=["F3"], decisions=["backup"]),
        s + "safety/S-secure.md": step("S-secure", requires=["F3"], tier="C", tag="C"),
        s + "safety/S-rehearse-change.md": step("S-rehearse-change", requires=["S-secure"]),
        s + "move/M1-provision.md": step("M1", "move", requires=["S-rehearse-change"], decisions=["hosting-provider"]),
        s + "upkeep/U1-keep-healthy.md": step("U1", "upkeep", requires=["F3"]),
        s + "layers/L-alpha.md": step("L-alpha", layers=["alpha"], adds=True, requires=["F3"]),
        s + "layers/L-beta.md": step("L-beta", layers=["beta"], requires=["F3"]),
        s + "layers/L-gamma.md": step("L-gamma", layers=["gamma"], requires=["F3"]),
        s + "layers/L-delta.md": step("L-delta", layers=["delta"], requires=["F3"]),
        s + "layers/L-backup.md": step("L-backup", layers=["backup"], requires=["F3"]),
        s + "layers/L-hosting-provider.md": step("L-hosting-provider", layers=["hosting-provider"], requires=["F3"]),
        s + "common/D-decide-layer.md": step("D-decide-layer", requires=["F3"]),
        s + "common/G-glue.md": step("G-glue", requires=["F3"]),
        s + "common/C-custom-work.md": step("C-custom-work", requires=["F3"]),
        s + "common/E-enable-asset.md": step("E-enable-asset", requires=["F3"]),
        "guides/template/selection-rules.md": "# Rules\n\n| `F3` | `S-secure` | `L-alpha` `M1` |\n",
        "guides/template/build-repo/VARIABLES.md": "| Variable | Meaning |\n|---|---|\n| `build_name` | name |\n",
        "guides/template/tracking/RESUME.md.jinja": "Build {{ build_name }}\n",
    }


def write(root, files):
    for rel, text in files.items():
        p = Path(root) / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8", newline="\n")


def sub(files, rel, old, new, count=1):
    assert old in files[rel], f"case is stale: {old!r} not in {rel}"
    files[rel] = files[rel].replace(old, new, count)


A = "guides/template/steps/layers/L-alpha.md"
B = "guides/template/steps/layers/L-beta.md"
RULES = "guides/template/selection-rules.md"
VARS = "guides/template/build-repo/VARIABLES.md"
RESUME = "guides/template/tracking/RESUME.md.jinja"


def m_move(files, src, dst):
    files[dst] = files.pop(src)


def m_swap_sections(f):
    t = f[A]
    a, b = t.index("## Checkpoint"), t.index("## Undo")
    c = t.index("## Common problems")
    f[A] = t[:a] + t[b:c] + t[a:b] + t[c:]


TEMPLATE_CASES = [
    # (name, change to the good files, text the problem must contain)
    ("missing key", lambda f: sub(f, A, 'basis: "made-up case"\n', ""), "missing 'basis'"),
    ("unknown key", lambda f: sub(f, A, "kind: core\n", "kind: core\nowner: x\n"), "step-format.md does not list"),
    ("bad phase", lambda f: sub(f, A, "phase: build", "phase: sometime"), "phase is not one"),
    ("bad kind", lambda f: sub(f, A, "kind: core", "kind: maybe"), "kind is not one"),
    ("bad id", lambda f: sub(f, A, 'id: "L-alpha"', 'id: "alpha"'), "id is not a library id"),
    ("tier_max too low", lambda f: sub(f, A, "tier_max: B", "tier_max: A"), "not the highest tier tag"),
    ("tier_max too high", lambda f: sub(f, A, "tier_max: B", "tier_max: C"), "not the highest tier tag"),
    ("tier_max bad letter", lambda f: sub(f, A, "tier_max: B", "tier_max: D"), "tier_max must be A, B or C"),
    ("no tier tag", lambda f: sub(f, A, "(B) ", ""), "no line tagged"),
    ("sections out of order", m_swap_sections, "fixed order"),
    ("section missing", lambda f: sub(f, A, "## Undo\n\nText.\n", ""), "section 'Undo' is missing"),
    ("requires unknown id", lambda f: sub(f, A, "requires: [F3]", "requires: [F9]"), "requires names a library step"),
    ("rules name unknown id", lambda f: sub(f, RULES, "`M1`", "`M1` `S-ghost`"), "names a library step that does not exist"),
    ("layer has no L- step", lambda f: f.pop(B), "layer 'beta' has no L- step"),
    ("L- step for unknown layer",
     lambda f: f.update({"guides/template/steps/layers/L-omega.md": step("L-omega", layers=["omega"])}),
     "an L- step names a layer"),
    ("layers field names unknown layer", lambda f: sub(f, A, "layers: [alpha]", "layers: [nope]"), "layers names a layer"),
    ("build variable in a library step", lambda f: sub(f, A, "Text.", "Use {{ build_name }} here.", 1), "holds a build variable"),
    ("odd braces in a library step", lambda f: sub(f, A, "Text.", "Use {{ a b }} here.", 1), "not a fill-in name"),
    ("jinja variable not listed", lambda f: sub(f, RESUME, "build_name", "other_name"), "uses build variable 'other_name'"),
    ("listed variable unused", lambda f: sub(f, VARS, "| `build_name` | name |\n", "| `build_name` | name |\n| `spare_name` | x |\n"), "lists build variable 'spare_name'"),
    ("duplicate step id", lambda f: sub(f, B, 'id: "L-beta"', 'id: "L-alpha"'), "duplicate step id"),
    ("template id differs", lambda f: sub(f, A, 'template: {id: "L-alpha"', 'template: {id: "L-other"'), "template.id differs"),
    ("template version differs", lambda f: sub(f, A, 'version: "0.1.0"', 'version: "0.2.0"'), "template.version differs"),
    ("level order", lambda f: sub(f, A, "recommended: 1, highest: 2", "recommended: 3, highest: 2"), "level.recommended is above"),
    ("level out of range", lambda f: sub(f, A, "recommended: 1, highest: 2", "recommended: 1, highest: 9"), "level must be"),
    ("adds_data not a boolean", lambda f: sub(f, A, "adds_data: true", "adds_data: yes please"), "adds_data must be true or false"),
    ("wrong folder", lambda f: m_move(f, B, "guides/template/steps/common/L-beta.md"), "not in the folder for its id prefix"),
    ("file name differs from id", lambda f: m_move(f, B, "guides/template/steps/layers/L-other.md"), "file name does not start"),
    ("front matter not closed", lambda f: sub(f, A, "basis: \"made-up case\"\n---\n", "basis: \"made-up case\"\n"), "not closed"),
    ("duplicate front matter key", lambda f: sub(f, A, "kind: core\n", "kind: core\nkind: core\n"), "duplicate key"),
    ("front matter missing", lambda f: f.update({A: "# no front matter\n"}), "no front matter"),
    ("build variable in the front matter", lambda f: sub(f, A, 'title: "Title of L-alpha"', 'title: "Data {{ build_name }}"'), "holds a build variable"),
    ("tier_max is a list", lambda f: sub(f, A, "tier_max: B", "tier_max: [B]"), "tier_max must be A, B or C"),
    ("tier_max is a mapping", lambda f: sub(f, A, "tier_max: B", "tier_max: {a: b}"), "tier_max must be A, B or C"),
    ("rules name a plain-text id that does not exist", lambda f: sub(f, RULES, "| `F3` |", "| `F3` | M2 |"), "names a library step that does not exist"),
    ("TEMPLATE_VERSION missing", lambda f: f.pop("guides/template/TEMPLATE_VERSION"), "TEMPLATE_VERSION cannot be read"),
    ("non-md file in steps", lambda f: f.update({"guides/template/steps/notes.txt": "x"}), "only .md files"),
]


class TemplateChecks(unittest.TestCase):
    def run_template(self, files):
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, files)
            return g.check_template(tmp, LAYERS)

    def test_good_template_has_no_problems(self):
        problems, lib, n = self.run_template(good_files())
        self.assertEqual(problems, [])
        self.assertEqual(n, 19)
        self.assertIn("L-alpha", lib)

    def test_each_broken_template_stops(self):
        for name, change, expect in TEMPLATE_CASES:
            with self.subTest(name):
                files = good_files()
                change(files)
                problems, _, _ = self.run_template(files)
                self.assertTrue(any(expect in m for _, m in problems), f"{name}: no problem containing {expect!r}; got {problems}")

    def test_names_never_values(self):
        F1 = "guides/template/steps/foundation/F1-first.md"
        planted = [
            (A, "phase: build", f"phase: {CANARY}-phase"),
            (A, "requires: [F3]", f"requires: [{CANARY}-req]"),
            (A, 'title: "Title of L-alpha"', f'title: [{CANARY}-title'),  # unreadable front matter
            (B, "tier_max: B", f"tier_max: {CANARY}-tier"),
            (B, "tier_max: B", f"tier_max: [{CANARY}-tier]"),
            (B, 'basis: "made-up case"', f'basis: ["{CANARY}-basis"]'),
            (B, "kind: core", f"kind: {CANARY}-kind"),
            (B, "level: {recommended: 1, highest: 2}", f"level: {{recommended: {CANARY}, highest: 2}}"),
            (F1, "layers: []", f"layers: [{CANARY}-layer]"),
            (A, 'template: {id: "L-alpha"', f'template: {{id: "{CANARY}-id"'),
            (RULES, "`M1`", f"`S-{CANARY.lower()}`"),
        ]
        for path, old, new in planted:
            with self.subTest(new[:30]):
                files = good_files()
                sub(files, path, old, new)
                problems, _, _ = self.run_template(files)
                self.assertTrue(problems)
                self.assertNotIn(CANARY.lower(), json.dumps(problems).lower())

    def test_a_file_that_is_not_utf8_stops_cleanly(self):
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, good_files())
            for rel in (VARS, RULES, "guides/template/TEMPLATE_VERSION", A):
                (Path(tmp) / rel).write_bytes(b"\xff\xfe\x00bad")
            problems, _, _ = g.check_template(tmp, LAYERS)
        self.assertTrue(any("cannot be read" in m for _, m in problems))

    def test_real_template_passes_and_a_broken_copy_stops(self):
        layers = [x["id"] for x in json.loads((REPO / "formats" / "layers.json").read_text(encoding="utf-8"))["layers"]]
        with tempfile.TemporaryDirectory() as tmp:
            shutil.copytree(REPO / "guides" / "template", Path(tmp) / "guides" / "template")
            problems, lib, n = g.check_template(tmp, layers)
            self.assertEqual(problems, [])
            self.assertEqual(n, len(lib))
            f = Path(tmp) / "guides/template/steps/layers/L-storage-db.md"
            f.write_text(f.read_text(encoding="utf-8").replace("tier_max: C", "tier_max: A"), encoding="utf-8", newline="\n")
            problems, _, _ = g.check_template(tmp, layers)
            self.assertTrue(any("not the highest tier tag" in m for _, m in problems))


class RuleMapChecks(unittest.TestCase):
    """The seed rule block in AGENTS.md.jinja and safeguards/rule-map.md agree."""
    CASES = [
        ("seed rule missing", "AGENTS.md.jinja", "- [R-SEED-03]", "- [R-XSEED-03]", "seed rule is missing"),
        ("seed rule twice", "AGENTS.md.jinja", "- [R-SEED-04]", "- [R-SEED-05]", "seed rule is missing or appears more than once"),
        ("retired id used again", "AGENTS.md.jinja", "[R-ESC-12]", "[R-ESC-11]", "retired build rule id is still used"),
        ("rule with no map row", "rule-map.md", "| R-ESC-09 | build only |", "| R-ESC-99 | build only |", "has no rule-map row"),
        ("extends without seed id", "rule-map.md", "| R-ESC-01 | extends | R-SEED-05 |", "| R-ESC-01 | extends | |", "must name seed rule ids"),
        ("build only with seed id", "rule-map.md", "| R-ESC-02 | build only | |", "| R-ESC-02 | build only | R-SEED-01 |", "build-only row names a seed rule"),
    ]

    def layers(self):
        return [x["id"] for x in json.loads((REPO / "formats" / "layers.json").read_text(encoding="utf-8"))["layers"]]

    def test_real_rules_pass_and_each_break_stops(self):
        layers = self.layers()
        for name, fname, old, new, expect in self.CASES:
            with self.subTest(name), tempfile.TemporaryDirectory() as tmp:
                shutil.copytree(REPO / "guides" / "template", Path(tmp) / "guides" / "template")
                f = Path(tmp) / "guides/template/safeguards" / fname
                text = f.read_text(encoding="utf-8")
                self.assertIn(old, text, name)
                f.write_text(text.replace(old, new, 1), encoding="utf-8", newline="\n")
                problems, _, _ = g.check_template(tmp, layers)
                self.assertTrue(any(expect in m for _, m in problems), f"{name}: got {problems}")

    def test_missing_rule_map_stops(self):
        with tempfile.TemporaryDirectory() as tmp:
            shutil.copytree(REPO / "guides" / "template", Path(tmp) / "guides" / "template")
            (Path(tmp) / "guides/template/safeguards/rule-map.md").unlink()
            problems, _, _ = g.check_template(tmp, self.layers())
            self.assertTrue(any("rule-map.md is missing" in m for _, m in problems))


class StepSubLineChecks(unittest.TestCase):
    """Example, Expect and Gate sub-lines and floor check lines (step-format.md 2a)."""
    GOOD = ("1. **Floor check** (A): read the floors.\n   Gate: every floor is met\n"
            "2. (B) Do it.\n   Example: `{{ entry.name }} init` Check\n   Expect: a line saying it worked\n")
    BAD = [
        ("not indented", "1. (B) Do it.\nGate: it holds\n", "not indented three spaces"),
        ("wrong indent", "1. (B) Do it.\n  Expect: output\n", "not indented three spaces"),
        ("no numbered line", "Text first.\n   Gate: it holds\n1. (B) Do it.\n", "not indented three spaces"),
        ("empty", "1. (B) Do it.\n   Expect:\n", "is empty"),
        ("unmarked example", "1. (B) Do it.\n   Example: `{{ entry.name }} init`\n", "not marked Confirmed"),
        ("real command in library", "1. (B) Do it.\n   Example: `tool init` Check\n", "must use fill-ins"),
        ("floor check not tier A", "1. **Floor check** (B): read the floors.\n", "tagged (A) only"),
    ]

    def run_steps(self, steps):
        files = good_files()
        path = "guides/template/steps/layers/L-alpha.md"
        files[path] = files[path].replace("1. (B) Do the thing.\n", steps)
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, files)
            problems, _, _ = g.check_template(tmp, LAYERS)
        return [m for p, m in problems if p.endswith("L-alpha.md")]

    def test_good_sub_lines_pass(self):
        self.assertEqual(self.run_steps(self.GOOD), [])

    def test_each_bad_sub_line_stops(self):
        for name, steps, expect in self.BAD:
            with self.subTest(name):
                probs = self.run_steps(steps)
                self.assertTrue(any(expect in m for m in probs), f"{name}: {probs}")


class AcceptanceSpecs(unittest.TestCase):
    """Two example stack specs drawn from real stacks are acceptance cases for the formats (checks/acceptance/README.md)."""

    @classmethod
    def setUpClass(cls):
        import esc_check
        cls.ec = esc_check
        cls.schema = json.loads((REPO / "formats/stack-spec.schema.json").read_text(encoding="utf-8"))
        cls.entries = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in (REPO / "catalog/entries").glob("*.json")}
        cls.layers = json.loads((REPO / "formats/layers.json").read_text(encoding="utf-8"))["layers"]
        cls.modes = {m["id"] for m in json.loads((REPO / "formats/hosting-modes.json").read_text(encoding="utf-8"))["modes"]}
        cls.assets = {p.stem for p in (REPO / "assets").glob("*.json")}

    def problems(self, spec):
        self.ec.errors.clear()
        self.ec.validate(spec, self.schema, "stack-spec", "acceptance.json")
        self.ec.check_dates(spec, "acceptance.json")
        self.ec.check_stack(spec, "acceptance.json", self.entries, {x["id"] for x in self.layers}, self.modes, self.assets, self.layers)
        out = [x["problem"] for x in self.ec.errors]
        self.ec.errors.clear()
        return out

    def load(self, name):
        return json.loads((HERE / "acceptance" / name).read_text(encoding="utf-8"))

    def test_both_specs_pass(self):
        for name in ("trading-options-research.stack-spec.json", "research-evidence-store.stack-spec.json"):
            with self.subTest(name):
                self.assertEqual(self.problems(self.load(name)), [])

    def test_trading_spec_needs_tier_c_for_the_engine_that_can_place_orders(self):
        spec = self.load("trading-options-research.stack-spec.json")
        engine = next(c for c in spec["choices"] if c.get("entry") == "nautilus")
        engine["approval_tier"] = "B"
        self.assertIn("a choice whose entry can act on accounts needs approval_tier C", self.problems(spec))

    def test_trading_spec_asset_class_coverage_is_recomputed(self):
        spec = self.load("trading-options-research.stack-spec.json")
        spec["asset_classes"] = ["equities", "options", "prediction-markets"]
        self.assertIn("asset-classes-covered result does not match the chosen trading entries", self.problems(spec))
        row = next(x for x in spec["checks"] if x["check"] == "asset-classes-covered")
        row["result"] = "unknown"
        self.assertEqual(self.problems(spec), [])


# ------------------------------------------------------------------------ made-up plans

def plan_text(rows, version="0.1.0", sha="0" * 64, version_n=1):
    out = [f"plan_version: {version_n}", f'spec: {{path: "stack-spec.json", sha256: "{sha}"}}',
           f'template_version: "{version}"', 'catalog_ref: "abc1234"', "steps:"]
    for r in rows:
        req = ", ".join(f'"{x}"' for x in r[3])
        ent = f', entries: [{", ".join(r[6])}]' if len(r) > 6 else ""
        out.append(f'  - {{n: "{r[0]}", from: {r[1]}, phase: {r[2]}, kind: {r[4] if len(r) > 4 else "core"}, '
                   f'requires: [{req}], why: "{r[5] if len(r) > 5 else "rule 1"}"{ent}}}')
    out.append("local_edits: []")
    return "\n".join(out) + "\n"


def good_rows():
    return [
        ("0.1", "F1", "foundation", []),
        ("0.2", "F2", "foundation", ["0.1"]),
        ("0.3", "F3", "foundation", ["0.2"]),
        ("1.1", "S-backup-restore-drill", "build", ["0.3"]),
        ("1.2", "L-alpha", "build", ["1.1"]),
        ("1.3", "S-secure", "build", ["1.2"]),
        ("1.4", "S-rehearse-change", "build", ["1.3"]),
        ("3.1", "U1", "upkeep", ["1.4"]),
        ("3.2", "L-beta", "upkeep", ["3.1"], "later"),
    ]


def checkpoints_text(rows):
    out = ["steps:"]
    for r in rows:
        kind = r[4] if len(r) > 4 else "core"
        out += [f'  - n: "{r[0]}"', f'    title: "Title {r[1]}"', f"    kind: {kind}",
                "    requires: [" + ", ".join(f'"{x}"' for x in r[3]) + "]", "    status: todo", "    evidence: null"]
    return "\n".join(out) + "\n"


def build_dir(tmp, rows=None, envs=None, plan_kw=None, spec_after=None, checkpoints=None, spec_extra=None, gaps_md=None):
    """Make tmp/guide/plan.yaml, tmp/stack-spec.json and tmp/tracking/checkpoints.yaml."""
    rows = rows or good_rows()
    spec = {"format_version": "0.2"}
    if envs is not None:
        spec["environments"] = envs
    spec.update(spec_extra or {})
    spec_bytes = json.dumps(spec).encode("utf-8")
    (tmp / "guide").mkdir(parents=True)
    (tmp / "tracking").mkdir(parents=True)
    (tmp / "stack-spec.json").write_bytes(spec_bytes)
    (tmp / "guide" / "plan.yaml").write_text(
        plan_text(rows, sha=hashlib.sha256(spec_bytes).hexdigest(), **(plan_kw or {})), encoding="utf-8", newline="\n")
    (tmp / "tracking" / "checkpoints.yaml").write_text(
        checkpoints if checkpoints is not None else checkpoints_text(rows), encoding="utf-8", newline="\n")
    if spec_after:
        (tmp / "stack-spec.json").write_bytes(spec_after)
    if gaps_md is not None:
        (tmp / "tracking" / "GAPS.md").write_text(gaps_md, encoding="utf-8", newline="\n")
    return tmp / "guide" / "plan.yaml"


# A spec that passes formats/stack-spec.schema.json and trips no selection-rule check (one skipped optional layer).
VALID_SPEC = {"spec_id": "made-up", "catalog_ref": "abc1234", "created": "2026-01-01",
              "choices": [{"layer": "notes", "status": "skipped", "assets": []}], "checks": [], "gaps": []}

ONE_ENV = [{"id": "own", "mode": "own-computer", "role": "rehearse", "order": 1}]
TWO_ENV = [{"id": "own", "mode": "own-computer", "role": "rehearse", "order": 1},
           {"id": "box", "mode": "vps", "role": "live", "order": 2}]


def rows_with(**edits):
    """good_rows with changes: edits maps a row index to a replacement tuple, or None to drop it."""
    rows = good_rows()
    for i, new in sorted(edits.items(), reverse=True):
        idx = int(i[1:])
        if new is None:
            rows.pop(idx)
        else:
            rows[idx] = new
    return rows


def move_rows():
    rows = good_rows()
    rows.insert(7, ("2.1", "M1", "move", ["1.4"]))
    rows[8] = ("3.1", "U1", "upkeep", ["2.1"])
    return rows


PLAN_CASES = [
    # (name, kwargs for build_dir, text a problem must contain)
    ("requires a number that does not exist", dict(rows=rows_with(r4=("1.2", "L-alpha", "build", ["9.9"]))), "plan number that does not exist"),
    ("requires itself", dict(rows=rows_with(r4=("1.2", "L-alpha", "build", ["1.2"]))), "requires itself"),
    ("cycle", dict(rows=rows_with(r0=("0.1", "F1", "foundation", ["0.2"]))), "dependency cycle"),
    ("requires a later step", dict(rows=rows_with(r1=("0.2", "F2", "foundation", ["0.3"]))), "comes later in the plan"),
    ("F2 and F3 swapped", dict(rows=rows_with(r1=("0.2", "F3", "foundation", ["0.1"]), r2=("0.3", "F2", "foundation", ["0.2"]))), "F1, F2 and F3 are not the first three"),
    ("core row after U1", dict(rows=good_rows() + [("3.3", "L-beta", "upkeep", ["3.1"], "core")]), "other than a later row follows U1"),
    ("U1 missing", dict(rows=rows_with(r7=None, r8=None)), "no U1 row"),
    ("S-secure missing", dict(rows=rows_with(r5=("1.3", "L-beta", "build", ["1.2"]))), "no S-secure row"),
    ("S-rehearse-change missing", dict(rows=rows_with(r6=("1.4", "L-beta", "build", ["1.3"]))), "no S-rehearse-change row"),
    ("rehearse before secure", dict(rows=rows_with(r5=("1.3", "S-rehearse-change", "build", ["1.2"]), r6=("1.4", "S-secure", "build", ["1.3"]))), "comes before S-secure"),
    ("wrong phase number", dict(rows=rows_with(r4=("0.9", "L-alpha", "build", ["1.1"]))), "wrong phase number"),
    ("duplicate n", dict(rows=rows_with(r5=("1.2", "S-secure", "build", ["1.2"]))), "same n"),
    ("n goes back within a phase", dict(rows=rows_with(r5=("1.0", "S-secure", "build", ["1.2"]))), "do not increase"),
    ("phase goes backwards", dict(rows=rows_with(r3=("0.4", "S-backup-restore-drill", "foundation", ["0.3"]), r4=("1.2", "L-alpha", "build", ["0.4"]), r5=("0.5", "S-secure", "foundation", ["1.2"]))), "not in phase order"),
    ("row without why", dict(rows=rows_with(r4=("1.2", "L-alpha", "build", ["1.1"], "core", ""))), "no why"),
    ("unknown from", dict(rows=rows_with(r4=("1.2", "L-nope", "build", ["1.1"]))), "names no library step"),
    ("bad phase word", dict(rows=rows_with(r4=("1.2", "L-alpha", "sometime", ["1.1"]))), "phase is not one"),
    ("backup step after data step", dict(rows=rows_with(r3=("1.1", "L-alpha", "build", ["0.3"]), r4=("1.2", "S-backup-restore-drill", "build", ["1.1"]))), "backup step comes after the first data step"),
    ("S-decide-backup counts as the backup step", dict(rows=rows_with(r3=("1.1", "S-decide-backup", "build", ["0.3"]), r4=("1.2", "L-alpha", "build", ["1.1"]))), None),  # decide-backup counts: no problem
    ("no backup at all", dict(rows=rows_with(r3=("1.1", "L-beta", "build", ["0.3"]))), "no backup step"),
    ("move step with one environment", dict(rows=move_rows(), envs=ONE_ENV), "move steps exist only with two environments"),
    ("two environments but no move step", dict(envs=TWO_ENV), "must exist then"),
    ("move step before rehearse", dict(rows=[("0.1", "F1", "foundation", []), ("0.2", "F2", "foundation", ["0.1"]), ("0.3", "F3", "foundation", ["0.2"]), ("1.1", "S-secure", "build", ["0.3"]), ("2.1", "M1", "move", ["1.1"]), ("1.2", "S-rehearse-change", "build", ["1.1"]), ("3.1", "U1", "upkeep", ["1.2"])], envs=TWO_ENV), "not in phase order"),
    ("move step before rehearse, phases in order", dict(rows=[("0.1", "F1", "foundation", []), ("0.2", "F2", "foundation", ["0.1"]), ("0.3", "F3", "foundation", ["0.2"]), ("1.1", "S-secure", "build", ["0.3"]), ("2.1", "M1", "move", ["1.1"]), ("2.2", "S-rehearse-change", "move", ["1.1"]), ("3.1", "U1", "upkeep", ["2.2"])], envs=TWO_ENV), "a move step comes before S-rehearse-change"),
    ("step before a library step it requires", dict(rows=rows_with(r5=("1.3", "S-rehearse-change", "build", ["1.2"]), r6=("1.4", "S-secure", "build", ["1.3"]))), "before a library step it requires"),
    ("fixed-phase step in the wrong phase", dict(rows=rows_with(r7=("1.5", "U1", "build", ["1.4"]))), "differs from its library step's phase"),
    ("spec file changed after hashing", dict(spec_after=b'{"format_version": "0.2", "extra": 1}'), "spec file's hash differs"),
    ("template version differs", dict(plan_kw=dict(version="0.9.9")), "template_version differs"),
    ("plan_version 2", dict(plan_kw=dict(version_n=2)), "plan_version must be 1"),
    ("checkpoints: other n", dict(checkpoints=checkpoints_text(good_rows()).replace('"1.2"', '"1.9"', 1)), "differs from its plan row"),
    ("checkpoints: one row short", dict(checkpoints=checkpoints_text(good_rows()[:-1])), "different number of steps"),
    ("checkpoints: bad status", dict(checkpoints=checkpoints_text(good_rows()).replace("status: todo", "status: finished", 1)), "status that is not allowed"),
    ("checkpoints: core step skipped", dict(checkpoints=checkpoints_text(good_rows()).replace("status: todo", "status: skipped", 1)), "core step is marked skipped"),
    ("checkpoints: extra key", dict(checkpoints=checkpoints_text(good_rows()).replace("    evidence: null", "    evidence: null\n    note: x", 1)), "does not have exactly"),
    ("checkpoints: evidence not text", dict(checkpoints=checkpoints_text(good_rows()).replace("evidence: null", "evidence: 5", 1)), "evidence is not null or text"),
    ("checkpoints: no title", dict(checkpoints=checkpoints_text(good_rows()).replace('title: "Title F1"', 'title: ""', 1)), "has no title"),
]


class PlanChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmpdir = tempfile.TemporaryDirectory()
        write(cls.tmpdir.name, good_files())
        problems, cls.lib, _ = g.check_template(cls.tmpdir.name, LAYERS)
        assert problems == [], problems

    @classmethod
    def tearDownClass(cls):
        cls.tmpdir.cleanup()

    def run_plan(self, **kw):
        with tempfile.TemporaryDirectory() as tmp:
            plan = build_dir(Path(tmp), **kw)
            return g.check_plan(plan, self.lib, "0.1.0")

    def test_good_plan_has_no_problems(self):
        problems, notes = self.run_plan()
        self.assertEqual(problems, [])
        self.assertTrue(any("checkpoints" not in n for n in notes))
        problems, _ = self.run_plan(rows=move_rows(), envs=TWO_ENV)
        self.assertEqual(problems, [])

    def test_backup_just_after_the_first_data_step_is_allowed_when_the_why_says_so(self):
        rows = rows_with(r3=("1.1", "L-alpha", "build", ["0.3"]),
                         r4=("1.2", "S-backup-restore-drill", "build", ["1.1"], "core", "rule 5: just after the first data step"))
        problems, _ = self.run_plan(rows=rows)
        self.assertEqual(problems, [])

    def test_each_broken_plan_stops(self):
        for name, kw, expect in PLAN_CASES:
            with self.subTest(name):
                problems, _ = self.run_plan(**kw)
                if expect is None:
                    self.assertEqual(problems, [], name)
                else:
                    self.assertTrue(any(expect in m for m in problems), f"{name}: no problem containing {expect!r}; got {problems}")

    def test_plan_without_spec_or_checkpoints_says_what_was_not_checked(self):
        with tempfile.TemporaryDirectory() as tmp:
            plan = build_dir(Path(tmp))
            (Path(tmp) / "stack-spec.json").unlink()
            (Path(tmp) / "tracking" / "checkpoints.yaml").unlink()
            problems, notes = g.check_plan(plan, self.lib, "0.1.0")
        self.assertEqual(problems, [])
        self.assertTrue(any("spec file not found" in n for n in notes))
        self.assertTrue(any("checkpoints.yaml" in n for n in notes))

    def test_spec_path_cannot_leave_the_build_repo(self):
        with tempfile.TemporaryDirectory() as tmp:
            plan = build_dir(Path(tmp))
            text = plan.read_text(encoding="utf-8").replace('path: "stack-spec.json"', 'path: "../secret.json"')
            plan.write_text(text, encoding="utf-8", newline="\n")
            problems, _ = g.check_plan(plan, self.lib, "0.1.0")
        self.assertTrue(any("must stay inside the build repo" in m for m in problems))

    def test_unreadable_yaml_stops_and_never_echoes_values(self):
        for bad in (f'steps: [{CANARY}-open\n', f"steps:\n\t- {CANARY}\n", f"steps: &{CANARY}\n  - a\n",
                    f"plan_version: 1\nplan_version: 1\nx: {CANARY}\n", f'steps:\n  - {{n: "{CANARY}"\n'):
            with self.subTest(bad[:12]):
                with tempfile.TemporaryDirectory() as tmp:
                    plan = Path(tmp) / "guide" / "plan.yaml"
                    plan.parent.mkdir()
                    plan.write_text(bad, encoding="utf-8")
                    problems, _ = g.check_plan(plan, self.lib, "0.1.0")
                self.assertTrue(problems)
                self.assertNotIn(CANARY, json.dumps(problems))

    def test_canary_values_in_a_plan_are_not_echoed(self):
        rows = [("0.1", "F1", "foundation", []), ("0.2", f"{CANARY}-from", "foundation", [f"{CANARY}-req"], f"{CANARY}-kind", f"{CANARY}-why")]
        with tempfile.TemporaryDirectory() as tmp:
            plan = build_dir(Path(tmp), rows=rows)
            text = plan.read_text(encoding="utf-8").replace('catalog_ref: "abc1234"', f'catalog_ref: [{CANARY}-ref]')
            plan.write_text(text, encoding="utf-8", newline="\n")
            problems, _ = g.check_plan(plan, self.lib, "0.1.0")
        self.assertTrue(problems)
        self.assertNotIn(CANARY, json.dumps(problems))



# ------------------------------------------------- plan against the stack spec (rules 3 and 5 to 9)

ALPHA = {"layer": "alpha", "status": "chosen", "entry": "e-alpha", "assets": []}
BETA = {"layer": "beta", "status": "chosen", "entry": "e-beta", "when": "later"}
GAMMA = {"layer": "gamma", "status": "undecided"}
DELTA = {"layer": "delta", "status": "skipped"}


def spec_of(*choices, gaps=()):
    """A spec: alpha built now, beta later, gamma undecided (F1 decides it), delta skipped."""
    return {"choices": list(choices) if choices else [ALPHA, BETA, GAMMA, DELTA], "gaps": list(gaps)}


def with_rows(extra_rows, index):
    rows = good_rows()
    for k, row in enumerate(extra_rows):
        rows.insert(index + k, row)
    return rows


def renumber(rows):
    """Fresh n in every phase and requires pointing at the row before, so a case only names the order."""
    out, count, prev = [], {}, None
    for r in rows:
        ph = PHASE_NUM[r[2]]
        count[ph] = count.get(ph, 0) + 1
        n = f"{ph}.{count[ph]}"
        out.append((n, r[1], r[2], [prev] if prev else [], *r[4:]))
        prev = n
    return out


PHASE_NUM = {"foundation": 0, "build": 1, "move": 2, "live": 2, "upkeep": 3}
GAPS_HEAD = "| Found | Kind | Step | Issue | Evidence | Status |\n|---|---|---|---|---|---|\n"
GAPS_ROW = "| 2026-11-23 | Missing step | 1.2 | made-up row | none | Open |\n"


class StackSpecChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmpdir = tempfile.TemporaryDirectory()
        write(cls.tmpdir.name, good_files())
        problems, cls.lib, _ = g.check_template(cls.tmpdir.name, LAYERS)
        assert problems == [], problems

    @classmethod
    def tearDownClass(cls):
        cls.tmpdir.cleanup()

    def run_stack(self, rows, spec, entries=None, gaps_md=None, lib=None, envs=None, parents=None):
        with tempfile.TemporaryDirectory() as tmp:
            plan = build_dir(Path(tmp), rows=renumber(rows), spec_extra=spec, gaps_md=gaps_md, envs=envs)
            return g.check_plan(plan, lib or self.lib, "0.1.0", entries, parents)

    def ok(self, rows, spec, **kw):
        problems, _ = self.run_stack(rows, spec, **kw)
        self.assertEqual(problems, [])

    def stops(self, rows, spec, expect, **kw):
        """The case must stop, and every problem must be the intended one (no pass for the wrong reason)."""
        problems, _ = self.run_stack(rows, spec, **kw)
        self.assertTrue(problems, "the case did not stop")
        self.assertEqual([m for m in problems if expect not in m], [], f"other problems besides {expect!r}")

    def test_a_plan_that_matches_its_spec_passes(self):
        self.ok(good_rows(), spec_of())

    def test_a_spec_with_no_choices_is_reported_as_not_checked(self):
        problems, notes = self.run_stack(good_rows(), {})
        self.assertEqual(problems, [])
        self.assertTrue(any("has no choices list" in n and "every selection-rules check" in n for n in notes))

    def test_a_missing_spec_file_says_the_spec_checks_were_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            plan = build_dir(Path(tmp))
            (Path(tmp) / "stack-spec.json").unlink()
            problems, notes = g.check_plan(plan, self.lib, "0.1.0")
        self.assertEqual(problems, [])
        self.assertTrue(any("every selection-rules check that reads the stack spec" in n for n in notes))

    # rule 3
    def test_a_chosen_layer_with_no_step_stops(self):
        self.stops(good_rows(), spec_of(ALPHA, BETA, GAMMA, {"layer": "delta", "status": "chosen", "entry": "e-delta"}),
                   "chosen layer 'delta' is built by no step in the plan: rule 3 names L-delta")

    def test_one_product_entry_for_two_layers_may_share_one_step_but_a_custom_build_may_not(self):
        shared = spec_of(ALPHA, BETA, GAMMA, {"layer": "delta", "status": "chosen", "entry": "e-alpha"})
        self.ok(good_rows(), shared)  # no catalog given: a share is allowed
        self.ok(good_rows(), shared, entries={"e-alpha": {"kind": "product"}})
        for kind in ("custom-build", "pattern"):
            self.stops(good_rows(), shared, "chosen layer 'delta' is built by no step", entries={"e-alpha": {"kind": kind}})

    def test_a_layer_built_in_f2_or_f3_does_not_absorb_another_layer(self):
        lib = dict(self.lib)
        lib["L-hosting"] = {"layers": ["hosting"]}  # rule 3 table: hosting is built in F3
        hosting = {"layer": "hosting", "status": "chosen", "entry": "e-shared", "assets": []}
        self.ok(good_rows(), spec_of(hosting), lib=lib)
        self.stops(good_rows(), spec_of(hosting, {"layer": "delta", "status": "chosen", "entry": "e-shared"}),
                   "chosen layer 'delta' is built by no step", lib=lib)

    def test_hosting_provider_is_built_by_m1_with_move_steps_and_by_its_own_step_without(self):
        hp = {"layer": "hosting-provider", "status": "chosen", "entry": "e-hp", "assets": []}
        self.stops(good_rows(), spec_of(hp), "chosen layer 'hosting-provider' is built by no step in the plan: rule 3 names L-hosting-provider")
        self.ok(with_rows([("0.0", "L-hosting-provider", "build", [])], 5), spec_of(hp))
        moving = good_rows()
        moving.insert(7, ("2.1", "M1", "move", ["1.4"]))
        self.ok(moving, spec_of(hp), envs=TWO_ENV)
        # with two environments the plan needs M1 anyway; an L-hosting-provider row does not stand in for it
        problems, _ = self.run_stack([r for r in moving if r[1] != "M1"] + [], spec_of(hp), envs=TWO_ENV)
        self.assertTrue(any("rule 3 names M1" in m for m in problems))

    # rule 6
    def test_an_undecided_layer_needs_a_decision_step_unless_a_step_lists_it(self):
        both = spec_of(ALPHA, BETA, {"layer": "alpha", "status": "undecided"}, DELTA)
        self.ok(good_rows(), both)  # alpha is chosen as well, so it is not undecided
        open_delta = spec_of(ALPHA, BETA, GAMMA, {"layer": "delta", "status": "undecided"})
        self.stops(good_rows(), open_delta, "no D-decide-layer step")
        self.ok(with_rows([("0.0", "D-decide-layer", "build", [])], 4), open_delta)

    def test_a_row_for_a_parent_layer_is_read_as_no_row(self):
        """Rules 3 and 6 (template 0.2.0): a parent layer such as hosting is decided through its children."""
        for status in ("undecided", "skipped", "chosen"):
            row = {"layer": "delta", "status": status}
            with self.subTest(status):
                self.ok(good_rows(), spec_of(ALPHA, BETA, GAMMA, row), parents={"delta"})
        open_delta = spec_of(ALPHA, BETA, GAMMA, {"layer": "delta", "status": "undecided"})
        self.stops(good_rows(), open_delta, "no D-decide-layer step")  # not a parent: still stops
        # only the parent layers are skipped: an undecided layer that is not one still needs its step
        self.stops(good_rows(), spec_of(ALPHA, BETA, GAMMA, {"layer": "delta", "status": "undecided"}), "no D-decide-layer step",
                   parents={"hosting"})
        # a parent row is read as no row even when its status is not one the format allows
        self.ok(good_rows(), spec_of(ALPHA, BETA, GAMMA, {"layer": "delta", "status": CANARY}), parents={"delta"})

    def test_a_parent_row_with_an_assets_field_does_not_switch_off_the_rule_8_fallback(self):
        row = {"layer": "delta", "status": "skipped", "assets": []}
        spec = spec_of({k: v for k, v in ALPHA.items() if k != "assets"}, BETA, GAMMA, row)  # no other row has an assets field
        self.ok(good_rows(), spec)  # not a parent: the empty assets list is an assets field, so no fallback row is needed
        self.stops(good_rows(), spec, "no choice has an assets field", parents={"delta"})
        _, notes = self.run_stack(good_rows(), spec, parents={"delta"})
        self.assertTrue(any("parent layer is read as no row" in n for n in notes))
        _, notes = self.run_stack(good_rows(), spec)
        self.assertFalse(any("parent layer is read as no row" in n for n in notes))

    def test_an_undecided_backup_is_decided_by_the_backup_step(self):
        undecided = spec_of(ALPHA, BETA, GAMMA, DELTA, {"layer": "backup", "status": "undecided"})
        self.ok(good_rows(), undecided)  # S-backup-restore-drill lists backup under decisions
        decide = good_rows()
        decide[3] = ("1.1", "S-decide-backup", "build", ["0.3"])
        self.ok(decide, undecided)

    def test_a_skipped_layer_has_no_step(self):
        self.stops(with_rows([("0.0", "L-delta", "build", [])], 5), spec_of(), "skipped layer 'delta' has a step")
        skipped_backup = spec_of(ALPHA, BETA, GAMMA, DELTA, {"layer": "backup", "status": "skipped"})
        self.stops(with_rows([("0.0", "L-backup", "build", [])], 5), skipped_backup, "skipped layer 'backup' has a step")
        # a layer that is both skipped and chosen counts as chosen
        self.ok(good_rows(), spec_of(ALPHA, BETA, GAMMA, DELTA, {"layer": "alpha", "status": "skipped"}))

    # rule 7
    def test_glue_and_custom_work_gaps_need_a_step_or_a_missing_step_row(self):
        for kind, row in (("glue-missing", "G-glue"), ("custom-work", "C-custom-work")):
            spec = spec_of(ALPHA, BETA, GAMMA, DELTA, gaps=[{"what": "x", "kind": kind}])
            self.stops(good_rows(), spec, "neither a G-glue or C-custom-work step nor a Missing step row")
            self.ok(with_rows([("0.0", row, "build", [])], 5), spec)
            self.ok(good_rows(), spec, gaps_md=GAPS_HEAD + GAPS_ROW)
            self.stops(good_rows(), spec, "neither a G-glue", gaps_md=GAPS_HEAD)  # a header alone is no row
            other = "| 2026-11-23 | Unenforced rule | 1.2 | made-up | none | Open |\n"
            self.stops(good_rows(), spec, "neither a G-glue", gaps_md=GAPS_HEAD + other)  # another kind of row is no cover
            closed = GAPS_ROW.replace("| Open |", "| Won't fix |")
            self.stops(good_rows(), spec, "neither a G-glue", gaps_md=GAPS_HEAD + closed)
        two = spec_of(ALPHA, BETA, GAMMA, DELTA, gaps=[{"what": "x", "kind": "glue-missing"}, {"what": "y", "kind": "glue-missing"}])
        self.stops(with_rows([("0.0", "G-glue", "build", [])], 5), two, "neither a G-glue")
        self.ok(with_rows([("0.0", "G-glue", "build", [])], 5), two, gaps_md=GAPS_HEAD + GAPS_ROW)

    def test_other_gap_kinds_need_no_step(self):
        self.ok(good_rows(), spec_of(gaps=[{"what": "x", "kind": "unknown-fact"}, {"what": "y", "kind": "layer-unfilled"}]))

    # rule 8
    def test_assets_need_enable_rows(self):
        def alpha_with(enable):
            return dict(ALPHA, assets=[{"asset": "a1", "enable": enable}])
        e_build, e_later = ("0.0", "E-enable-asset", "build", []), ("0.0", "E-enable-asset", "upkeep", [], "later")
        self.stops(good_rows(), spec_of(alpha_with("now"), BETA, GAMMA, DELTA), "enable now has no E-enable-asset row")
        self.ok(with_rows([e_build], 5), spec_of(alpha_with("now"), BETA, GAMMA, DELTA))
        self.stops(good_rows(), spec_of(alpha_with("later"), BETA, GAMMA, DELTA), "enable later has no E-enable-asset row after U1")
        self.ok(with_rows([e_later], 8), spec_of(alpha_with("later"), BETA, GAMMA, DELTA))
        self.stops(with_rows([e_build], 5), spec_of(alpha_with("later"), BETA, GAMMA, DELTA), "enable later")
        self.ok(good_rows(), spec_of(alpha_with("no"), BETA, GAMMA, DELTA))

    def test_without_an_assets_field_one_optional_enable_row_comes_after_f2(self):
        bare = spec_of({"layer": "alpha", "status": "chosen", "entry": "e-alpha"})
        self.stops(good_rows(), bare, "one optional E-enable-asset row after F2")
        self.ok(with_rows([("0.0", "E-enable-asset", "build", [], "optional")], 3), bare)
        self.stops(with_rows([("0.0", "E-enable-asset", "build", [], "core")], 3), bare, "after F2")
        _, notes = self.run_stack(good_rows(), bare)
        self.assertTrue(any("rule 8 fallback" in n and "right after F3" in n and "right after F2" not in n for n in notes))
        # an assets field on any choice (here a skipped one) means the spec has the field
        self.ok(good_rows(), spec_of({"layer": "alpha", "status": "chosen", "entry": "e-alpha"}, dict(DELTA, assets=[])))

    # rule 9
    def test_later_rows_sit_in_upkeep_and_a_choices_when_sets_the_kind(self):
        self.stops(with_rows([("0.0", "L-delta", "build", [], "later")], 5), spec_of(ALPHA, BETA, GAMMA), "later row is not in the upkeep phase")
        self.stops(good_rows(), spec_of(ALPHA, dict(BETA, when="core"), GAMMA, DELTA), "layer 'beta' has a different kind")
        self.stops(good_rows(), spec_of(dict(ALPHA, when="optional"), BETA, GAMMA, DELTA), "layer 'alpha' has a different kind")
        self.ok(good_rows(), spec_of(dict(ALPHA, when="core"), BETA, GAMMA, DELTA))

    # rule 5, holds_data: a step adds data when adds_data is true OR a listed entry has a piece with holds_data true
    def test_entry_holds_data_makes_a_step_a_data_step(self):
        head = [("0.1", "F1", "foundation", []), ("0.2", "F2", "foundation", ["0.1"]), ("0.3", "F3", "foundation", ["0.2"])]
        tail = [("1.3", "S-secure", "build", ["1.2"]), ("1.4", "S-rehearse-change", "build", ["1.3"]), ("3.1", "U1", "upkeep", ["1.4"])]
        beta_first = head + [("1.1", "L-beta", "build", ["0.3"], "core", "rule 3", ["e-beta"]),
                             ("1.2", "S-backup-restore-drill", "build", ["1.1"]),
                             ("1.3", "L-alpha", "build", ["1.2"]), ("1.4", "S-secure", "build", ["1.3"]),
                             ("1.5", "S-rehearse-change", "build", ["1.4"]), ("3.1", "U1", "upkeep", ["1.5"])]
        spec = spec_of(ALPHA, dict(BETA, when="core"), GAMMA, DELTA)

        def run(rows, spec, entries):
            with tempfile.TemporaryDirectory() as tmp:
                return g.check_plan(build_dir(Path(tmp), rows=rows, spec_extra=spec), self.lib, "0.1.0", entries)

        def piece(**kw):
            return {"e-beta": {"pieces": [dict({"piece": "p"}, **kw)]}}
        after = "backup step comes after the first data step"
        self.assertTrue(any(after in m for m in run(beta_first, spec, piece(holds_data=True))[0]))
        for quiet in (piece(holds_data=False), piece(), None):  # false, unknown, no catalog: L-beta says adds_data false
            self.assertEqual(run(beta_first, spec, quiet)[0], [])
        mixed = {"e-beta": {"pieces": [{"piece": "a", "holds_data": False}, {"piece": "b"}, {"piece": "c", "holds_data": True}]}}
        self.assertTrue(any(after in m for m in run(beta_first, spec, mixed)[0]))
        self.assertTrue(any("no catalog was given" in n for n in run(beta_first, spec, None)[1]))
        # a stated false never switches adds_data off: L-alpha says adds_data true
        alpha_first = head + [("1.1", "L-alpha", "build", ["0.3"], "core", "rule 3", ["e-alpha"]),
                              ("1.2", "S-backup-restore-drill", "build", ["1.1"])] + tail
        no_data = {"e-alpha": {"pieces": [{"piece": "p", "holds_data": False}]}}
        self.assertTrue(any(after in m for m in run(alpha_first, spec_of(ALPHA), no_data)[0]))
        # foundation rows are not judged by entries: F1 to F3 come first, so no backup could precede them
        in_f2 = [head[0], head[1] + ("core", "rule 1", ["e-beta"]), head[2], ("1.1", "S-backup-restore-drill", "build", ["0.3"]),
                 ("1.2", "L-alpha", "build", ["1.1"]), ("1.3", "S-secure", "build", ["1.2"]),
                 ("1.4", "S-rehearse-change", "build", ["1.3"]), ("3.1", "U1", "upkeep", ["1.4"])]
        self.assertEqual(run(in_f2, spec_of(ALPHA), piece(holds_data=True))[0], [])

    # a spec that is odd stops instead of passing quietly
    def test_odd_typed_spec_content_stops(self):
        for odd in ({"layer": "alpha ", "status": "chosen"}, {"layer": "alpha", "status": "chosen "}, {"layer": 5, "status": "chosen"},
                    {"layer": "alpha", "status": ["chosen"]}):
            with self.subTest(odd):
                self.stops(good_rows(), spec_of(ALPHA, BETA, GAMMA, DELTA, odd), "a choice in the spec ")
        bad_asset = dict(ALPHA, assets=["a1"])
        self.stops(good_rows(), spec_of(bad_asset, BETA, GAMMA, DELTA), "an asset entry in the spec is not {asset, enable}")
        self.stops(good_rows(), spec_of(gaps=["x"]), "a gap in the spec is not a mapping with a text kind")
        self.stops(good_rows(), spec_of(ALPHA, BETA, GAMMA, DELTA, "not a mapping"), "a choice in the spec is not a mapping")

    # names, never values
    def test_values_from_the_spec_the_catalog_and_gaps_md_are_never_echoed(self):
        spec = {"choices": [
            {"layer": f"{CANARY}-layer", "status": "chosen", "entry": f"{CANARY}-entry"},
            {"layer": ["x", CANARY], "status": "chosen"},
            {"layer": "gamma", "status": [CANARY]},
            {"layer": "alpha", "status": "chosen", "entry": [CANARY], "when": [CANARY],
             "assets": [{"asset": f"{CANARY}-asset", "enable": "now"}, f"{CANARY}-bare", {"asset": 5, "enable": [CANARY]}]},
            f"{CANARY}-not-a-mapping",
            {"layer": f"{CANARY}-skipped", "status": "skipped"},
            {"layer": "beta", "status": "undecided", "why": f"{CANARY}-why"}],
            "gaps": [{"what": f"{CANARY}-gap", "kind": "glue-missing"}, f"{CANARY}-gap2", {"kind": ["custom-work", CANARY]}]}
        entries = {f"{CANARY}-entry": {"kind": f"{CANARY}-kind", "pieces": [{"piece": CANARY, "holds_data": CANARY}]}, "e-alpha": {"pieces": CANARY}}
        problems, notes = self.run_stack(good_rows(), spec, entries=entries, gaps_md=GAPS_HEAD + f"| {CANARY} | Missing step | {CANARY} | {CANARY} | {CANARY} | Open |\n")
        self.assertTrue(problems)
        self.assertNotIn(CANARY, json.dumps(problems + notes))

    def test_a_spec_that_is_not_an_object_stops(self):
        with tempfile.TemporaryDirectory() as tmp:
            plan = build_dir(Path(tmp), spec_after=b"[1, 2]")
            text = plan.read_text(encoding="utf-8").replace("0" * 64, hashlib.sha256(b"[1, 2]").hexdigest())
            plan.write_text(text, encoding="utf-8", newline="\n")
            problems, _ = g.check_plan(plan, self.lib, "0.1.0")
        self.assertTrue(any("not a JSON object" in m for m in problems))

    def test_synthetic_specs_against_real_template_and_each_missing_piece_stops_it(self):
        layers = [x["id"] for x in json.loads((REPO / "formats" / "layers.json").read_text(encoding="utf-8"))["layers"]]
        problems, lib, _ = g.check_template(REPO, layers)
        self.assertEqual(problems, [])
        # Synthetic choices, not copied private examples. Exercise real template steps
        # with one chosen layer, multiple layers, and explicit decision/glue/custom gaps.
        entries = {"fixture-store": {"kind": "product", "requires": []},
                   "fixture-notes": {"kind": "product", "requires": []}}
        store = {"layer": "storage-db", "status": "chosen", "entry": "fixture-store", "assets": []}
        notes = {"layer": "notes", "status": "chosen", "entry": "fixture-notes", "assets": []}
        cases = {
            "single": {"choices": [store], "gaps": []},
            "multiple": {"choices": [store, notes], "gaps": []},
            "decision-and-gaps": {"choices": [store, {"layer": "notes", "status": "undecided", "assets": []}],
                                  "gaps": [{"kind": "glue-missing"}, {"kind": "custom-work"}]},
        }
        for name, spec in cases.items():
            with self.subTest(name):
                rows = real_plan_rows(spec, lib)
                self.assertEqual(self.run_real(rows, spec, lib, entries)[0], [])
                def sole(layer):
                    ents = {c.get("entry") for c in spec["choices"] if c["layer"] == layer and c["status"] == "chosen"}
                    return not [c for c in spec["choices"] if c["status"] == "chosen" and c["layer"] != layer and c.get("entry") in ents]
                missing = [r for r in rows if r[1].startswith(("D-", "G-", "C-")) or (r[1].startswith("L-") and sole(r[1][2:]))]
                self.assertTrue(missing, "the example needs at least one step this case can remove")
                for gone in missing:
                    problems = self.run_real([r for r in rows if r is not gone], spec, lib, entries)[0]
                    self.assertTrue(problems, f"removing {gone[1]} did not stop the plan")
                    self.assertNotIn("fixture-store", json.dumps(problems))

    def run_real(self, rows, spec, lib, entries):
        with tempfile.TemporaryDirectory() as tmp:
            plan = build_dir(Path(tmp), rows=renumber(rows), spec_extra={k: spec[k] for k in ("choices", "gaps") if k in spec})
            return g.check_plan(plan, lib, "0.1.0", entries)


def real_plan_rows(spec, lib):
    """A plan that follows the selection rules for one real example spec (no move steps; rows in rule order)."""
    choices = [c for c in spec["choices"] if isinstance(c, dict)]
    chosen = []
    for c in choices:
        if c["status"] == "chosen" and c["layer"] not in chosen:
            chosen.append(c["layer"])
    shared = {"coding-agent": "F2", "hosting": "F3", "container-runtime": "F3", "backup": "S-backup-restore-drill"}
    rows = [("0.1", "F1", "foundation", []), ("0.2", "F2", "foundation", []), ("0.3", "F3", "foundation", [])]
    rows.append(("1.1", "S-backup-restore-drill", "build", []))
    own = [f"L-{layer}" for layer in chosen if layer not in shared and f"L-{layer}" in lib]
    ordered = []

    def place(sid):  # rule 4: a library step's own requires come first
        if sid in ordered or sid not in own:
            return
        for need in lib[sid].get("requires") or []:
            place(need)
        ordered.append(sid)
    for sid in own:
        place(sid)
    # rule 5: Secure right after the first running service, then Rehearse a change
    rows += [("1.1", sid, "build", []) for sid in ordered[:1]]
    rows += [("1.1", "S-secure", "build", []), ("1.1", "S-rehearse-change", "build", [])]
    rows += [("1.1", sid, "build", []) for sid in ordered[1:]]
    decided = {d for r in rows for d in (lib[r[1]].get("decisions") or []) if not r[1].startswith("L-")}
    for c in choices:
        if c["status"] == "undecided" and c["layer"] not in chosen and c["layer"] not in decided:
            rows.append(("1.1", "D-decide-layer", "build", []))
            decided.add(c["layer"])
    for gap in spec.get("gaps", []):
        if gap.get("kind") == "glue-missing":
            rows.append(("1.1", "G-glue", "build", []))
        if gap.get("kind") == "custom-work":
            rows.append(("1.1", "C-custom-work", "build", []))
    if not any(isinstance(c.get("assets"), list) for c in choices):
        rows.append(("1.1", "E-enable-asset", "build", [], "optional"))
    rows.append(("3.1", "U1", "upkeep", []))
    return rows


class YamlSubset(unittest.TestCase):
    def test_reads_the_shapes_the_template_uses(self):
        doc = ('plan_version: 1  # comment\nspec: {path: "a.json", sha256: "ab"}\nsteps:\n'
               '  - {n: "0.1", from: F1, requires: [], why: "rule 1"}\n  - n: "0.2"\n    requires: ["0.1"]\n'
               '    evidence: null\n    ok: true\nlocal_edits: []\n')
        d = g.parse_yaml(doc)
        self.assertEqual(d["steps"][0], {"n": "0.1", "from": "F1", "requires": [], "why": "rule 1"})
        self.assertEqual(d["steps"][1], {"n": "0.2", "requires": ["0.1"], "evidence": None, "ok": True})
        self.assertEqual(d["spec"]["path"], "a.json")
        self.assertEqual(g.parse_yaml("a:\n- x\n- y\nb: 'it''s'\n"), {"a": ["x", "y"], "b": "it's"})

    def test_bom_and_document_start_are_accepted(self):
        self.assertEqual(g.parse_yaml("\ufeff---\na: 1\n"), {"a": 1})
        fm, body = g.front_matter("\ufeff---\nid: x\n---\nbody\n")
        self.assertEqual(fm, {"id": "x"})

    def test_a_long_chain_of_requires_does_not_overflow(self):
        graph = {str(i): [str(i + 1)] for i in range(5000)}
        graph["5000"] = []
        self.assertFalse(g._has_cycle(graph))
        graph["5000"] = ["0"]
        self.assertTrue(g._has_cycle(graph))

    def test_hash_inside_quotes_is_not_a_comment(self):
        self.assertEqual(g.parse_yaml('a: "x # y"\n'), {"a": "x # y"})


# --------------------------------------------------------------------- the command line

def run_cli(*args):
    p = subprocess.run([sys.executable, str(HERE / "esc_check.py"), *args], capture_output=True, text=True)
    return p.returncode, p.stdout


REAL_PLAN = [
    ("0.1", "F1", "foundation", []), ("0.2", "F2", "foundation", ["0.1"]), ("0.3", "F3", "foundation", ["0.2"]),
    ("1.1", "S-backup-restore-drill", "build", ["0.3"]), ("1.2", "L-storage-db", "build", ["1.1"]),
    ("1.3", "S-secure", "build", ["1.2"]), ("1.4", "S-rehearse-change", "build", ["1.3"]),
    ("3.1", "U1", "upkeep", ["1.4"]),
]


class CommandLine(unittest.TestCase):
    def test_prerequisites_export_schema_and_legacy(self):
        import esc_check
        schema = json.loads((REPO / "formats/stack-spec.schema.json").read_text(encoding="utf-8"))
        for checks in ([], [{"check": "prerequisites", "result": "unknown", "detail": "Synthetic recorded facts missing."}]):
            esc_check.errors.clear()
            esc_check.validate({"format_version": "0.2", **VALID_SPEC, "checks": checks}, schema, "spec", "fixture.json")
            self.assertEqual(esc_check.errors, [])
        esc_check.errors.clear()
        esc_check.validate({"format_version": "0.2", **VALID_SPEC, "checks": [{"check": "made-up-token", "result": "ok", "detail": "Synthetic"}]}, schema, "spec", "fixture.json")
        self.assertTrue(esc_check.errors)
        esc_check.errors.clear()

    def test_current_repo_passes(self):
        code, out = run_cli()
        self.assertEqual(code, 0, out[-600:])
        self.assertEqual(out.strip().splitlines()[-1], "PASS")
        n_files = len([f for f in (REPO / "guides/template/steps").rglob("*") if f.is_file()])
        self.assertIn(f'"guide_steps": {n_files}', out)
        self.assertIn("guide plans (none given with --plan)", out)
        # Only explicitly approved public examples belong in this distribution.
        allowed_specs = {"guides/examples/manual-trading-research/stack-spec.json",
                         "guides/examples/torrent-retrieval/stack-spec.json",
                         "guides/examples/openclaw-self-hosted/stack-spec.json",
                         "guides/examples/research-evidence-store/stack-spec.json",
                         "guides/examples/self-run-trading-research/stack-spec.json"}
        paths = list((REPO / "stacks").rglob("*.json"))
        paths.extend((REPO / "guides").rglob("stack-spec.json"))
        repo_specs = {p.relative_to(REPO).as_posix() for p in paths}
        self.assertEqual(repo_specs, allowed_specs)
        report = json.loads(out.rsplit("\nPASS", 1)[0])
        self.assertEqual(report["checked"]["stack_specs"], len(allowed_specs))

    def test_good_plan_passes_and_each_broken_plan_stops(self):
        version = (REPO / "guides/template/TEMPLATE_VERSION").read_text(encoding="utf-8").strip()
        with tempfile.TemporaryDirectory() as tmp:
            good = build_dir(Path(tmp) / "good", rows=REAL_PLAN, plan_kw=dict(version=version), spec_extra=VALID_SPEC,
                             checkpoints=checkpoints_text(REAL_PLAN).replace("Title ", "Step "))
            code, out = run_cli(str(REPO), "--plan", str(good))
            self.assertEqual(code, 0, out[-800:])
            self.assertIn('"guide_plans": 1', out)
            self.assertNotIn("none given with --plan", out)
            broken = [
                ("cycle", [REAL_PLAN[0][:3] + (["0.2"],)] + REAL_PLAN[1:], "dependency cycle"),
                ("missing U1", REAL_PLAN[:-1], "no U1 row"),
                (f"unknown step {CANARY}", REAL_PLAN[:4] + [("1.2", f"L-{CANARY.lower()}", "build", ["1.1"])] + REAL_PLAN[5:], "names no library step"),
                ("data step with no backup before it", REAL_PLAN[:3] + REAL_PLAN[4:], "backup"),
            ]
            for i, (name, rows, reason) in enumerate(broken):
                with self.subTest(name):
                    plan = build_dir(Path(tmp) / f"bad{i}", rows=rows, plan_kw=dict(version=version), spec_extra=VALID_SPEC,
                                     checkpoints=checkpoints_text(rows))
                    code, out = run_cli(str(REPO), "--plan", str(plan))
                    self.assertEqual(code, 1)
                    self.assertEqual(out.strip().splitlines()[-1], "STOP")
                    self.assertIn(reason, out)
                    self.assertNotIn(CANARY.lower(), out.lower())

    def test_spec_outside_stacks_is_format_checked(self):
        """T4: guides/**/stack-spec.json is read like a spec under stacks/. Made-up copy; a canary never shows."""
        with tempfile.TemporaryDirectory() as tmp:
            for d in ("formats", "catalog", "lenses", "assets", "guides"):
                shutil.copytree(REPO / d, Path(tmp) / d)
            spec = Path(tmp) / "guides" / "made-up" / "stack-spec.json"
            spec.parent.mkdir(parents=True)
            good = {"format_version": "0.2", "spec_id": "made-up", "catalog_ref": "abc1234", "created": "2026-01-01",
                    "choices": [], "checks": [], "gaps": []}
            spec.write_text(json.dumps(good), encoding="utf-8", newline="\n")
            code, out = run_cli(tmp)
            self.assertEqual(code, 0, out[-600:])
            broken = [("missing gaps", {k: v for k, v in good.items() if k != "gaps"}, "missing required 'gaps'"),
                      ("not a day", {**good, "created": CANARY}, "created"),
                      ("unknown lens", {**good, "lens": CANARY.lower()}, "names a lens that does not exist"),
                      ("lens that is not text", {**good, "lens": [CANARY]}, "lens"),
                      ("not an object", [CANARY], "a stack spec must be a JSON object")]
            for name, bad, reason in broken:
                with self.subTest(name):
                    spec.write_text(json.dumps(bad), encoding="utf-8", newline="\n")
                    code, out = run_cli(tmp)
                    self.assertEqual(code, 1)
                    self.assertEqual(out.strip().splitlines()[-1], "STOP")
                    self.assertIn(json.dumps(str(Path("guides/made-up/stack-spec.json")))[1:-1], out)  # the file, as printed in JSON
                    self.assertIn(reason, out)
                    self.assertNotIn(CANARY.lower(), out.lower())

    def test_spec_named_by_a_plan_is_format_checked(self):
        """The spec a --plan names sits in a build repo outside the ESC repo; a broken one stops, a good one passes."""
        baseline_code, baseline_out = run_cli(str(REPO))
        self.assertEqual(baseline_code, 0, baseline_out[-600:])
        baseline = json.loads(baseline_out.rsplit("\nPASS", 1)[0])
        expected_total = baseline["checked"]["stack_specs"] + 1
        version = (REPO / "guides/template/TEMPLATE_VERSION").read_text(encoding="utf-8").strip()
        with tempfile.TemporaryDirectory() as tmp:
            good = build_dir(Path(tmp) / "good", rows=REAL_PLAN, plan_kw=dict(version=version), spec_extra=VALID_SPEC,
                             checkpoints=checkpoints_text(REAL_PLAN).replace("Title ", "Step "))
            code, out = run_cli(str(REPO), "--plan", str(good))
            self.assertEqual(code, 0, out[-600:])
            report = json.loads(out.rsplit("\nPASS", 1)[0])
            self.assertEqual(report["checked"]["stack_specs"], expected_total)
            broken = {"format_version": "0.2", **{**VALID_SPEC, "created": CANARY}}
            broken_spec = json.dumps(broken).encode("utf-8")
            bad = build_dir(Path(tmp) / "bad", rows=REAL_PLAN, plan_kw=dict(version=version), spec_extra=VALID_SPEC,
                            checkpoints=checkpoints_text(REAL_PLAN).replace("Title ", "Step "), spec_after=broken_spec)
            # keep the hash in plan.yaml equal to the broken spec, so only the format check can stop it
            text = bad.read_text(encoding="utf-8")
            text = text.replace(hashlib.sha256(json.dumps({"format_version": "0.2", **VALID_SPEC}).encode("utf-8")).hexdigest(),
                                hashlib.sha256(broken_spec).hexdigest())
            bad.write_text(text, encoding="utf-8", newline="\n")
            code, out = run_cli(str(REPO), "--plan", str(bad))
            self.assertEqual(code, 1, out[-600:])
            self.assertEqual(out.strip().splitlines()[-1], "STOP")
            self.assertIn("stack-spec.json", out)
            self.assertIn("created", out)  # the schema message names the field, not the value
            report = json.loads(out.rsplit("\nSTOP", 1)[0])
            self.assertEqual(report["checked"]["stack_specs"], expected_total)
            self.assertTrue(any(
                Path(error["file"]).resolve() == (Path(tmp) / "bad" / "stack-spec.json").resolve()
                and "$.created" in error["problem"]
                for error in report["errors"]
            ), report["errors"])
            self.assertNotIn("hash differs", out)
            self.assertNotIn(CANARY.lower(), out.lower())

    def test_command_line_reads_parent_layers_from_layers_json(self):
        """A plan whose spec has an undecided row for hosting (a parent layer in formats/layers.json) passes."""
        version = (REPO / "guides/template/TEMPLATE_VERSION").read_text(encoding="utf-8").strip()
        parents = {x["parent"] for x in json.loads((REPO / "formats/layers.json").read_text(encoding="utf-8"))["layers"] if "parent" in x}
        self.assertIn("hosting", parents)
        extra = {**VALID_SPEC, "choices": VALID_SPEC["choices"] + [{"layer": "hosting", "status": "undecided"}]}
        with tempfile.TemporaryDirectory() as tmp:
            plan = build_dir(Path(tmp) / "p", rows=REAL_PLAN, plan_kw=dict(version=version), spec_extra=extra,
                             checkpoints=checkpoints_text(REAL_PLAN).replace("Title ", "Step "))
            code, out = run_cli(str(REPO), "--plan", str(plan))
        self.assertEqual(code, 0, out[-800:])

    def test_missing_template_folder_stops(self):
        with tempfile.TemporaryDirectory() as tmp:
            for d in ("formats", "catalog", "lenses", "assets"):
                shutil.copytree(REPO / d, Path(tmp) / d)
            code, out = run_cli(tmp)
        self.assertEqual(code, 1)
        self.assertIn("the guide template folder is missing", out)

    def test_plan_given_but_no_template_stops(self):
        with tempfile.TemporaryDirectory() as tmp:
            shutil.copytree(REPO / "formats", Path(tmp) / "formats")
            for d in ("catalog", "lenses", "assets"):
                shutil.copytree(REPO / d, Path(tmp) / d)
            plan = build_dir(Path(tmp) / "b", rows=REAL_PLAN, spec_extra=VALID_SPEC)
            code, out = run_cli(tmp, "--plan", str(plan))
        self.assertEqual(code, 1)
        self.assertIn("no guide template steps were read", out)



class EntryFacetTests(unittest.TestCase):
    """Made-up entries exercise the 0.2 schema and the semantic checker together."""

    def setUp(self):
        import esc_check
        self.ec = esc_check
        self.ec.errors.clear()
        self.schema = json.loads((REPO / "formats/entry.schema.json").read_text(encoding="utf-8"))
        self.entry = {
            "format_version": "0.1", "id": "example", "name": "Example", "kind": "service",
            "layers": ["alpha"], "does": "Made-up service.",
            "pieces": [{"piece": "app", "modes": [{"mode": "paid-hosted"}]}],
            "license": {"name": "unknown", "class": "unknown"}, "cost": {"model": "unknown"},
            "maturity": {"project_status": "unknown"},
            "evidence": {"grade": "unchecked", "sources": [{"url": "https://example.com",
                         "accessed": "2026-01-01 00:00 Pacific", "type": "lead"}]},
            "checked": "2026-01-01", "links": {"official": "https://example.com"}
        }

    def tearDown(self):
        self.ec.errors.clear()

    def verdict(self, extra=None, version="0.2"):
        e = dict(self.entry)
        if version is None:
            e.pop("format_version")
        else:
            e["format_version"] = version
        e.update(extra or {})
        self.ec.errors.clear()
        self.ec.validate(e, self.schema, "entry", "fixture.json")
        self.ec.check_entry_facets(e, "fixture.json")
        self.ec.check_dates(e, "fixture.json")
        return list(self.ec.errors)

    def test_legacy_and_optional_facets(self):
        for version in (None, "0.1", "0.2"):
            with self.subTest(version=version):
                self.assertEqual(self.verdict(version=version), [])
        for extra in ({"plan_required": "unknown"}, {"data_use": "Scope unknown."},
                      {"quota": {"unit": "calls", "scope": "Free"}}, {"retired": "2026-02-28"},
                      {"stale_after": "P30D"}):
            self.assertEqual(self.verdict(extra), [])
            for version in (None, "0.1"):
                self.assertTrue(self.verdict(extra, version))
        self.assertEqual(self.verdict(version="0.3"), [])
        self.assertEqual(self.verdict(version="0.4"), [])
        self.assertTrue(self.verdict(version="0.5"))
        self.assertTrue(self.verdict({"extra": True}))

    def test_04_source_and_relation_version_guard(self):
        rights = {op: {"status": "unknown"} for op in ("fetch", "retain", "extract", "embed", "export", "publish")}
        source = {"kind": "source", "status": "usable", "rights": rights, "rights_evidence": []}
        self.assertEqual(self.verdict(source, "0.4"), [])
        self.assertTrue(self.verdict(source, "0.3"))
        self.assertTrue(self.verdict({**source, "status": "blocked"}, "0.4"))
        self.assertTrue(self.verdict({**source, "rights": {**rights, "fetch": {"status": "maybe"}}}, "0.4"))
        self.assertEqual(self.verdict({"relations": {"runs_inside": ["host"]}}, "0.4"), [])
        self.assertTrue(self.verdict({"relations": {"runs_inside": ["host"]}}, "0.3"))
        self.assertEqual(self.verdict({"runtime": {"python": ">=3.10,<4"}}, "0.4"), [])

    def test_04_stack_shape_version_guard(self):
        schema = json.loads((REPO / "formats/stack-spec.schema.json").read_text(encoding="utf-8"))
        spec = {"format_version": "0.4", "spec_id": "example", "catalog_ref": "abc", "created": "2026-01-01",
                "choices": [], "checks": [], "gaps": [], "never_store": ["credentials"], "egress_allow": [],
                "custom_work": ["legacy", {"what": "new", "contracts": [{"path": "schema.json", "sha256": "a" * 64,
                    "version": "1", "kind": "json-schema"}]}]}
        self.ec.validate(spec, schema, "spec", "fixture.json")
        self.ec.check_stack(spec, "fixture.json", {}, set(), set(), set())
        self.assertEqual(self.ec.errors, [])
        self.ec.check_stack({**spec, "format_version": "0.3"}, "fixture.json", {}, set(), set(), set())
        self.assertTrue(self.ec.errors)

    FLOOR = {"min": "8.19.0", "reason": "A command the hook uses arrived in this version.", "check": "tool version",
             "source": {"url": "https://example.com/readme", "accessed": "2026-01-01 00:00 Pacific", "type": "official-repo"}}

    def test_floors_need_format_0_3_and_an_official_source(self):
        self.assertEqual(self.verdict({"floors": [self.FLOOR]}, version="0.3"), [])
        self.assertEqual(self.verdict({"floors": [{**self.FLOOR, "piece": "app"}]}, version="0.3"), [])
        self.assertEqual(self.verdict({"quota": {"unit": "calls", "scope": "Free"}}, version="0.3"), [])
        for version in (None, "0.1", "0.2"):
            self.assertTrue(self.verdict({"floors": [self.FLOOR]}, version=version))
        bad = [[], [{**self.FLOOR, "min": ""}], [{**self.FLOOR, "min": "v 8"}], [{k: v for k, v in self.FLOOR.items() if k != "check"}],
               [{**self.FLOOR, "piece": "other"}], [self.FLOOR, dict(self.FLOOR)],
               [{**self.FLOOR, "source": {**self.FLOOR["source"], "type": "prior-report"}}],
               [{**self.FLOOR, "source": {**self.FLOOR["source"], "accessed": "yesterday"}}],
               [{**self.FLOOR, "typo": CANARY}]]
        for floors in bad:
            with self.subTest(floors=json.dumps(floors)[:60]):
                errs = self.verdict({"floors": floors}, version="0.3")
                self.assertTrue(errs)
                self.assertNotIn(CANARY, json.dumps(errs))

    def test_floors_name_a_piece_when_there_are_several(self):
        two = [{"piece": "app", "modes": [{"mode": "paid-hosted"}]}, {"piece": "db", "modes": [{"mode": "paid-hosted"}]}]
        self.assertTrue(self.verdict({"pieces": two, "floors": [self.FLOOR]}, version="0.3"))
        self.assertEqual(self.verdict({"pieces": two, "floors": [{**self.FLOOR, "piece": "db"}]}, version="0.3"), [])

    def test_quota_shapes_and_distinct_scopes(self):
        row = {"unit": "calls", "scope": "Free", "amount": 0, "reset": "daily"}
        self.assertEqual(self.verdict({"quota": row}), [])
        self.assertEqual(self.verdict({"quota": [row, {**row, "scope": "Paid", "amount": 1.5},
                                                {**row, "reset": "monthly"}]}), [])
        self.assertEqual(self.verdict({"quota": {"unit": "calls", "scope": "Free"}}), [])
        self.assertTrue(self.verdict({"quota": [row, {**row, "amount": 1}]}))

    def test_bad_quota_values(self):
        row = {"unit": "calls", "scope": "Free"}
        bad = [[], None, "calls", {"unit": "calls"}, {"scope": "Free"}, {**row, "scope": " "},
               {**row, "unit": ""}, {**row, "typo": CANARY}, [row, []],
               *[{**row, "amount": x} for x in (-1, True, "1", float("nan"), float("inf"))]]
        for v in bad:
            with self.subTest(value_type=type(v).__name__):
                problems = self.verdict({"quota": v})
                self.assertTrue(problems)
                self.assertNotIn(CANARY, json.dumps(problems))

    def test_date_duration_and_data_use_shapes(self):
        for value in ("P7D", "P30D", "PT6H"):
            self.assertEqual(self.verdict({"stale_after": value}), [])
        for value in ("P0D", "P1M", "PT0H", "", 7):
            self.assertTrue(self.verdict({"stale_after": value}))
        for value in ("2026-02-30", "2026-13-01", "2026-1-1", "", True):
            self.assertTrue(self.verdict({"retired": value}))
        for extra in ({"data_use": ""}, {"data_use": 1}, {"plan_required": 1},
                      {"plan_required": CANARY}):
            self.assertTrue(self.verdict(extra))

    def test_trading_safety_facts(self):
        good = {"acts_on_accounts": True, "deterministic": False, "llm_role": "research"}
        self.assertEqual(self.verdict(good, version="0.3"), [])
        for version in (None, "0.1", "0.2"):
            self.assertTrue(self.verdict({"llm_role": "none"}, version=version))
        for extra in ({"acts_on_accounts": "yes"}, {"deterministic": 1}, {"llm_role": "opt"}, {"llm_role": CANARY}):
            with self.subTest(extra=str(extra)[:30]):
                errs = self.verdict(extra, version="0.3")
                self.assertTrue(errs)
                self.assertNotIn(CANARY, json.dumps(errs))

    def test_acts_on_accounts_needs_approval_tier_c(self):
        entries = {"example": {**self.entry, "format_version": "0.3", "acts_on_accounts": True}}
        def check(tier):
            choice = {"layer": "alpha", "entry": "example", "status": "chosen",
                      "piece_modes": [{"piece": "app", "mode": "paid-hosted"}]}
            if tier:
                choice["approval_tier"] = tier
            self.ec.errors.clear()
            self.ec.check_stack({"format_version": "0.2", "choices": [choice]}, "fixture.json", entries, {"alpha"}, {"paid-hosted"}, set())
            return [x["problem"] for x in self.ec.errors]
        self.assertEqual(check("C"), [])
        self.assertEqual(check(None), [])
        for tier in ("A", "B"):
            self.assertIn("a choice whose entry can act on accounts needs approval_tier C", check(tier))
        entries["example"]["acts_on_accounts"] = False
        self.assertEqual(check("A"), [])

    def test_feed_and_asset_classes(self):
        good = {"asset_classes": ["equities", "fx"], "feed": {"granularity": ["eod", "1-min"], "live": "Delayed", "delisted": True}}
        self.assertEqual(self.verdict(good, version="0.3"), [])
        self.assertTrue(self.verdict(good, version="0.2"))
        for extra in ({"asset_classes": []}, {"asset_classes": ["FX"]}, {"asset_classes": ["fx", "fx"]},
                      {"feed": {}}, {"feed": {"granularity": ["EOD"]}}, {"feed": {"granularity": ["eod"], "delisted": "yes"}},
                      {"feed": {"granularity": ["eod"], "typo": CANARY}}):
            with self.subTest(extra=str(extra)[:40]):
                errs = self.verdict(extra, version="0.3")
                self.assertTrue(errs)
                self.assertNotIn(CANARY, json.dumps(errs))

    def test_asset_classes_covered_check(self):
        layers = [{"id": "trading"}, {"id": "alpha", "parent": "trading"}, {"id": "beta"}]
        base = {**self.entry, "format_version": "0.3", "layers": ["alpha"]}
        def check(entry_classes, spec_classes, result, version="0.3", layer="alpha"):
            e = dict(base)
            if entry_classes is not None:
                e["asset_classes"] = entry_classes
            spec = {"format_version": version, "asset_classes": spec_classes,
                    "checks": [{"check": "asset-classes-covered", "result": result, "detail": "made up"}] if result else [],
                    "choices": [{"layer": layer, "entry": "example", "status": "chosen",
                                 "piece_modes": [{"piece": "app", "mode": "paid-hosted"}]}]}
            self.ec.errors.clear()
            self.ec.check_stack(spec, "fixture.json", {"example": e}, {"alpha", "beta", "trading"}, {"paid-hosted"}, set(), layers)
            return [x["problem"] for x in self.ec.errors]
        self.assertEqual(check(["fx", "crypto"], ["fx"], "ok"), [])
        self.assertEqual(check(["crypto"], ["fx"], "fail"), [])
        self.assertEqual(check(None, ["fx"], "unknown"), [])
        self.assertEqual(check(["crypto"], ["fx"], "unknown", layer="beta"), [])
        self.assertIn("asset-classes-covered result does not match the chosen trading entries", check(["crypto"], ["fx"], "ok"))
        self.assertIn("a spec with asset_classes needs exactly one asset-classes-covered check", check(["fx"], ["fx"], None))
        self.assertIn("uses a format 0.3 field or value but format_version is not 0.3", check(["fx"], ["fx"], "ok", version="0.2"))

    def test_retired_stack_references(self):
        e = {**self.entry, "format_version": "0.2", "retired": "2026-02-28"}
        entries = {"example": e}
        def check(spec):
            self.ec.errors.clear()
            self.ec.check_stack(spec, "fixture.json", entries, {"alpha"}, {"paid-hosted"}, set())
            return [x["problem"] for x in self.ec.errors]
        for version in ("0.1", "0.2"):
            choice = {"layer": "alpha", "entry": "example",
                      "piece_modes": [{"piece": "app", "mode": "paid-hosted"}]}
            for status in ("chosen", "undecided"):
                self.assertIn(status + " choice names a retired entry",
                              check({"format_version": version, "choices": [{**choice, "status": status}]}))
            self.assertEqual(check({"format_version": version, "choices": [{"layer": "alpha",
                             "entry": "example", "status": "skipped"}]}), [])
        spec = {"format_version": "0.2", "instances": [{"id": "one", "entry": "example",
                "piece": "app", "mode": "paid-hosted"}], "choices": [{"layer": "alpha",
                "entry": "example", "status": "chosen", "piece_modes": [{"piece": "app",
                "mode": "paid-hosted", "instance": "one"}]}]}
        self.assertIn("instance names a retired entry", check(spec))
        entries["example"] = self.entry
        self.assertEqual(check(spec), [])


class Fitness04Tests(unittest.TestCase):
    def assess(self, entries, choices, **extra):
        import esc_check as e
        spec = {"format_version": "0.4", "spec_id": "one", "choices": choices, **extra}
        rows, gaps = e.fitness_04(spec, entries, self.metadata, self.peers)
        return {r["check"]: r["result"] for r in rows}, gaps

    def setUp(self):
        self.metadata = {"domains": [{"id": "trading", "required_layers": ["trading-rules", "trading-backtest"]}],
                         "flow": [{"from": "trading-rules", "to": "trading-backtest", "direction": "outbound"}]}
        self.peers = {}

    def chosen(self, entry, layer="trading-backtest", **extra):
        return {"entry": entry, "layer": layer, "status": "chosen", **extra}

    def test_host_alternatives_and_skipped_host(self):
        entries = {"component": {"relations": {"runs_inside": ["a", "b"]}}, "a": {}, "b": {}}
        c = self.chosen("component")
        for choices, expected in (([c], "fail"), ([c, self.chosen("b")], "ok"),
                                  ([c, {**self.chosen("a"), "status": "skipped"}], "fail")):
            self.assertEqual(self.assess(entries, choices)[0]["component-without-host"], expected)

    def test_engines_agents_and_flow(self):
        entries = {"a": {"deterministic": True, "asset_classes": ["equity", "fx"], "llm_role": "core"},
                   "b": {"deterministic": True, "asset_classes": ["fx", "equity"]}, "r": {}}
        choices = [self.chosen("a"), self.chosen("b")]
        results, _ = self.assess(entries, choices, domain="trading")
        for name in ("two-engines", "agent-without-rules-gate", "flow-incomplete"):
            self.assertEqual(results[name], "warn")
        results, _ = self.assess(entries, [self.chosen("a"), self.chosen("r", "trading-rules")], domain="trading")
        for name in ("two-engines", "agent-without-rules-gate", "flow-incomplete"):
            self.assertEqual(results[name], "ok")
        self.assertEqual(self.assess(entries, choices)[0]["flow-incomplete"], "unknown")
        entries["b"].pop("asset_classes")
        self.assertEqual(self.assess(entries, choices)[0]["two-engines"], "unknown")

    def test_rights_explicit_operations(self):
        entries = {"src": {"kind": "source", "status": "usable", "rights": {"fetch": {"status": "allowed"}, "retain": {"status": "disallowed"}}}}
        for ops, want, gaps in ((["fetch"], "ok", set()), (["retain"], "fail", set()),
                                (["embed"], "unknown", {"src"}), (None, "unknown", {"src"})):
            c = self.chosen("src", "source-capture", **({"source_operations": ops} if ops else {}))
            r, g = self.assess(entries, [c]); self.assertEqual((r["rights-cover-use"], g), (want, gaps))
        entries["src"]["status"] = "blocked"
        self.assertEqual(self.assess(entries, [self.chosen("src", source_operations=["fetch"])])[0]["rights-cover-use"], "fail")

    def test_peer_contract_requires_reciprocal_exact_version(self):
        link = {"to_spec": "two", "dataset": "d", "contract_ref": "c", "version": "1", "direction": "export"}
        self.assertEqual(self.assess({}, [], links=[link])[0]["link-contract-match"], "unknown")
        peer = {"links": [{**link, "to_spec": "one", "direction": "import"}]}
        self.peers["two"] = [peer]
        self.assertEqual(self.assess({}, [], links=[link])[0]["link-contract-match"], "unknown")
        contract = {"path": "c", "version": "1", "kind": "json-schema", "sha256": "a" * 64}
        own = [{"contracts": [dict(contract)]}]
        peer["custom_work"] = [{"contracts": [dict(contract)]}]
        self.assertEqual(self.assess({}, [], links=[link], custom_work=own)[0]["link-contract-match"], "ok")
        peer["custom_work"][0]["contracts"][0]["sha256"] = "b" * 64
        self.assertEqual(self.assess({}, [], links=[link], custom_work=own)[0]["link-contract-match"], "fail")
        peer["links"][0]["version"] = "2"
        self.assertEqual(self.assess({}, [], links=[link], custom_work=own)[0]["link-contract-match"], "fail")

    def test_runtime_intersection_or_explicit_unrun(self):
        entries = {"a": {"runtime": {"python": ">=3.10,<3.12"}}, "b": {"runtime": {"python": ">=3.12"}}}
        result = self.assess(entries, [self.chosen("a"), self.chosen("b")])[0]["runtime-range-overlap"]
        try:
            from packaging.specifiers import SpecifierSet
            from packaging.version import Version
            from packaging import __version__
            available = Version(__version__) >= Version("26.3") and hasattr(SpecifierSet, "is_unsatisfiable")
        except ImportError:
            available = False
        if not available:
            self.assertEqual(result, "unknown")
            self.skipTest("UNRUN: packaging >=26.3 unavailable; unknown path verified")
        self.assertEqual(result, "fail")
        entries["b"]["runtime"]["python"] = ">=3.11"
        self.assertEqual(self.assess(entries, [self.chosen("a"), self.chosen("b")])[0]["runtime-range-overlap"], "ok")

    def test_legacy_unchanged_and_unknown_rights_gap(self):
        import esc_check as e
        for v in ("0.1", "0.2", "0.3"):
            self.assertEqual(e.fitness_04({"format_version": v}, {}, self.metadata, {}), ([], set()))
        spec = {"format_version": "0.4", "choices": [self.chosen("src")]}
        entries = {"src": {"kind": "source", "status": "usable"}}
        e.errors.clear()
        e.check_fitness_04(spec, "synthetic", entries)
        self.assertTrue(any("rights-unknown" in x["problem"] for x in e.errors))
        e.errors.clear()
        spec["gaps"] = [{"kind": "rights-unknown", "between": ["src"]}]
        e.check_fitness_04(spec, "synthetic", entries)
        self.assertEqual(e.errors, [])

    def test_lists_and_declared_results(self):
        import esc_check as e
        spec = {"format_version": "0.4", "choices": [], "egress_allow": ["example.org", "EXAMPLE.ORG"],
                "policy_enforcement": {"never_store": {"enforced_by": "written-only"}},
                "checks": [{"check": "runtime-range-overlap", "result": "ok"}]}
        e.errors.clear(); e.check_fitness_04(spec, "synthetic", {})
        self.assertEqual(len(e.errors), 3); e.errors.clear()

    def test_plan_gates_and_tracking(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); (root / "tracking").mkdir()
            spec = {"format_version": "0.4", "environments": [{"role": "rehearse"}, {"role": "live"}],
                    "choices": [self.chosen("candidate", admit_when={"baseline": "base"})]}
            rows = [{"from": "L-alpha", "phase": "build", "entries": ["base"]},
                    {"from": "D-decide-layer", "phase": "build", "entries": ["candidate"]}, {"from": "M0"}, {"from": "M1"}]
            def check(s, r):
                bad, notes = [], []
                g._format04_plan_problems(s, r, root / "guide" / "plan.yaml", bad.append, notes)
                return bad
            self.assertEqual(check(spec, rows), [])
            self.assertTrue(check(spec, rows[:-2] + [{"from": "M1"}]))
            self.assertTrue(check(spec, rows[:2] + [{"from": "M0"}] + rows[2:]))
            self.assertTrue(check(spec, [rows[1], rows[0], *rows[2:]]))
            self.assertTrue(check({**spec, "environments": [{"role": "live"}]}, rows))
            self.assertEqual(check({**spec, "format_version": "0.3"}, rows[:-2]), [])
            (root / "tracking" / "GAPS.md").write_text("| Status | Fixed by | Verified by | Review by |\n|---|---|---|---|\n| Verified | A | a | |\n")
            self.assertTrue(any("fixer" in x for x in check(spec, rows)))


    def test_tracking_exact_links_and_restore(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); tracking = root / "tracking"; tracking.mkdir()
            (tracking / "DECISIONS.md").write_text("| Decision ID | Status |\n|---|---|\n| d1 | Decided |\n")
            header = "| Gap ID | Kind | Status | Fixed by | Verified by | Review by | Linked gap | Decision ref | Evidence |\n|---|---|---|---|---|---|---|---|---|\n"
            good = "| g1 | Question | Accepted | | | 2026-12-12 | | d1 | |\n| g2 | Question | Reopened | | | | g1 | | |\n| g3 | Unenforced rule | Open | | | | | | |\n"
            (tracking / "GAPS.md").write_text(header + good)
            (root / "AGENTS.md").write_text("| enforced_by | Gap ref |\n|---|---|\n| written-only | g3 |\n")
            (tracking / "TEST-LOG.md").write_text("| Step | Result | Command or test | Evidence ref |\n|---|---|---|---|\n| 1.1 | pass | restore | t1 |\n")
            restore_header = "| Snapshot ref | last_restore_test.date | last_restore_test.by | last_restore_test.result | TEST-LOG evidence ref |\n|---|---|---|---|---|\n"
            (tracking / "DATA-MAP.md").write_text(restore_header + "| snap | 2026-12-12 | reviewer | pass | t1 |\n")
            def check():
                bad, notes = [], []
                g._format04_tracking(root, bad.append, notes)
                return bad
            self.assertEqual(check(), [])
            (tracking / "GAPS.md").write_text(header + good.replace("| d1 |", "| missing |"))
            self.assertTrue(any("decision reference" in x for x in check()))
            (tracking / "GAPS.md").write_text(header + good.replace("| g1 | | |", "| g2 | | |"))
            self.assertTrue(any("predecessor" in x for x in check()))
            (tracking / "GAPS.md").write_text(header + good)
            (root / "AGENTS.md").write_text("| enforced_by | Gap ref |\n|---|---|\n| written-only | missing |\n")
            self.assertTrue(any("unenforced-rule" in x for x in check()))
            (tracking / "DATA-MAP.md").write_text(restore_header + "| snap | 2026-12-12 | reviewer | pass | missing |\n")
            self.assertTrue(any("restore pass" in x for x in check()))

    def test_real_contract_examples(self):
        import esc_check as e
        root = REPO / "spec/examples/contract-link"
        self.assertTrue(root.is_dir(), "standalone examples must be present")
        specs = [json.loads(p.read_text()) for p in sorted(root.glob("*.stack-spec.json"))]
        self.assertEqual(len(specs), 2)
        peers = {s["spec_id"]: [s] for s in specs}
        schema = json.loads((REPO / "formats/stack-spec.schema.json").read_text())
        for s in specs:
            e.errors.clear(); e.validate(s, schema, "spec", "synthetic")
            self.assertEqual(e.errors, [])
            for item in s["custom_work"]:
                for c in item["contracts"]:
                    self.assertEqual(hashlib.sha256((root / c["path"]).read_bytes()).hexdigest(), c["sha256"])
            self.assertEqual({r["check"]:r["result"] for r in e.fitness_04(s, {}, {}, peers)[0]}["link-contract-match"], "ok")
        e.errors.clear()


class ViewerTemplateList(unittest.TestCase):
    """guides/examples/index.json feeds the viewer's Templates tab."""

    def setUp(self):
        sys.path.insert(0, str(REPO / "viewer"))
        self.addCleanup(sys.path.remove, str(REPO / "viewer"))
        import catalog_data
        self.cd = catalog_data
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        shutil.copytree(REPO / "guides/examples", self.tmp / "guides/examples")
        self.index = self.tmp / "guides/examples/index.json"

    def edit(self, change):
        d = json.loads(self.index.read_text(encoding="utf-8"))
        change(d["templates"])
        self.index.write_text(json.dumps(d), encoding="utf-8")
        return self.cd.template_data(self.tmp)

    def test_repo_list_is_valid_and_complete(self):
        t = self.cd.template_data(REPO)
        self.assertTrue(t["available"])
        folders = {p.parent.name for p in (REPO / "guides/examples").glob("*/stack-spec.json")}
        self.assertEqual({x["id"] for x in t["items"]}, folders)

    def test_bad_rows_hide_the_whole_list(self):
        none = {"available": False, "items": []}
        changes = {
            "folder without a row": lambda ts: ts.pop(),
            "duplicate row": lambda ts: ts.append(dict(ts[0])),
            "missing guide": lambda ts: ts[0].update(guide="absent.md"),
            "path leaves the folder": lambda ts: ts[0].update(guide="../index.json"),
            "id leaves the folder": lambda ts: ts[0].update(id="../examples"),
            "untested part not stated": lambda ts: ts[0].update(not_tested=" "),
            "unknown field": lambda ts: ts[0].update(extra="x"),
        }
        original = self.index.read_bytes()
        for name, change in changes.items():
            with self.subTest(name):
                self.index.write_bytes(original)
                self.assertEqual(self.edit(change), none)

    def test_missing_list_is_unavailable(self):
        self.index.unlink()
        self.assertEqual(self.cd.template_data(self.tmp), {"available": False, "items": []})


if __name__ == "__main__":
    unittest.main(verbosity=1)
