"""Guide template and plan checks for ESC (read-only). Standard library only, Python 3.10+.

Used by checks/esc_check.py. Two parts:

* check_template(root, layer_ids): the library in guides/template (steps, selection rules,
  build-repo variables).
* check_plan(plan_path, lib, template_version): one generated guide/plan.yaml, its spec hash
  and its tracking/checkpoints.yaml. When the build repo holds the stack spec, the plan is also
  checked against the spec's choices, gaps and assets (selection-rules.md, rules 3 and 5 to 9).

Messages name the problem and the file, never a value from the file (names from the fixed
format are fine). A small YAML subset reader is included because PyYAML is not assumed;
anything outside that subset is reported as unreadable, not guessed.
"""
import hashlib
import json
import re
from pathlib import Path


class YamlError(Exception):
    """Messages carry a line number and a fixed phrase only, never file text."""


# ---------------------------------------------------------------- small YAML subset reader

KEY = re.compile(r"^([A-Za-z0-9_][A-Za-z0-9_.\-]*):(?:\s+|$)")


def _strip_comment(line):
    quote = None
    esc = False
    for i, ch in enumerate(line):
        if quote:
            if esc:
                esc = False
            elif ch == "\\" and quote == '"':
                esc = True
            elif ch == quote:
                quote = None
        elif ch in "\"'":
            quote = ch
        elif ch == "#" and (i == 0 or line[i - 1] in " \t"):
            return line[:i]
    return line


def _rows(text):
    rows = []
    for n, raw in enumerate(text.splitlines(), 1):
        lead = raw[: len(raw) - len(raw.lstrip(" \t"))]
        s = _strip_comment(raw).rstrip()
        if not s.strip():
            continue
        if "\t" in lead:
            raise YamlError(f"line {n}: tab in indentation")
        rows.append((n, len(s) - len(s.lstrip(" ")), s.strip()))
    return rows


def _plain(tok, n):
    if tok in ("", "~", "null", "Null", "NULL"):
        return None
    if tok in ("true", "True", "TRUE"):
        return True
    if tok in ("false", "False", "FALSE"):
        return False
    if re.fullmatch(r"-?\d+", tok):
        return int(tok)
    if re.fullmatch(r"-?\d+\.\d+", tok):
        return float(tok)
    if tok[0] in "&*|>!%@`":
        raise YamlError(f"line {n}: unsupported YAML (anchor, tag or block scalar)")
    return tok


def _quoted(s, pos, n):
    """Return (string, next position) for a quoted scalar starting at s[pos]."""
    q = s[pos]
    i = pos + 1
    if q == '"':
        while i < len(s):
            if s[i] == "\\":
                i += 2
                continue
            if s[i] == '"':
                break
            i += 1
        else:
            raise YamlError(f"line {n}: unclosed quote")
        try:
            return json.loads(s[pos:i + 1]), i + 1
        except ValueError:
            raise YamlError(f"line {n}: unreadable quoted text") from None
    out = []
    while i < len(s):
        if s[i] == "'":
            if s[i + 1:i + 2] == "'":
                out.append("'")
                i += 2
                continue
            return "".join(out), i + 1
        out.append(s[i])
        i += 1
    raise YamlError(f"line {n}: unclosed quote")


def _ws(s, pos):
    while pos < len(s) and s[pos] in " \t":
        pos += 1
    return pos


def _flow(s, pos, n):
    pos = _ws(s, pos)
    if pos >= len(s):
        raise YamlError(f"line {n}: value missing")
    ch = s[pos]
    if ch == "[":
        out = []
        pos += 1
        while True:
            pos = _ws(s, pos)
            if pos >= len(s):
                raise YamlError(f"line {n}: list not closed")
            if s[pos] == "]":
                return out, pos + 1
            item, pos = _flow(s, pos, n)
            out.append(item)
            pos = _ws(s, pos)
            if s[pos:pos + 1] == ",":
                pos += 1
            elif s[pos:pos + 1] != "]":
                raise YamlError(f"line {n}: list not closed")
    if ch == "{":
        out = {}
        pos += 1
        while True:
            pos = _ws(s, pos)
            if pos >= len(s):
                raise YamlError(f"line {n}: mapping not closed")
            if s[pos] == "}":
                return out, pos + 1
            if s[pos] in "\"'":
                key, pos = _quoted(s, pos, n)
            else:
                m = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_.\-]*").match(s, pos)
                if not m:
                    raise YamlError(f"line {n}: key expected")
                key, pos = m.group(0), m.end()
            pos = _ws(s, pos)
            if s[pos:pos + 1] != ":":
                raise YamlError(f"line {n}: colon expected")
            if key in out:
                raise YamlError(f"line {n}: duplicate key")
            val, pos = _flow(s, pos + 1, n)
            out[key] = val
            pos = _ws(s, pos)
            if s[pos:pos + 1] == ",":
                pos += 1
            elif s[pos:pos + 1] != "}":
                raise YamlError(f"line {n}: mapping not closed")
    if ch in "\"'":
        return _quoted(s, pos, n)
    m = re.compile(r"[^,\]}]*").match(s, pos)
    return _plain(m.group(0).strip(), n), m.end()


def _scalar(s, n):
    if s[0] in "[{":
        val, pos = _flow(s, 0, n)
        if s[pos:].strip():
            raise YamlError(f"line {n}: text after a flow value")
        return val
    if s[0] in "\"'":
        val, pos = _quoted(s, 0, n)
        if s[pos:].strip():
            raise YamlError(f"line {n}: text after a quoted value")
        return val
    return _plain(s, n)


def _is_seq(s):
    return s == "-" or s.startswith("- ")


def _block(rows, i, indent):
    return _seq(rows, i, indent) if _is_seq(rows[i][2]) else _map(rows, i, indent)


def _nested(rows, i, indent):
    """Value of an empty `key:` or `-` at rows[i]: a deeper block, or null."""
    if i + 1 < len(rows) and rows[i + 1][1] > indent:
        return _block(rows, i + 1, rows[i + 1][1])
    return None, i + 1


def _seq(rows, i, indent):
    out = []
    while i < len(rows) and rows[i][1] == indent and _is_seq(rows[i][2]):
        n, _, s = rows[i]
        rest = s[1:].strip()
        if rest == "":
            val, i = _nested(rows, i, indent)
        elif KEY.match(rest):
            off = len(s) - len(s[1:].lstrip())
            rows[i] = (n, indent + off, rest)
            val, i = _map(rows, i, indent + off)
        else:
            val = _scalar(rest, n)
            i += 1
        out.append(val)
    if i < len(rows) and rows[i][1] > indent:
        raise YamlError(f"line {rows[i][0]}: unexpected indentation")
    return out, i


def _map(rows, i, indent):
    out = {}
    while i < len(rows) and rows[i][1] == indent and not _is_seq(rows[i][2]):
        n, _, s = rows[i]
        m = KEY.match(s)
        if not m:
            raise YamlError(f"line {n}: key: value expected")
        key, rest = m.group(1), s[m.end():].strip()
        if key in out:
            raise YamlError(f"line {n}: duplicate key")
        if rest == "":
            if i + 1 < len(rows) and rows[i + 1][1] == indent and _is_seq(rows[i + 1][2]):
                val, i = _seq(rows, i + 1, indent)
            else:
                val, i = _nested(rows, i, indent)
        else:
            val = _scalar(rest, n)
            i += 1
        out[key] = val
    if i < len(rows) and rows[i][1] > indent:
        raise YamlError(f"line {rows[i][0]}: unexpected indentation")
    return out, i


def parse_yaml(text):
    text = text.lstrip("\ufeff")
    if text.startswith("---\n") or text.startswith("---\r\n"):
        text = text.split("\n", 1)[1]
    rows = _rows(text)
    if not rows:
        return None
    val, i = _block(rows, 0, rows[0][1])
    if i != len(rows):
        raise YamlError(f"line {rows[i][0]}: unexpected content")
    return val


def front_matter(text):
    """Return (front matter dict, body). Raises YamlError."""
    text = text.lstrip("\ufeff").replace("\r\n", "\n")
    if not text.startswith("---\n"):
        raise YamlError("no front matter at the top")
    end = text.find("\n---", 3)
    while end != -1 and text[end + 4:end + 5] not in ("", "\n"):
        end = text.find("\n---", end + 1)
    if end == -1:
        raise YamlError("front matter is not closed")
    fm = parse_yaml(text[4:end])
    if not isinstance(fm, dict):
        raise YamlError("front matter is not a mapping")
    return fm, text[end + 4:]


# ------------------------------------------------------------------------- template checks

LIB_ID = re.compile(r"^(?:F[1-3]|M[0-3]|U1|[SDGCE]-[a-z0-9]+(?:-[a-z0-9]+)*|L-[a-z0-9]+(?:-[a-z0-9]+)*)$")
FOLDER = {"F": "foundation", "M": "move", "U": "upkeep", "S": "safety",
          "D": "common", "G": "common", "C": "common", "E": "common", "L": "layers"}
PHASES = ("foundation", "build", "move", "live", "upkeep")
PHASE_NUMBER = {"foundation": 0, "build": 1, "move": 2, "live": 2, "upkeep": 3}
KINDS = ("core", "optional", "later")
STEP_KEYS = ("id", "title", "phase", "kind", "layers", "entries", "decisions", "requires",
             "adds_data", "assets", "tier_max", "level", "template", "basis")
SECTIONS = ("Goal", "Before you start", "Decisions", "Steps", "Checkpoint", "Undo",
            "Common problems", "Stop and ask", "Records", "Assets", "Status")
TIER_RANK = {"A": 1, "B": 2, "C": 3}
VAR = re.compile(r"\{\{(.*?)\}\}", re.S)
FLAT = re.compile(r"^[a-z][a-z0-9_]*$")
DOTTED = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)+$")


def _is_strs(x):
    return isinstance(x, list) and all(isinstance(i, str) for i in x)


def _headings(body):
    out, fenced = [], False
    for line in body.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
        elif not fenced and line.startswith("## "):
            out.append(line[3:].strip())
    return out


def _steps_section(body):
    out, on, fenced = [], False, False
    for line in body.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
        if not fenced and line.startswith("## "):
            on = line[3:].strip() == "Steps"
            continue
        if on:
            out.append(line)
    return "\n".join(out)


SUB_LINE = re.compile(r"^(\s*)(Example|Expect|Gate):(.*)$")
NUMBERED = re.compile(r"^\d+\. ")


def _sub_line_problems(steps_text, bad, library=False):
    """Example, Expect and Gate sub-lines and floor check lines in a Steps section (step-format.md 2a)."""
    under_item, fenced = False, False
    for line in steps_text.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if fenced:
            continue
        if NUMBERED.match(line):
            under_item = True
            if "**Floor check**" in line and set(re.findall(r"\(([ABC])\)", line)) != {"A"}:
                bad("a floor check line must be tagged (A) only")
            continue
        m = SUB_LINE.match(line)
        if not m:
            if line.strip() and not line.startswith(" "):
                under_item = False
            continue
        indent, kind, text = m.groups()
        if indent != "   " or not under_item:
            bad(f"a {kind} sub-line is not indented three spaces under a numbered line")
        if not text.strip():
            bad(f"a {kind} sub-line is empty")
        if kind == "Example":
            if "Confirmed" not in text and "Check" not in text:
                bad("an Example sub-line is not marked Confirmed [source] or Check")
            if library and "{{" not in text:
                bad("an Example sub-line in a library step must use fill-ins, not a real command")


def _step_problems(sf, fm, body, bad, layer_ids, tver, raw=""):
    """Checks on one library step file. `bad(msg)` records a problem against that file."""
    for k in STEP_KEYS:
        if k not in fm:
            bad(f"front matter is missing '{k}'")
    for k in fm:
        if k not in STEP_KEYS:
            bad("front matter has a key that step-format.md does not list")
    sid = fm.get("id")
    if not (isinstance(sid, str) and LIB_ID.match(sid)):
        bad("id is not a library id (step-format.md section 5)")
    else:
        if sf.parent.name != FOLDER[sid[0]]:
            bad("step file is not in the folder for its id prefix")
        if not (sf.stem == sid or sf.stem.startswith(sid + "-")):
            bad("file name does not start with the step id")
    if not isinstance(fm.get("title"), str) or not fm.get("title", "").strip():
        bad("title must be non-empty text")
    if fm.get("phase") not in PHASES:
        bad("phase is not one of the allowed values")
    if fm.get("kind") not in KINDS:
        bad("kind is not one of the allowed values")
    for k in ("layers", "entries", "decisions", "requires"):
        if k in fm and not _is_strs(fm[k]):
            bad(f"{k} must be a list of text values")
    for k in ("layers", "decisions"):
        if _is_strs(fm.get(k)):
            for v in fm[k]:
                if "{{" not in v and v not in layer_ids:
                    bad(f"{k} names a layer that formats/layers.json does not have")
    if "adds_data" in fm and not isinstance(fm["adds_data"], bool):
        bad("adds_data must be true or false")
    if "assets" in fm:
        if not isinstance(fm["assets"], list) or any(
                not isinstance(a, dict) or set(a) != {"asset", "gate"} for a in fm["assets"]):
            bad("assets must be a list of {asset, gate}")
    lv = fm.get("level")
    if "level" in fm:
        if not (isinstance(lv, dict) and set(lv) == {"recommended", "highest"}
                and all(type(lv[k]) is int and 1 <= lv[k] <= 4 for k in lv)):
            bad("level must be {recommended, highest}, each a whole number from 1 to 4")
        elif lv["recommended"] > lv["highest"]:
            bad("level.recommended is above level.highest")
    tp = fm.get("template")
    if "template" in fm:
        if not (isinstance(tp, dict) and set(tp) == {"id", "version"}):
            bad("template must be {id, version}")
        else:
            if tp["id"] != sid:
                bad("template.id differs from id")
            if tver and tp["version"] != tver:
                bad("template.version differs from TEMPLATE_VERSION")
    if "basis" in fm and (not isinstance(fm["basis"], str) or not fm["basis"].strip()):
        bad("basis must be non-empty text")
    tier = fm["tier_max"] if isinstance(fm.get("tier_max"), str) and fm["tier_max"] in TIER_RANK else None
    if "tier_max" in fm and tier is None:
        bad("tier_max must be A, B or C")

    heads = _headings(body)
    if tuple(heads) != SECTIONS:
        for s in SECTIONS:
            if s not in heads:
                bad(f"section '{s}' is missing")
        if all(s in heads for s in SECTIONS):
            bad("sections are not in the fixed order, or one is repeated or added")
        elif len(heads) > len(set(heads)):
            bad("a section is repeated")
    tags = re.findall(r"\(([ABC])\)", _steps_section(body))
    if not tags:
        bad("Steps has no line tagged (A), (B) or (C)")
    elif tier and max(tags, key=TIER_RANK.get) != tier:
        bad("tier_max is not the highest tier tag in Steps")
    _sub_line_problems(_steps_section(body), bad, library=True)
    for m in VAR.finditer(raw or body):
        name = m.group(1).strip()
        if FLAT.match(name):
            bad("a library step holds a build variable (flat name); library steps hold fill-ins only")
        elif not DOTTED.match(name):
            bad("a {{ }} in a library step is not a fill-in name")


def check_template(root, layer_ids):
    """Return (problems, library, step count). problems: [(path relative to root, message)]."""
    root = Path(root)
    t = root / "guides" / "template"
    problems = []

    def rel(p):
        return str(p.relative_to(root)).replace("\\", "/")

    def add(p, msg):
        problems.append((rel(p), msg))

    tver = None
    vf = t / "TEMPLATE_VERSION"
    try:
        tver = vf.read_text(encoding="utf-8").strip()
        if not re.fullmatch(r"\d+\.\d+\.\d+", tver):
            add(vf, "TEMPLATE_VERSION is not a version number")
            tver = None
    except (OSError, UnicodeDecodeError):
        add(vf, "TEMPLATE_VERSION cannot be read")

    lib, seen_files = {}, []
    sdir = t / "steps"
    for sf in sorted(sdir.rglob("*")) if sdir.is_dir() else []:
        if not sf.is_file():
            continue
        if sf.suffix != ".md":
            add(sf, "only .md files belong in steps/")
            continue
        try:
            text = sf.read_text(encoding="utf-8")
            fm, body = front_matter(text)
        except (OSError, UnicodeDecodeError):
            add(sf, "cannot read the file")
            continue
        except YamlError as e:
            add(sf, f"front matter cannot be read ({e})")
            continue
        seen_files.append((sf, fm))
        try:
            _step_problems(sf, fm, body, lambda m, sf=sf: add(sf, m), set(layer_ids), tver, text)
        except Exception as e:  # a surprise must be a STOP, never a crash
            add(sf, f"could not be checked ({type(e).__name__})")
        sid = fm.get("id")
        if isinstance(sid, str) and LIB_ID.match(sid):
            if sid in lib:
                add(sf, "duplicate step id")
            lib[sid] = fm
    if not sdir.is_dir():
        add(sdir, "guides/template/steps is missing")

    for sf, fm in seen_files:
        if _is_strs(fm.get("requires")):
            for r in fm["requires"]:
                if r not in lib:
                    add(sf, "requires names a library step that does not exist")

    have_layers = {i[2:] for i in lib if i.startswith("L-")}
    for lid in sorted(set(layer_ids) - have_layers):
        add(sdir / "layers", f"layer '{lid}' has no L- step")
    for lid in sorted(have_layers - set(layer_ids)):
        add(sdir / "layers", "an L- step names a layer that formats/layers.json does not have")

    rules = t / "selection-rules.md"
    try:
        rtext = rules.read_text(encoding="utf-8")
        toks = set(re.findall(r"`([A-Za-z0-9-]+)`", rtext)) | set(re.findall(r"\b(F[1-3]|M[0-3]|U1)\b", rtext))
        for tok in sorted(toks):
            if LIB_ID.match(tok) and tok not in lib:
                add(rules, "names a library step that does not exist")
    except (OSError, UnicodeDecodeError):
        add(rules, "cannot read selection-rules.md")

    listed = set()
    vm = t / "build-repo" / "VARIABLES.md"
    try:
        listed = set(re.findall(r"^\|\s*`([a-z][a-z0-9_]*)`\s*\|", vm.read_text(encoding="utf-8"), re.M))
        if not listed:
            add(vm, "lists no build variables")
    except (OSError, UnicodeDecodeError):
        add(vm, "cannot read VARIABLES.md")
    used = set()
    for jf in sorted(t.rglob("*.jinja")):
        try:
            text = jf.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            add(jf, "cannot read the file")
            continue
        for m in VAR.finditer(text):
            name = m.group(1).split("|")[0].strip()
            if FLAT.match(name):
                used.add(name)
                if name not in listed:
                    add(jf, f"uses build variable '{name}' that VARIABLES.md does not list")
            else:
                add(jf, "a {{ }} in a .jinja file is not a flat build variable name")
    for name in sorted(listed - used):
        add(vm, f"lists build variable '{name}' that no .jinja file uses")
    check_rule_map(t, add)
    return sorted(problems), lib, len(seen_files)


SEED_IDS = tuple(f"R-SEED-{i:02d}" for i in range(1, 11))
RULE_ID = re.compile(r"\bR-(?:SEED|ESC)-\d{2}\b")
RULE_LINE = re.compile(r"^(?:\d+\.|-) \[(R-(?:SEED|ESC)-\d{2})\]", re.M)
MAP_ROW = re.compile(r"^\|\s*(R-ESC-\d{2})\s*\|\s*(extends|build only|retired)\s*\|\s*([^|]*)\|", re.M)


def check_rule_map(t, add):
    """AGENTS.md.jinja seed block and safeguards/rule-map.md agree (G2). Runs only when the rules file exists."""
    af, mf = t / "safeguards" / "AGENTS.md.jinja", t / "safeguards" / "rule-map.md"
    if not af.is_file():
        return
    try:
        atext = af.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        add(af, "cannot read the file")
        return
    try:
        mtext = mf.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        add(mf, "rule-map.md is missing or cannot be read")
        return
    rules = RULE_LINE.findall(atext)
    for sid in SEED_IDS:
        n = rules.count(sid)
        if n != 1:
            add(af, "a seed rule is missing or appears more than once")
            break
    if len(rules) != len(set(rules)):
        add(af, "a rule id is used for more than one rule")
    rows = {}
    for rid, rel, seeds in MAP_ROW.findall(mtext):
        if rid in rows:
            add(mf, "a build rule id has more than one row")
        rows[rid] = (rel, set(RULE_ID.findall(seeds)))
    for rid in sorted({r for r in rules if r.startswith("R-ESC-")}):
        if rid not in rows:
            add(mf, "a build rule in AGENTS.md.jinja has no rule-map row")
        elif rows[rid][0] == "retired":
            add(af, "a retired build rule id is still used as a rule")
    for rid, (rel, seeds) in sorted(rows.items()):
        if rel in ("extends", "retired") and (not seeds or not seeds <= set(SEED_IDS)):
            add(mf, "an extends or retired row must name seed rule ids")
        if rel == "build only" and seeds:
            add(mf, "a build-only row names a seed rule")
        if rel != "retired" and rid not in rules:
            add(mf, "a rule-map row names a build rule that AGENTS.md.jinja does not have")


# ----------------------------------------------------------------------------- plan checks

PLAN_KEYS = ("plan_version", "spec", "template_version", "catalog_ref", "steps", "local_edits")
ROW_KEYS = ("n", "from", "phase", "kind", "requires", "why", "entries")
ROW_REQUIRED = ("n", "from", "phase", "kind", "requires", "why")
CHECK_KEYS = ("n", "title", "kind", "requires", "status", "evidence")
STATUSES = ("todo", "in-progress", "blocked", "skipped", "done")
BACKUP = ("S-backup-restore-drill", "S-decide-backup")


def _rows_problems(rows, lib, bad):
    """Per-row shape checks. Returns the rows that are usable for the order checks."""
    ok, seen = [], set()
    for r in rows:
        if not isinstance(r, dict):
            bad("a steps row is not a mapping")
            continue
        for k in ROW_REQUIRED:
            if k not in r:
                bad(f"a steps row is missing '{k}'")
        for k in r:
            if k not in ROW_KEYS:
                bad("a steps row has a key that step-format.md section 3 does not list")
        n, frm = r.get("n"), r.get("from")
        good = True
        if not (isinstance(n, str) and re.fullmatch(r"\d+\.\d+", n)):
            bad("a row's n is not text like \"1.4\" (quote it)")
            good = False
        elif n in seen:
            bad("two rows have the same n")
            good = False
        else:
            seen.add(n)
        if not isinstance(frm, str) or frm not in lib:
            bad("a row's from names no library step")
            good = False
        if r.get("phase") not in PHASES:
            bad("a row's phase is not one of the allowed values")
            good = False
        elif good and int(n.split(".")[0]) != PHASE_NUMBER[r["phase"]]:
            bad("a row's n starts with the wrong phase number (foundation 0, build 1, move and live 2, upkeep 3)")
        if r.get("kind") not in KINDS:
            bad("a row's kind is not one of the allowed values")
            good = False
        if not _is_strs(r.get("requires")):
            bad("a row's requires must be a list of plan numbers")
            good = False
        if not isinstance(r.get("why"), str) or not r["why"].strip():
            bad("a row has no why")
        if "entries" in r and not _is_strs(r["entries"]):
            bad("a row's entries must be a list of text values")
        if good:
            ok.append(r)
    return ok


def _has_cycle(graph):
    """Iterative depth-first search; graph maps a node to its neighbours."""
    state = {}
    for start in graph:
        if state.get(start):
            continue
        stack = [(start, iter(graph[start]))]
        state[start] = 1
        while stack:
            node, it = stack[-1]
            for nxt in it:
                if state.get(nxt) == 1:
                    return True
                if not state.get(nxt):
                    state[nxt] = 1
                    stack.append((nxt, iter(graph.get(nxt, ()))))
                    break
            else:
                state[node] = 2
                stack.pop()
    return False


def _holds_data(entries, ids):
    """True when a catalog entry in ids has a piece that states holds_data true. A missing holds_data
    is unknown, not false (formats/README.md), and a stated false does not cancel another piece's true."""
    if not isinstance(entries, dict) or not isinstance(ids, list):
        return False
    for eid in ids:
        e = entries.get(eid) if isinstance(eid, str) else None
        pieces = e.get("pieces") if isinstance(e, dict) else None
        if any(isinstance(pc, dict) and pc.get("holds_data") is True for pc in (pieces if isinstance(pieces, list) else [])):
            return True
    return False


def _is_data_step(row, lib, entries):
    """Rule 5: a step adds data when its library step says adds_data, or an entry piece holds_data.
    Foundation rows are not judged by entries: F1 to F3 must come first, so no backup can precede them."""
    if lib[row["from"]].get("adds_data") is True:
        return True
    return row["phase"] != "foundation" and _holds_data(entries, row.get("entries"))


def _order_problems(rows, lib, bad, entries=None):
    pos = {r["n"]: i for i, r in enumerate(rows)}
    for i, r in enumerate(rows):
        for q in r["requires"]:
            if q not in pos:
                bad("a requires names a plan number that does not exist")
            elif q == r["n"]:
                bad("a step requires itself")
            elif pos[q] > i:
                bad("a step requires a step that comes later in the plan")
    if _has_cycle({r["n"]: [q for q in r["requires"] if q in pos] for r in rows}):
        bad("the plan has a dependency cycle")
    # F, M and U1 steps have a fixed phase
    for r in rows:
        if r["from"][0] in "FMU" and r["phase"] != lib[r["from"]].get("phase"):
            bad("a row's phase differs from its library step's phase (foundation, move and upkeep steps are fixed)")
    # a library step's own requires must come earlier in the plan (rule 4), when that step is in the plan
    first = {}
    for i, r in enumerate(rows):
        first.setdefault(r["from"], i)
    for i, r in enumerate(rows):
        reqs = lib[r["from"]].get("requires")
        for q in reqs if isinstance(reqs, list) else []:
            if q in first and first[q] > i:
                bad("a step comes before a library step it requires (rule 4)")

    last, last_k = -1, {}
    for r in rows:
        ph, k = int(r["n"].split(".")[0]), int(r["n"].split(".")[1])
        if ph < last:
            bad("rows are not in phase order (foundation, build, move and live, upkeep)")
        last = max(last, ph)
        if k <= last_k.get(ph, 0):
            bad("step numbers do not increase within a phase")
        last_k[ph] = k
    moves = [i for i, r in enumerate(rows) if r["phase"] == "move"]
    lives = [i for i, r in enumerate(rows) if r["phase"] == "live"]
    if moves and lives and max(moves) > min(lives):
        bad("a move step comes after a live step")

    froms = [r["from"] for r in rows]
    if froms[:3] != ["F1", "F2", "F3"]:
        bad("F1, F2 and F3 are not the first three rows, in order")
    for need in ("S-secure", "S-rehearse-change", "U1"):
        if need not in froms:
            bad(f"the plan has no {need} row")
    if "U1" in froms:
        u = froms.index("U1")
        if rows[u]["kind"] != "core":
            bad("U1 is not a core row")
        if any(r["kind"] != "later" for r in rows[u + 1:]):
            bad("a row other than a later row follows U1")
    if "S-secure" in froms and "S-rehearse-change" in froms and froms.index("S-secure") > froms.index("S-rehearse-change"):
        bad("S-rehearse-change comes before S-secure")
    if "S-rehearse-change" in froms:
        rh = froms.index("S-rehearse-change")
        if any(i < rh for i in moves):
            bad("a move step comes before S-rehearse-change")

    data = [i for i, r in enumerate(rows) if _is_data_step(r, lib, entries)]
    if data:
        bk = [i for i, r in enumerate(rows) if r["from"] in BACKUP]
        if not bk:
            bad("a step adds data but the plan has no backup step (S-backup-restore-drill or S-decide-backup)")
        elif bk[0] > data[0] and not (bk[0] == data[0] + 1 and "just after" in rows[bk[0]]["why"]):
            bad("the backup step comes after the first data step, and is not the 'just after' case with that wording in its why")


def _spec_location(plan, plan_path):
    """Return (spec file, problem) for plan['spec']. Exactly one is None; the file may not exist."""
    spec = plan.get("spec")
    if not (isinstance(spec, dict) and set(spec) == {"path", "sha256"}
            and isinstance(spec["path"], str) and isinstance(spec["sha256"], str)
            and re.fullmatch(r"[0-9a-f]{64}", spec["sha256"])):
        return None, "spec must be {path, sha256} with a 64-character lowercase hash"
    sp = Path(spec["path"])
    if sp.is_absolute() or ".." in sp.parts:
        return None, "spec.path must stay inside the build repo"
    sfile = plan_path.parent.parent / sp
    try:
        if not sfile.resolve().is_relative_to(plan_path.parent.parent.resolve()):
            return None, "spec.path must stay inside the build repo"
    except (OSError, ValueError, RuntimeError):  # unreadable, embedded NUL, or a symlink loop
        return None, "spec.path cannot be resolved"
    return sfile, None


def plan_spec_file(plan_path):
    """The spec file a plan's spec.path names, or None when the plan, the path or the file is unusable.

    Read-only and silent: check_plan reports the reasons. Used by esc_check.py to format-check that spec.
    """
    try:
        plan = parse_yaml(Path(plan_path).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, YamlError, RecursionError):
        return None
    if not isinstance(plan, dict):
        return None
    sfile, problem = _spec_location(plan, Path(plan_path))
    try:
        return sfile if problem is None and sfile.is_file() else None
    except (OSError, ValueError):
        return None


def _spec_problems(plan, plan_path, rows, lib, bad, not_checked, entries=None, parent_layers=None, layers=None):
    sfile, problem = _spec_location(plan, plan_path)
    if problem:
        bad(problem)
        return
    spec = plan["spec"]
    if not sfile.is_file():
        not_checked.append("spec hash, environments, spec format and every selection-rules check that reads the stack spec's choices, gaps and assets (spec file not found beside the build repo)")
        return
    try:
        data = sfile.read_bytes()
    except OSError:
        bad("the spec file cannot be read")
        return
    if hashlib.sha256(data).hexdigest() != spec["sha256"]:
        bad("the spec file's hash differs from plan.yaml")
    try:
        spec_data = json.loads(data.decode("utf-8"))
    except (ValueError, RecursionError):
        bad("the spec file cannot be read as JSON")
        return
    if not isinstance(spec_data, dict):
        bad("the spec file is not a JSON object")
        return
    _stack_spec_problems(spec_data, rows, lib, plan_path, bad, not_checked, entries, parent_layers, layers)
    _format04_plan_problems(spec_data, rows, plan_path, bad, not_checked)
    envs = spec_data.get("environments")
    if not isinstance(envs, list):
        not_checked.append("move steps against environments (the spec has no environments list)")
        return
    roles = {e.get("role") for e in envs if isinstance(e, dict) and isinstance(e.get("role"), str)}
    two = {"rehearse", "live"} <= roles
    has_move = any(r["phase"] == "move" or r["from"] in ("M1", "M2", "M3") for r in rows)
    if has_move != two:
        bad("move steps exist only with two environments (a rehearse and a live one), and must exist then")


LAYER_STEP = {"coding-agent": "F2", "hosting": "F3", "container-runtime": "F3", "backup": "S-backup-restore-drill"}
OWN_STEP_PREFIX = ("L-", "D-", "G-", "C-", "E-")
CUSTOM_KINDS = ("custom-build", "pattern")
ASSET_ENABLE = {"now", "later"}


def _gaps_rows(path):
    """Number of Missing step rows (not Won't fix) in a build repo's tracking/GAPS.md; 0 when the file is missing or unreadable."""
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return 0
    n = 0
    for line in text.splitlines():
        s = line.strip()
        if not s.startswith("|") or re.fullmatch(r"\|[\s:|\-]+", s):
            continue
        cells = [c.strip().lower() for c in s.strip("|").split("|")]
        if len(cells) >= 6 and cells[1] == "missing step" and cells[5] != "won't fix":
            n += 1
    return n


def catalog_prerequisites(choices, entries, layers=None):
    """Assess recorded hard prerequisites only; missing facts remain unknown.

    Availability needs a chosen non-retired entry and an actual catalog-listed
    piece/mode. The returned check scope contains entry ids, never layer ids.
    """
    records = layers if isinstance(layers, list) else []
    parents = {x['id']: x.get('parent') for x in records
               if isinstance(x, dict) and isinstance(x.get('id'), str)}
    active, coverage = set(), {}
    for c in choices if isinstance(choices, list) else []:
        if not isinstance(c, dict) or c.get('status') != 'chosen':
            continue
        eid = c.get('entry')
        e = entries.get(eid) if isinstance(eid, str) else None
        if not isinstance(e, dict) or isinstance(e.get('retired'), str):
            continue
        pieces = {p['piece']: {m.get('mode') for m in (p.get('modes') if isinstance(p.get('modes'), list) else []) if isinstance(m, dict) and isinstance(m.get('mode'), str)}
                  for p in (e.get('pieces') if isinstance(e.get('pieces'), list) else []) if isinstance(p, dict) and isinstance(p.get('piece'), str)}
        used = any(isinstance(pm, dict) and isinstance(pm.get('piece'), str)
                   and isinstance(pm.get('mode'), str)
                   and pm['mode'] in pieces.get(pm['piece'], set())
                   for pm in (c.get('piece_modes') if isinstance(c.get('piece_modes'), list) else []))
        if not used:
            continue
        active.add(eid)
        lid, seen = c.get('layer'), set()
        while isinstance(lid, str) and lid not in seen:
            seen.add(lid)
            coverage.setdefault(lid, set()).add(eid)
            lid = parents.get(lid)
    missing, unknown, edges = [], [], []
    for eid in sorted(active):
        e = entries[eid]
        req = e.get('requires')
        if not isinstance(req, list) or any(not isinstance(t, str) for t in req):
            unknown.append(eid)
            continue
        for target in sorted(set(req)):
            is_entry, is_layer = target in entries, target in parents
            if is_entry == is_layer:
                unknown.append(eid + ' -> ' + target)
                continue
            edges.append([eid, target])
            if not (target in active if is_entry else coverage.get(target)):
                missing.append([eid, target])
    ids, unknown = sorted(active), sorted(set(unknown))
    result = 'fail' if missing else 'unknown' if not ids or unknown else 'ok'
    detail = ('Known missing: ' + '; '.join(a + ' -> ' + b for a, b in missing) + '. ' if missing else '')
    detail += ('Unknown prerequisite facts or targets: ' + ', '.join(unknown) + '. ' if unknown else '')
    detail += ('No entry has a used catalog-listed piece and mode. ' if not ids else '')
    detail += 'Checks recorded hard prerequisites only; not complete compatibility or a runtime test.'
    return {'result': result, 'entries': ids, 'detail': detail,
            'missing': missing, 'unknown': unknown, 'edges': edges,
            'coverage': {k: sorted(v) for k, v in sorted(coverage.items())}}


def prerequisite_check_problems(spec, assessment):
    """Legacy exports may omit the row; a present row must tell the truth."""
    values = spec.get('checks')
    rows = [c for c in (values if isinstance(values, list) else [])
            if isinstance(c, dict) and c.get('check') == 'prerequisites']
    if len(rows) > 1:
        return ['stack has duplicate prerequisites checks']
    if rows and (rows[0].get('result') != assessment['result'] or rows[0].get('entries') != assessment['entries']):
        return ['stack prerequisites check differs from recorded catalog facts and active choices']
    return []


def catalog_plan_prerequisites(spec, rows, entries, layers=None):
    """Check only explicit entry-to-build-step mappings; never invent a plan."""
    a = catalog_prerequisites(spec.get('choices'), entries, layers)
    bad, notes = prerequisite_check_problems(spec, a), []
    if a['missing']:
        bad.append('stack has unsatisfied recorded catalog prerequisites')
    if a['unknown']:
        notes.append('catalog prerequisite completeness (some active entries omit facts or have unresolved targets)')
    if layers is None:
        notes.append('catalog layer prerequisites and parent coverage (no layer metadata supplied)')
    mapped = {}
    row_map = {r['n']: r for r in rows}
    for i, r in enumerate(rows):
        if r.get('phase') == 'build':
            for eid in r.get('entries', []) if isinstance(r.get('entries'), list) else []:
                if isinstance(eid, str):
                    mapped.setdefault(eid, []).append((i, r['n']))
    def ancestors(n):
        seen, todo = set(), list(row_map[n].get('requires', []))
        while todo:
            t = todo.pop()
            if t in seen or t not in row_map:
                continue
            seen.add(t)
            todo.extend(row_map[t].get('requires', []))
        return seen
    for eid, target in a['edges']:
        providers = [target] if target in entries else a['coverage'].get(target, [])
        dependent = mapped.get(eid, [])
        supplied = [x for p in providers for x in mapped.get(p, [])]
        if len(dependent) != 1 or any(len(mapped.get(p, [])) > 1 for p in providers):
            notes.append('catalog prerequisite ordering (missing or ambiguous dependent/provider build-step mapping)')
            continue
        i, n = dependent[0]
        if any(j < i and q in ancestors(n) for j, q in supplied):
            continue
        if providers and all(len(mapped.get(p, [])) == 1 for p in providers) and all(j > i for j, q in supplied):
            bad.append('a mapped catalog prerequisite build step comes after its dependent')
        else:
            notes.append('catalog prerequisite ordering (explicit earlier prerequisite dependency not established)')
    return sorted(set(bad)), sorted(set(notes))


def _stack_spec_problems(spec, rows, lib, plan_path, bad, not_checked, entries=None, parent_layers=None, layers=None):
    """Selection rules 3 and 5 to 9 against the stack spec's choices, gaps and assets.

    Plan rows carry no layer, gap or asset id, so a decision, glue, custom or enable row is counted,
    not matched to one spec item. Layer names are echoed only when the library knows them.

    parent_layers: ids that other layers name as their parent in formats/layers.json (for example hosting).
    Selection rules 3 and 6 read a spec row for one of them, whatever its status, as no row.
    """
    choices = spec.get("choices")
    if not isinstance(choices, list):
        not_checked.append("every selection-rules check that reads the stack spec's choices, gaps and assets (the spec has no choices list)")
        return
    if entries is not None:
        prerequisite_errors, prerequisite_notes = catalog_plan_prerequisites(spec, rows, entries, layers)
        for message in prerequisite_errors:
            bad(message)
        not_checked.extend(prerequisite_notes)
    known = {k[2:] for k in lib if k.startswith("L-")}
    froms = [r["from"] for r in rows]

    def nm(layer):
        return f"'{layer}'" if layer in known else "a layer the library does not know"

    def is_parent_row(c):
        return isinstance(c, dict) and isinstance(c.get("layer"), str) and c["layer"] in (parent_layers or ())

    parent_rows = 0
    by_status = {"chosen": {}, "undecided": {}, "skipped": {}}
    for c in choices:
        if not isinstance(c, dict):
            bad("a choice in the spec is not a mapping")
            continue
        layer, status = c.get("layer"), c.get("status")
        if is_parent_row(c):
            parent_rows += 1
            continue  # rule 3: a row for a parent layer is read as no row; rule 6: it never needs a decision step
        if not isinstance(status, str) or status not in by_status or not isinstance(layer, str):
            bad("a choice in the spec has a layer or status that is not text, or a status that is not chosen, skipped or undecided")
            continue
        if layer not in known:
            bad("a choice in the spec names a layer that the library has no L- step for")
            continue
        by_status[status].setdefault(layer, []).append(c)
    if parent_rows:
        not_checked.append("a spec row for a parent layer is read as no row (rules 3 and 6), with its assets; that its why went to F3's Layout decision is not checked")
    chosen, undecided = by_status["chosen"], by_status["undecided"]
    skipped = {k: v for k, v in by_status["skipped"].items() if k not in chosen and k not in undecided}
    undecided = {k: v for k, v in undecided.items() if k not in chosen}

    envs = spec.get("environments")
    roles = {e.get("role") for e in envs if isinstance(e, dict) and isinstance(e.get("role"), str)} if isinstance(envs, list) else set()
    has_move = ({"rehearse", "live"} <= roles
                or any(r["phase"] == "move" or r["from"] in ("M1", "M2", "M3") for r in rows))

    def building(layer):
        if layer == "hosting-provider":
            return "M1" if has_move else "L-hosting-provider"
        return LAYER_STEP.get(layer, f"L-{layer}")

    # Rule 3: every chosen layer is built by the step the table names. One entry that provides
    # several layers gets one step, so a layer whose entry is also chosen for a built layer passes.
    built = {layer for layer in chosen if building(layer) in froms}
    own = {layer for layer in built if building(layer) == f"L-{layer}"}

    def shareable(eid):
        """A product-like entry may be merged; a custom-build or pattern entry never is (rule 3). Without the catalog, assume it may."""
        e = entries.get(eid) if isinstance(entries, dict) else None
        return not (isinstance(e, dict) and e.get("kind") in CUSTOM_KINDS)

    for layer, cs in sorted(chosen.items()):
        if layer in built:
            continue
        entries_here = {c.get("entry") for c in cs if isinstance(c.get("entry"), str) and shareable(c["entry"])}
        merged = any(isinstance(c.get("entry"), str) and c["entry"] in entries_here
                     for other in own if other != layer for c in chosen[other])
        if not merged:
            bad(f"chosen layer {nm(layer)} is built by no step in the plan: rule 3 names {building(layer)}")

    # Rule 6: an undecided layer has its own D-decide-layer step, or the step that builds it lists it under decisions.
    decided_by_step = {l for r in rows if not r["from"].startswith(OWN_STEP_PREFIX)
                       for l in (lib[r["from"]].get("decisions") if isinstance(lib[r["from"]].get("decisions"), list) else [])}
    open_layers = [l for l in undecided if l not in decided_by_step]
    if len(open_layers) > froms.count("D-decide-layer"):
        bad("an undecided layer has no D-decide-layer step and is not listed under decisions in a foundation, safety or move step (rule 6)")

    # Rule 6, last line: skipped layers produce nothing.
    for layer in sorted(skipped):
        if f"L-{layer}" in froms:
            bad(f"skipped layer {nm(layer)} has a step in the plan (L-{layer})")

    # Rule 7: every glue-missing and custom-work gap has a G- or C- step or a GAPS.md row.
    gaps = spec.get("gaps")
    kinds = [g.get("kind") for g in gaps if isinstance(g, dict)] if isinstance(gaps, list) else []
    if isinstance(gaps, list) and any(not isinstance(g, dict) or not isinstance(g.get("kind"), str) for g in gaps):
        bad("a gap in the spec is not a mapping with a text kind")
    short = (max(0, kinds.count("glue-missing") - froms.count("G-glue"))
             + max(0, kinds.count("custom-work") - froms.count("C-custom-work")))
    if short > _gaps_rows(plan_path.parent.parent / "tracking" / "GAPS.md"):
        bad("a glue-missing or custom-work gap in the spec has neither a G-glue or C-custom-work step nor a Missing step row in tracking/GAPS.md (rule 7)")

    # Rule 8: enable rows.
    assets, has_assets_field = {"now": set(), "later": set()}, False
    has_assets_field = any(isinstance(c, dict) and isinstance(c.get("assets"), list) for c in choices if not is_parent_row(c))
    for cs in chosen.values():
        for c in cs:
            if isinstance(c.get("assets"), list):
                for a in c["assets"]:
                    if not isinstance(a, dict) or not isinstance(a.get("asset"), str) or a.get("enable") not in ("now", "later", "no"):
                        bad("an asset entry in the spec is not {asset, enable} with enable now, later or no")
                        continue
                    if (isinstance(a, dict) and isinstance(a.get("asset"), str)
                            and isinstance(a.get("enable"), str) and a["enable"] in ASSET_ENABLE):
                        assets[a["enable"]].add(a["asset"])
    enable = [i for i, f in enumerate(froms) if f == "E-enable-asset"]
    if not has_assets_field:
        # Rule 8 says "right after F3", but only "anywhere after F2" is checked.
        not_checked.append("rule 8 fallback: the E-enable-asset row's exact place (rule 8 says right after F3; the check accepts any place after F2)")
        f2 = froms.index("F2") if "F2" in froms else len(rows)
        if not any(i > f2 and rows[i]["kind"] == "optional" for i in enable):
            bad("no choice has an assets field, so rule 8 needs one optional E-enable-asset row after F2")
    else:
        u1 = froms.index("U1") if "U1" in froms else len(rows)
        if sum(1 for i in enable if i < u1) < len(assets["now"]):
            bad("an asset with enable now has no E-enable-asset row before U1 (rule 8)")
        if sum(1 for i in enable if i > u1) < len(assets["later"]):
            bad("an asset with enable later has no E-enable-asset row after U1 (rule 8)")

    # Rule 9: later rows sit in the upkeep phase; a chosen layer's own step has the kind its choice's `when` says.
    if any(r["kind"] == "later" and r["phase"] != "upkeep" for r in rows):
        bad("a later row is not in the upkeep phase (rule 9)")
    for layer, cs in sorted(chosen.items()):
        step = building(layer)
        if step != f"L-{layer}" or step not in froms:
            continue
        whens = {c.get("when", "core") if isinstance(c.get("when", "core"), str) else None for c in cs}
        row = rows[froms.index(step)]
        if len(whens) == 1 and next(iter(whens)) in KINDS and row["kind"] != next(iter(whens)):
            bad(f"the step for layer {nm(layer)} has a different kind than its choice's when says (rule 9)")


def _format04_plan_problems(spec, rows, plan_path, bad, not_checked):
    """Check the generated plan against the explicit 0.4 gate contract."""
    if spec.get("format_version") != "0.4":
        return
    environments = spec.get("environments")
    roles = {e.get("role") for e in environments if isinstance(e, dict) and isinstance(e.get("role"), str)} if isinstance(environments, list) else set()
    ids = [r.get("from") for r in rows]
    two = {"rehearse", "live"} <= roles
    if not isinstance(environments, list):
        by_entry = {}
        for c in spec.get("choices", []) if isinstance(spec.get("choices"), list) else []:
            if isinstance(c, dict) and c.get("status") == "chosen" and isinstance(c.get("entry"), str):
                modes = by_entry.setdefault(c["entry"], set())
                for piece in c.get("piece_modes", []) if isinstance(c.get("piece_modes"), list) else []:
                    if isinstance(piece, dict) and isinstance(piece.get("mode"), str):
                        modes.add(piece["mode"])
        two = any("own-computer" in modes and modes & {"vps", "free-serverless"} for modes in by_entry.values())
    if two:
        if ids.count("M0") != 1 or "M1" not in ids or ids.index("M0") >= ids.index("M1"):
            bad("format 0.4 requires exactly one M0 before M1 for rehearsal and live")
        else:
            m0, m1 = rows[ids.index("M0")], rows[ids.index("M1")]
            if "n" in m0 and m0["n"] not in (m1.get("requires") or []):
                bad("M1 must explicitly require M0")
            if "n" in m0 and ("S-rehearse-change" not in ids or rows[ids.index("S-rehearse-change")].get("n") not in (m0.get("requires") or [])):
                bad("M0 must explicitly require the rehearsal checkpoint")
    elif "M0" in ids:
        bad("M0 requires rehearsal and live environments")
    choices = spec.get("choices", [])
    for c in choices if isinstance(choices, list) else []:
        if not isinstance(c, dict) or c.get("status") != "chosen" or not isinstance(c.get("admit_when"), dict):
            continue
        candidate, baseline = c.get("entry"), c["admit_when"].get("baseline")
        # Use explicit plan entry mappings; do not guess what a baseline label means.
        if not isinstance(candidate, str) or not isinstance(baseline, str) or baseline == candidate:
            bad("admission gate needs distinct candidate and baseline identities")
            continue
        built = [i for i, r in enumerate(rows) if baseline in (r.get("entries") or []) and r.get("phase") == "build" and r.get("from") != "D-decide-layer"]
        decisions = [i for i, r in enumerate(rows) if r.get("from") == "D-decide-layer" and candidate in (r.get("entries") or [])]
        if len(decisions) != 1:
            bad("admission gate needs exactly one decision step identifying its candidate entry")
        elif not built:
            not_checked.append("admission gate baseline build not mapped by entry; ordering unverified")
        elif decisions[0] <= max(built):
            bad("admission decision must follow the baseline build")
        else:
            gate_index = decisions[0]
            gate = rows[gate_index]
            if "requires" in gate and any(rows[i].get("n") not in gate["requires"] for i in built):
                bad("admission decision must explicitly require its baseline build steps")
            uses = [i for i, r in enumerate(rows) if candidate in (r.get("entries") or []) and i != gate_index]
            if any(i < gate_index for i in uses):
                bad("candidate entry is used before its admission decision")
            if "n" in gate and any(gate["n"] not in (rows[i].get("requires") or []) for i in uses if i > gate_index):
                bad("candidate step must explicitly require its admission decision")
    # Contract paths are relative to the build repo; never read outside it.
    root = plan_path.parent.parent.resolve()
    for item in spec.get("custom_work", []) if isinstance(spec.get("custom_work"), list) else []:
        if not isinstance(item, dict):
            continue
        for contract in item.get("contracts", []) if isinstance(item.get("contracts"), list) else []:
            if not isinstance(contract, dict) or not isinstance(contract.get("path"), str):
                continue  # schema checker reports malformed items
            try:
                path = Path(contract["path"])
                target = (root / path).resolve()
                if path.is_absolute() or not target.is_relative_to(root):
                    bad("contract path must remain inside the build repo")
                    continue
                if not target.is_file():
                    not_checked.append("contract file not found; declared hash unverified")
                elif hashlib.sha256(target.read_bytes()).hexdigest() != contract.get("sha256"):
                    bad("contract file hash differs from its declared SHA-256")
            except (OSError, ValueError, RuntimeError):
                not_checked.append("contract file unreadable; declared hash unverified")
    _format04_tracking(root, bad, not_checked)


def _tracking_table(path, required, not_checked):
    """Read only matching simple Markdown tables; do not treat another table as rows."""
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        not_checked.append(path.name + " not found or unreadable")
        return []
    header, rows, found = None, [], False
    for line in lines:
        if not line.strip().startswith("|"):
            header = None
            continue
        cells = [x.strip() for x in line.strip().strip("|").split("|")]
        if set(required) <= set(cells):
            header, found = cells, True
        elif header and all(re.fullmatch(r"[: -]+", x) for x in cells):
            continue
        elif header and len(cells) == len(header):
            rows.append(dict(zip(header, cells)))
        elif header:
            not_checked.append(path.name + " contains a table row with unrecognized columns")
    if not found:
        not_checked.append(path.name + " has no matching 0.4 tracking header")
    return rows


def _format04_tracking(root, bad, not_checked):
    from datetime import date
    tracking = root / "tracking"
    gaps = _tracking_table(tracking / "GAPS.md", ("Status", "Fixed by", "Verified by", "Review by"), not_checked)
    decisions = _tracking_table(tracking / "DECISIONS.md", ("Decision ID", "Status"), not_checked)
    by_gap = {}
    for gap in gaps:
        key = gap.get("Gap ID")
        if key:
            if key in by_gap:
                bad("GAPS.md repeats a gap ID")
            by_gap[key] = gap
    if any("Gap ID" not in gap for gap in gaps):
        not_checked.append("legacy gap identity fields are absent")
    decision_ids = [d.get("Decision ID") for d in decisions if d.get("Decision ID")]
    if len(decision_ids) != len(set(decision_ids)):
        bad("DECISIONS.md repeats a decision ID")
    decided = {d.get("Decision ID") for d in decisions if d.get("Status") == "Decided" and d.get("Decision ID")}
    def valid_date(value):
        try:
            return date.fromisoformat(value) is not None
        except (ValueError, TypeError):
            return False
    edges = {}
    for gap in gaps:
        status = gap["Status"]
        if status not in ("Open", "Fix proposed", "Fixed", "Verified", "Accepted", "Won't fix", "Reopened"):
            bad("GAPS.md uses an unknown status")
        if status == "Verified":
            if not gap["Fixed by"] or not gap["Verified by"] or gap["Fixed by"].casefold() == gap["Verified by"].casefold():
                bad("verified gap needs different recorded fixer and verifier")
            if "Evidence" in gap and not gap["Evidence"]:
                bad("verified gap needs a recorded evidence reference")
        if status == "Accepted":
            if not valid_date(gap["Review by"]):
                bad("accepted gap needs a valid review date")
            if not gap.get("Decision ref") or gap["Decision ref"] not in decided:
                bad("accepted gap needs an exact decided decision reference")
        if status == "Reopened":
            prior, key = gap.get("Linked gap"), gap.get("Gap ID")
            if not key or not prior or prior == key or prior not in by_gap:
                bad("reopened gap needs a distinct existing predecessor")
            else:
                edges[key] = [prior]
    if _has_cycle(edges):
        bad("reopened gaps have a predecessor cycle")
    tests = _tracking_table(tracking / "TEST-LOG.md", ("Step", "Result"), not_checked)
    results = {}
    for test in tests:
        result = test["Result"]
        if result not in ("pass", "fail", "skipped", "not-run"):
            bad("TEST-LOG.md uses an unknown result")
        results.setdefault(test["Step"], {})[test.get("Command or test", "")] = result
    checkpoint = tracking / "checkpoints.yaml"
    if checkpoint.is_file():
        try:
            ck = parse_yaml(checkpoint.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, YamlError):
            return
        if isinstance(ck, dict) and isinstance(ck.get("steps"), list):
            for row in ck["steps"]:
                if not isinstance(row, dict) or row.get("status") != "done":
                    continue
                recorded = results.get(str(row.get("n")), {}).values()
                if recorded and any(x != "pass" for x in recorded):
                    bad("a done checkpoint has a test without a later passing result")
    for path in (root / "AGENTS.md", tracking / "DATA-MAP.md"):
        for item in _tracking_table(path, ("enforced_by", "Gap ref"), not_checked):
            if item.get("enforced_by") == "written-only":
                gap = by_gap.get(item.get("Gap ref"))
                if not gap or gap.get("Kind") != "Unenforced rule" or gap.get("Status") in ("Fixed", "Verified"):
                    bad("written-only declaration needs a linked unresolved unenforced-rule gap")
    restores = _tracking_table(tracking / "DATA-MAP.md", ("Snapshot ref", "last_restore_test.date", "last_restore_test.by", "last_restore_test.result", "TEST-LOG evidence ref"), not_checked)
    evidence = {t.get("Evidence ref") for t in tests if t.get("Result") == "pass" and t.get("Evidence ref")}
    for r in restores:
        result = r["last_restore_test.result"]
        if result not in ("pass", "fail", "skipped", "not-run"):
            bad("restore record has an unknown result")
        if result == "pass" and (not valid_date(r["last_restore_test.date"]) or not r["last_restore_test.by"] or not r["Snapshot ref"] or r["TEST-LOG evidence ref"] not in evidence):
            bad("restore pass needs dated snapshot and linked passing test evidence")
    not_checked.append("tracking provenance, snapshot relevance and restore recency, admission evidence and runtime policy enforcement require review; records alone do not certify them")


def _checkpoint_problems(ck_path, rows, bad):
    try:
        ck = parse_yaml(ck_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError):
        bad("checkpoints.yaml cannot be read")
        return
    except YamlError as e:
        bad(f"checkpoints.yaml cannot be read ({e})")
        return
    cs = ck.get("steps") if isinstance(ck, dict) else None
    if not isinstance(cs, list):
        bad("checkpoints.yaml has no steps list")
        return
    if len(cs) != len(rows):
        bad("checkpoints.yaml and plan.yaml have a different number of steps")
    for c, r in zip(cs, rows):
        if not isinstance(c, dict) or set(c) != set(CHECK_KEYS):
            bad("a checkpoints row does not have exactly n, title, kind, requires, status, evidence")
            continue
        if (c["n"], c["kind"], c["requires"]) != (r["n"], r["kind"], r["requires"]):
            bad("a checkpoints row differs from its plan row in n, kind or requires, or is out of plan order")
        if not isinstance(c["title"], str) or not c["title"].strip():
            bad("a checkpoints row has no title")
        if c["status"] not in STATUSES:
            bad("a checkpoints row has a status that is not allowed")
        elif c["status"] == "skipped" and r["kind"] == "core":
            bad("a core step is marked skipped")
        if c["evidence"] is not None and not isinstance(c["evidence"], str):
            bad("a checkpoints row's evidence is not null or text")


def check_plan(plan_path, lib, template_version=None, entries=None, parent_layers=None, layers=None):
    """Return (problems, not_checked) for one generated guide/plan.yaml. Messages only.

    entries: the catalog entries by id (optional); with them, rule 5 uses an entry's holds_data.
    parent_layers: layer ids that other layers name as parent (optional); a spec row for one is read as no row.
    """
    plan_path = Path(plan_path)
    problems, not_checked = [], []
    bad = problems.append
    try:
        plan = parse_yaml(plan_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError):
        return ["plan.yaml cannot be read"], not_checked
    except YamlError as e:
        return [f"plan.yaml cannot be read ({e})"], not_checked
    if not isinstance(plan, dict):
        return ["plan.yaml is not a mapping"], not_checked
    for k in PLAN_KEYS:
        if k not in plan:
            bad(f"plan.yaml is missing '{k}'")
    for k in plan:
        if k not in PLAN_KEYS:
            bad("plan.yaml has a top-level key that step-format.md section 3 does not list")
    if plan.get("plan_version") != 1 or isinstance(plan.get("plan_version"), bool):
        bad("plan_version must be 1")
    if "template_version" in plan and template_version and plan["template_version"] != template_version:
        bad("template_version differs from TEMPLATE_VERSION")
    if "catalog_ref" in plan and (not isinstance(plan["catalog_ref"], str) or not plan["catalog_ref"].strip()):
        bad("catalog_ref must be non-empty text")
    if "local_edits" in plan and not isinstance(plan["local_edits"], list):
        bad("local_edits must be a list")
    steps = plan.get("steps")
    if not isinstance(steps, list) or not steps:
        bad("steps must be a non-empty list")
        return sorted(set(problems)), not_checked
    rows = _rows_problems(steps, lib, bad)
    if len(rows) == len(steps):
        _order_problems(rows, lib, bad, entries)
        _spec_problems(plan, plan_path, rows, lib, bad, not_checked, entries, parent_layers, layers)
        ck = plan_path.parent.parent / "tracking" / "checkpoints.yaml"
        if ck.is_file():
            _checkpoint_problems(ck, rows, bad)
        else:
            not_checked.append("checkpoints.yaml (not found; it is generated after the user says yes to the plan)")
    else:
        not_checked.append("order, spec and checkpoint checks (some rows are unreadable)")
    if entries is None:
        not_checked.append("data steps are judged by the library step's adds_data only, not by entry holds_data (no catalog was given)")
    else:
        not_checked.append("data steps: a step adds data when its library step says adds_data or a listed catalog entry has a piece with holds_data true; a stated holds_data false does not switch adds_data off, and foundation rows are not judged by entries")
    not_checked += [
        "which spec choice, gap or asset a decision, glue, custom or enable row belongs to (rows carry no layer, gap or asset id, so these are counted, not matched)",
        "where a decision step sits against the first step that needs the layer, and that an enable row comes after the step that builds its layer",
        "whether one entry really provides several layers when a layer is merged into another layer's step (the catalog entry kind is read only to refuse custom-build and pattern entries; with no catalog every share is allowed)",
        "that a tracking/GAPS.md Missing step row is about the gap it stands in for (rows are counted, not matched)",
    ]
    return sorted(set(problems)), not_checked

