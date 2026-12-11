# ESC guide template 0.3.0 (DRAFT, never run end to end)

This folder turns an ESC stack spec into a staged build guide for one user's stack. That guide lives in the user's own private build repo, together with build tracking and agent safeguards. An assistant applies the template by hand. No generator script exists yet.

**Honest status.** Nothing here has been run on a real build. Every library step says so in its Status section. Facts about products are not in this folder; they live in ESC catalog entries and are checked at the step that uses them.

## Files

| Path | What |
|---|---|
| `TEMPLATE_VERSION` | `0.3.0`. A build records it in `.esc/build.json` |
| `principles.md` | P1 to P13. A principle beats a step |
| `step-format.md` | Step file format, `plan.yaml`, checkpoints, variables, library ids |
| `selection-rules.md` | Rules 1 to 10: how a spec picks, orders and fills steps |
| `decision-points.md` | How a step presents a choice |
| `safeguards/` | `AGENTS.md.jinja` (seed rules R-SEED-01 to R-SEED-10 and build rules R-ESC-01 to R-ESC-15, R-ESC-11 retired), `rule-map.md`, `levels-and-tiers.md`, `safety.md`, `stop-and-ask.md` |
| `tracking/` | The tracking kit and the session routine |
| `build-repo/` | What a new build repo starts with, and `VARIABLES.md` |
| `steps/foundation/` | F1 prepare and decide, F2 workshop, F3 skeleton |
| `steps/safety/` | Backup and restore drill, decide backup, secure, rehearse a change |
| `steps/move/` | M1 provision, M2 rebuild, M3 cut over |
| `steps/upkeep/` | U1 keep it healthy |
| `steps/common/` | Decide a layer, glue, custom work, enable an asset |
| `steps/layers/` | One step for each of the 26 layers in `formats/layers.json` |

## Making a guide (by hand)

1. Read the user's `stack-spec.json` and `.md`.
2. Apply `selection-rules.md` to draft `plan.yaml`. Every row names the rule that placed it. Run the plan checks at the end of that file.
3. Show the plan to the user and get a yes.
4. For each plan row, copy the library step and fill in its dotted fill-ins (`step-format.md` section 1) from the spec and the ESC entry. Leave **Check** marks where facts have not been checked.
5. Until F2 creates the build repo, the plan, the filled steps and F1's decision rows are a **draft**, kept wherever the user chooses (not in the private store). F2 commits them into the repo under `guide/` and `tracking/`.
6. Step F2 makes the build repo, using the copy map below. From then on, the agent never writes `guide/`; changes to it are guide proposals the user applies.

## Copy map (template → build repo)

| Template | Build repo |
|---|---|
| `safeguards/AGENTS.md.jinja` | `AGENTS.md` |
| `tracking/RESUME.md.jinja` | `RESUME.md` |
| `build-repo/README.md.jinja` | `README.md` |
| `build-repo/.gitignore.jinja` | `.gitignore` |
| `build-repo/.esc/build.json.jinja` | `.esc/build.json` |
| `build-repo/guide/README.md.jinja` | `guide/README.md` |
| `tracking/checkpoints.yaml.jinja` | `tracking/checkpoints.yaml` (rows generated from the plan) |
| `tracking/README.md`, `DECISIONS.md`, `GAPS.md`, `TEST-LOG.md`, `SESSION-LOG.md`, `DATA-MAP.md` | `tracking/` (same names) |
| `tracking/guide-proposals/README.md` | `tracking/guide-proposals/README.md` |
| `principles.md`, `decision-points.md` | `guide/principles.md`, `guide/decision-points.md` |
| `safeguards/levels-and-tiers.md`, `safety.md`, `stop-and-ask.md`, `rule-map.md` | `guide/safeguards/` (same names) |
| `tracking/session-routine.md` | `guide/session-routine.md` |
| the drafted plan | `guide/plan.yaml` |
| the filled library steps | `guide/<n>-<id>.md` |
| the user's `stack-spec.json` and `stack-spec.md` (from the stack builder) | repo root (same names) |
| the coding agent's own instruction file and settings preset, if any | where that agent's docs say; drafted by the agent, placed by the user (F2) |

Everything under `guide/` and `AGENTS.md` is placed once, at F2, and is read-only for the agent afterwards.

An unpublished demonstration guide kept inside ESC is not a build repo. It leaves out `AGENTS.md`, because coding agents working in ESC would read it as instructions for ESC itself, and it leaves out files that would be exact copies of this folder. Its README says what it left out.

Files ending in `.jinja` hold build variables (`build-repo/VARIABLES.md`). Drop the suffix when copying. The suffix also stops coding agents from reading `safeguards/AGENTS.md.jinja` as instructions for work inside ESC itself.

Unchanged safeguard files keep their 0.2.4 stamps; their contents were not revised in 0.2.5 or 0.3.0. `safeguards/AGENTS.md.jinja` and the new `safeguards/rule-map.md` carry 0.3.0. A historical plan should be checked against its matching template and checker revision, not treated as a current validation result. The version wording does not demonstrate that a guide or host has been built.

## Variables

Jinja syntax, `{{ name }}`, as Copier uses by default. Build variables are flat names. Per-step fill-ins are dotted names (`{{ choice.entry }}`). See `step-format.md` section 1.

## Updates to a build (route A)

A build records the template version and commit. When this template changes, `TEMPLATE_VERSION` goes up and `CHANGELOG.md` (repository root) gets a line. An assistant can then open one pull request in the build that changes only files that came from the template, quoting those changelog lines. The user reviews it and merges it. The layout and variable syntax stay Copier-compatible, so a later move to Copier would not need renaming.

## Design details

- Phase `rehearse` is called `build`: it is the first place things run, whether or not a live environment follows. Numbering is unchanged.
- Templated files end in `.jinja` (Copier's default suffix), which the design did not specify.
- `S-decide-backup`, `D-decide-layer`, `G-glue`, `C-custom-work` and `E-enable-asset` are written as library steps, so that rules 5 to 8 have steps to place.
- Rule 3 has a table of layers built inside other steps (coding agent in F2, hosting and container runtime in F3, backup in the drill, hosting provider in M1 with move steps), and merging rules for one entry across several layers.
- The default layer order (rule 4) lists every layer: approvals, skills, and the hosting children are added, and domains comes before voice. Rule 1's account checklist also covers `free-service`.
- `kind` adds `later`; checkpoints may be `skipped` only for optional or later steps.
- Rule ids in tracking files are fixed (R-SEED-01 to R-SEED-10, R-ESC-01 to R-ESC-15) instead of variables, because the template's own `AGENTS.md` defines them. The seed block is shared with other repos and copied word for word; `safeguards/rule-map.md` maps each build rule to it.
- The secret scan is shown in F2 and enabled in its own gated row right after F3 (the design said "enabled in F2"), so its gate is recorded and F1 to F3 stay the plan's first three rows.
- Plan changes after F2, including those from decision steps, are guide proposals the user applies, so the agent never writes `guide/`.
- Writes to `AGENTS.md`, the coding agent's own instruction file and its settings are Tier C: the agent drafts, the user places.
- The NOTICE-style honest status is each step's Status section and the build README's Status section, rather than a separate file.
- Field names follow stack-spec format 0.2 as merged (`build_after`, `approval_tier`, `assets`, `environments`, `when`, `agent_level_default`, `restore-drill-planned`). Each rule has a fallback for format 0.1.

## Not in this folder

The demonstration guide and a generator script are not included. The checks live in `checks/`: `esc_check.py` with `guide_checks.py` reads this folder and, with `--plan`, a generated plan, its stack spec and its checkpoints. That includes most of "Checks on the finished plan" in `selection-rules.md`, read against the spec's choices, gaps and assets. What they cannot check (for example where a decision or enable row sits, or which spec item a decision, glue, custom or enable row belongs to) is listed under `not_checked` in their output and stays a check by hand. Guards, hooks and scanners stay catalogued in `assets/` with their gates. Nothing in this template copies or switches one on.

## Basis

The template is a stack-neutral adaptation of reviewed OpenClaw build-guide design patterns, expressed in ESC's own words. The source guide and its review evidence are not included. Each file names its design basis: in its last line, in an HTML comment (files copied into builds), or in its `basis` front-matter field (steps). `TEMPLATE_VERSION` and `build-repo/.esc/build.json.jinja` cannot hold a comment. Their basis is the design's build record (section 4.2) and route A (section 4.3).
