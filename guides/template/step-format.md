# Step and plan formats (template 0.3.0, DRAFT)

A **step** is one milestone of a build: one job, ending at a checkpoint the user verifies. A **library step** lives in `steps/` and is written once for every build. A **guide step** is a library step filled in for one stack spec and saved in the build repo's `guide/`.

## 1. Variables

Template files use Jinja variables, the default syntax of Copier (a template tool): `{{ name }}`.

- **Build variables** are flat names in snake_case. They are filled once, when the build repo is made. The list is in `build-repo/VARIABLES.md`.
- **Fill-ins** use dotted names: `{{ choice.entry }}`, `{{ entry.name }}`, `{{ choice.layer }}`. The assistant fills them from the stack spec and the ESC entry while it writes a guide step.
- A file that holds build variables ends in `.jinja`. When the file is copied into a build, the suffix is dropped and the variables are filled. This is also Copier's default convention (`_templates_suffix: .jinja`), so the build could later move to Copier without renaming anything.
- A build variable whose value is not known yet is filled as `set at step <n>`. A fill-in for an undecided layer is filled as `undecided (decided at step <n>)`. Any other unfilled variable in a build file is a fault: fill it or ask the user.
- A list fill-in such as `entries: ["{{ choice.entry }}"]` becomes one quoted string per member when a layer has several chosen rows: `entries: ["a", "b"]`.
- Library step files are filled by hand, not rendered by Jinja. They hold only fill-ins (dotted names), never build variables.

### Host release and version wording

When a step selects a host operating-system release, specify a supported LTS of the chosen distribution where that distribution offers LTS releases. Check official support status and the chosen tools' compatibility before selection; for other operating systems or managed platforms, verify current vendor support rather than invent an LTS release. Record dated tested-on releases in the template's own versions file if one exists. If it does not, keep the tested list unasserted and record the actual checked host in build tracking. Neither a dated observation nor a floor is a pin. This rule does not authorize an install, upgrade or change to an existing host.

## 2. Step file

Front matter (YAML), then sections in a fixed order.

```yaml
---
id: "L-storage-db"                 # library id. A guide step gets n: "<phase>.<k>" in plan.yaml
title: "Data core: {{ entry.name }}"
phase: build                       # foundation | build | move | live | upkeep
kind: core                         # core | optional | later
layers: [storage-db]               # ESC layer ids this step builds
entries: ["{{ choice.entry }}"]    # filled from the spec
decisions: [storage-db]            # layers chosen or re-checked here
requires: [F3]                     # library ids or plan numbers
adds_data: true                    # true if the step puts user data somewhere new (safety rule 5)
assets: []                         # [{asset: <asset id>, gate: <enable_gate.needs>}]
tier_max: B                        # highest action tier of any line in Steps
level: {recommended: 2, highest: 3}
template: {id: "L-storage-db", version: "0.3.0"}
basis: "short text naming the source-pattern review kept part this step rests on"
---
```

`phase` values: **foundation** (before anything runs); **build** (the first place things run: the rehearsal environment when there are two, the only environment when there is one); **move** (from rehearsal to live); **live** (steps that run only in the live environment); **upkeep** (after everything else).

Sections, in this order:

1. **Goal.** One or two sentences: what exists when the step is done.
2. **Before you start.** Steps that must be done, files to read, what the user needs to hand over.
3. **Decisions.** A table with the layer, the ESC entry chosen (or "undecided") and the lens shown while choosing, if any. A decision follows `decision-points.md`.
4. **Steps.** Numbered. Each line is tagged with its action tier (A, B or C; see `safeguards/levels-and-tiers.md`). Each command or setting is marked **Confirmed [source]** (checked against an official page, with the link) or **Check** (not checked yet: read the tool's own help first). Each line names the pattern it follows. A numbered line may carry indented sub-lines (section 2a).
5. **Checkpoint.** What the user verifies. Each item says where its evidence goes (which tracking file, which column).
6. **Undo.** How to take the step back out. Name what cannot be undone.
7. **Common problems.** Symptom, likely cause, what to check first.
8. **Stop and ask.** The fixed list from `safeguards/stop-and-ask.md`, then this step's own items.
9. **Records.** Which tracking file gets which row (`tracking/README.md`).
10. **Assets.** If the step would enable a catalogued asset: its id, its `verification.before_use` text and its `enable_gate`. Otherwise "None".
11. **Status.** What has and has not been run. A library step written without a worked build says so.

A library step says what good looks like for its layer: patterns and checks, not code. The assistant writes the actual files for the chosen entry in the build repo and explains each file before writing it (principle P3).

## 2a. Sub-lines in Steps: example, expect, gate, floor check

A guide step needs the concrete commands and results that a real build guide carries. These optional sub-lines hold them. They sit directly under a numbered line in **Steps**, indented by three spaces, one per line:

```markdown
4. **Initialise once** (B, asks): set up the backup repository.
   Example: `docker compose --profile backup run --rm restic init` Confirmed [RESTIC-repo]
   Expect: a line saying the repository was created
   Gate: `snapshots` runs without an error before line 5
```

| Sub-line | Holds | Rule |
|---|---|---|
| `Example:` | One exact command or setting for the chosen entry | Marked **Confirmed [source]** or **Check**, like any command. In a library step it may hold fill-ins only, never a product's real command |
| `Expect:` | What the user sees when the line worked: output text, a status, a file | Written as an observation the user can compare, not a promise |
| `Gate:` | A condition that must hold before the next numbered line starts | If it does not hold, stop and ask. Use it only where order matters (the next line would be unsafe or meaningless otherwise) |

A sub-line belongs to the numbered line above it. `Expect:` and `Gate:` need no `Example:` (a step done in a web page has none).

**Floor check.** A numbered line whose text starts with `**Floor check**` reads the `floors` of every entry the step builds (entry format 0.3, `formats/README.md`). For each floor it runs the floor's `check`, compares the result with `min` and writes the result in `tracking/TEST-LOG.md`. Below the minimum: stop and ask. A check that cannot run is a **Check**, never a pass. An entry with no `floors` has no known floor; say so, do not invent one. A floor check line is tier A. When the assistant fills a library step for an entry that has `floors` and the step has no floor check line, it adds one as the first line of Steps.

`checks/guide_checks.py` checks that sub-lines sit under a numbered line in Steps, are not empty, and that an `Example:` carries **Confirmed** or **Check**.

## 3. Build plan (`guide/plan.yaml`)

One file per generated guide holds the order, the phases and the dependency graph together.

```yaml
plan_version: 1
spec: {path: "stack-spec.json", sha256: "<sha256 of the spec file>"}
template_version: "0.3.0"
catalog_ref: "<ESC commit the spec was made against>"
steps:
  - {n: "0.1", from: F1, phase: foundation, kind: core, requires: [], why: "rule 1"}
  - {n: "0.2", from: F2, phase: foundation, kind: core, requires: ["0.1"], why: "rule 1"}
  - {n: "1.4", from: L-storage-db, phase: build, kind: core, requires: ["1.3"], entries: [postgresql], why: "rule 3; order rule 4 (build_after)"}
local_edits: []                     # [{n, date, what, proposal}] when the user applies a fix by hand
```

- `n` is `<phase number>.<k>`. Phase numbers: foundation 0, build 1, move and live 2 (move steps first), upkeep 3. A build with one environment has no move steps.
- `from` is the library id. `why` names the selection rule that placed the step (`selection-rules.md`), so a reader can challenge the order.
- `requires` uses plan numbers. Every number must exist, and the graph must have no cycles.

## 4. Checkpoints (`tracking/checkpoints.yaml`)

Generated from `plan.yaml`: one row per step, `status: todo` and `evidence: null`. After that, the agent changes only `status` and `evidence`, and only for the step being closed. The shape is in `tracking/checkpoints.yaml.jinja`.

## 5. Library ids

| Prefix | Folder | Meaning |
|---|---|---|
| `F1`–`F3` | `steps/foundation/` | Prepare and decide, workshop, skeleton |
| `S-` | `steps/safety/` | Backup and restore drill, decide backup, secure, rehearse a change |
| `M0`–`M3` | `steps/move/` | Check readiness (0.4), provision the live host, rebuild there, cut over |
| `U1` | `steps/upkeep/` | Keep it healthy |
| `D-`, `G-`, `C-`, `E-` | `steps/common/` | Decide a layer, glue, custom work, enable an asset |
| `L-<layer id>` | `steps/layers/` | One step per ESC layer |

Basis: the source-pattern review rated the guide's milestone format **keep** (front matter, goal, decisions, tier-tagged steps, checkpoint, undo, common problems, stop-and-ask) and its separate `index.yaml` order file **rework** (order and dependencies were split across files). This file rewrites that format in ESC's words, adds Records, Assets and Status, and puts order and dependencies in one plan file (design v0.1 sections 3.2 and 3.3).
