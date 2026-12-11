# Selection rules: from a stack spec to a build plan (template 0.3.0, DRAFT)

These rules turn one `stack-spec.json` into `guide/plan.yaml` and one guide step per plan row. An assistant follows them by hand. A generator script may come later; it must give the same result.

Write the rule number that placed each step in the plan's `why` field. When a rule needs a spec field that is missing, use the fallback and write `fallback` in `why`.

## Fields these rules read

Stack-spec format 0.1 has `choices[]` with `layer`, `status`, `entry`, `piece_modes[]` and `why`, plus `checks[]` and `gaps[]`. Format 0.2 (`formats/stack-spec.schema.json`) adds the spec fields below, and the entry format adds the two entry fields. Read each one when it is present; use the fallback when it is absent (a 0.1 spec, or a 0.2 spec that leaves a field out).

| Field | Used by | Fallback when absent |
|---|---|---|
| `choices[].build_after` (layer ids) | rule 4 | dependencies, then the default layer order |
| `choices[].approval_tier` | rules 3, 6 | the library step's own tags; Tier C lines stay C |
| `choices[].assets` | rule 8 | one optional enable row for `git-secret-scan-hooks` right after F3 (rule 8 fallback) |
| `environments` | rule 2 | work out environments from `piece_modes[].mode` (rule 2 fallback) |
| `choices[].when` (`core`, `optional`, `later`) | rule 9 | `core` |
| `agent_level_default` | F2, AGENTS.md | level 2 |
| `checks[].check: restore-drill-planned` | rule 5 | rule 5 adds the drill anyway |
| entry `pieces[].holds_data` | rule 5 | the layer's library step says `adds_data` |
| entry `requires` | rule 4 | entry `relations` only |
| `choices[].pending_pieces` | rule 7 | the spec's `layer-unfilled` gaps |

If a field's name or shape in the format differs from this table, the format wins. Update this file in the same change. (Checked against format 0.2 on ESC main `85f401f`.)

## Rules

1. **Foundation always.** Every plan starts with F1 (prepare and decide), F2 (workshop) and F3 (skeleton), in that order. F3's layout follows the hosting modes chosen: a container layout when `container-runtime` is chosen, a project layout for `free-serverless`, an account checklist when every piece is `vendor-app`, `paid-hosted` or `free-service`.

2. **Phases from environments.** If `environments` is present, use it: a `rehearse` environment gives the build phase, a `live` environment gives the live phase, and both together add the move steps M1, M2 and M3 between them.
   *Fallback:* a piece you run yourself goes by where it runs. `own-computer` is the build phase. `vps` and `free-serverless` are the live phase. If any chosen entry has pieces in both `own-computer` and `vps` (or `free-serverless`), the build has two environments: add the move steps. Otherwise there is one environment, and every running step is in the build phase (numbered 1). Hosted pieces (`paid-hosted`, `vendor-app`, `free-service`, `trial-credit`) join the phase where they are first used.

3. **One step per chosen layer.** Use `steps/layers/L-<layer id>.md`, filled with the chosen entry, except where the table below names another building step. Several `chosen` rows for the same layer form a set: one step that builds each member in turn. An open choice is one `undecided` row (rule 6).
   - **Merging:** one product entry that really provides several layers (for example one agent platform that is also the chat client) gets one step, using the `L-` file of the layer that comes first in the default order (rule 4), with the other layers' Checkpoint items added. A `custom-build` or pattern entry chosen for several layers is not merged: each layer gets its own step.
   - **Private sources:** a guide step never tells the agent to follow a link into a private repository. If an entry points to one, the step uses the entry's own text in ESC only.
   - **Parent layers:** a layer that other layers name as their `parent` in `formats/layers.json` (for example `hosting`) needs no row in the spec. It counts as decided and filled through its child layers' rows, and the step the table names builds it. A row for a parent layer, whatever its status (`undecided` or `skipped` included), is read as no row; its `why` goes to F3's Layout decision.
   - **Approval tier:** when a choice has `approval_tier`, each Steps line in its building step that acts on that choice's pieces (installs, configures, changes or removes them, or handles their secrets) is raised to that tier if it is lower. Lines that only read, draft or explain keep their tier: writing a piece's files for the user to review is drafting only if nothing runs or changes until a raised line; starting, applying or changing the piece is acting. No line is ever lowered. Raise the step's `tier_max` to match. The same applies to that layer's line in the step that decides it (rule 6).
   - **Acts on accounts:** a chosen entry with `acts_on_accounts: true` (entry format 0.3) can place, change or cancel orders or otherwise act on a brokerage or exchange account, paper accounts included. Every Steps line that acts on it is Tier C, whatever the choice's `approval_tier` says, and its step's Stop and ask gets the line "this part could place, change or cancel an order (paper included)". A spec that sets `approval_tier` lower than C on such a choice is stopped by `checks/esc_check.py`. `acts_on_accounts` omitted means unknown: treat it as true for a layer under `trading` until the user confirms otherwise. `deterministic` and `llm_role` are shown at the decision; they never lower a tier.

   | Layer | Built in | Its `L-` file is |
   |---|---|---|
   | `coding-agent` | F2 | the pattern F2 follows |
   | `hosting` (parent) | F3 | the pattern F3 follows |
   | `container-runtime` | F3 (so the runtime exists before F3 validates) | the pattern F3 follows |
   | `backup` | `S-backup-restore-drill` (rule 5) | the pattern the drill follows |
   | `hosting-provider` | M1, when the build has move steps | the pattern M1 follows; with one environment it is its own row |
   | every other layer | its own `L-<layer id>` row | the step itself |

   A step's `layers` front-matter field lists only the layers this table says it builds.

4. **Order.** Apply in this order:
   1. The spec's own order (`build_after`) where it is given.
   2. Dependencies: a step comes after every step it needs (entry `requires` and `relations`, and the step's own `requires`).
   3. As a tie-breaker only, the default layer order: hosting (provider, serverless, free services, sandbox) and container runtime → credentials → storage and database → backup → knowledge and search → model access → model routing → agent workspace and chat client → approvals → tasks and notes → context delivery → skills and tool connections → web search → workflow automation → private network → monitoring → domains → voice.
   The tie-breaker builds foundations first. A spec can still put a working agent first by giving `build_after`.

5. **Safety steps.**
   - **Backup and restore drill** (`S-backup-restore-drill`) comes just before the first step that adds data (`adds_data: true`, or an entry piece with `holds_data`). If the backup tool needs that data to test against, it comes just after instead.
   - Every later step that adds data adds that data to the backup and runs a restore check in its own Checkpoint (principle P8).
   - **No backup chosen:** insert `S-decide-backup` before the first data step. The spec's `backup-present` check is the reason.
   - **Secure** (`S-secure`) comes right after the first running service, and after its backup step if that follows it.
   - **Rehearse a change** (`S-rehearse-change`) comes after Secure and before any move step. With no move steps, it comes right after Secure, before any later step changes a running service. (Secure itself is the one change made before the rehearsal; it starts from a fresh backup.)

6. **Undecided layers** become a decision step (`D-decide-layer`) placed just before the first step that needs the layer. No decision step is added when the step that builds the layer (rule 3 table) already lists it under `decisions` (F1 for `model-access` and `credentials`, F2 for `coding-agent`, F3 for `container-runtime`, `S-backup-restore-drill` and `S-decide-backup` for `backup`, M1 for `hosting-provider`). A parent layer (rule 3) never gets a decision step, even when the spec has an `undecided` row for it: it is decided through its children. When no step needs the layer, the decision step goes where the layer would sit in the default order (rule 4). Skipped layers produce nothing.

7. **Gaps in the spec.**
   - `glue-missing` adds a glue step (`G-glue`) after the steps that build both ends. Those steps close first: an end that would use the glue (for example the monitoring step's phone alerts) runs its checkpoint on a channel that works without it, and the glue step then re-runs that test through the glue. If an end is not a chosen entry with a step (for example a tool named only in a choice's `why`), the glue step goes after the step of the layer that end belongs to, and the step's first line is a decision on that end. If no layer can be named, the glue step is `kind: later` after U1, with a `GAPS.md` row.
   - `custom-work` adds one custom step (`C-custom-work`) per gap. It goes after every step that builds an entry or layer it uses (rule 4 dependencies), lists those steps in `requires`, and takes the phase of the latest of them. If it uses none, it goes just before U1, in the last phase before upkeep. Each item in the spec's `custom_work` list is either covered by a named step (write which in that step's `why`) or gets its own custom step.
   - `unknown-fact` adds a **Check** line to every step that relies on that fact.
   - `layer-unfilled` for a layer with no choice is rule 6. A missing part inside a chosen layer (a `pending_pieces` item, or a gap such as where backups are stored) becomes a decision inside that layer's step, listed under its Decisions.

8. **Assets.** Each asset in a choice's `assets` with `enable: now` adds an enable step (`E-enable-asset`) after the step that builds its layer; when that step is F1 or F2, right after F3 (F1 to F3 stay the first three rows). `later` adds the enable step after U1. `no` adds nothing. *Fallback (no `assets` field):* add one `kind: optional` enable row for `git-secret-scan-hooks` right after F3 (F1 to F3 stay the first three rows), so the secret scan has a gated route. The enable step copies the gate from the asset file. If the gate is `user-yes-after-outside-review`, the step stops and asks until that review is recorded. The template never sets or lowers a gate.

9. **Optional and later.** `optional: true` in `formats/layers.json` means a stack may leave the layer out without a gap; it does not make a chosen layer's step skippable. A chosen step is `kind: core` unless its choice says `when: optional` (the user may skip it) or `when: later` (placed in upkeep, kept in the plan).

10. **Upkeep always last.** `U1` closes every plan; `later` steps follow it.

## Checks on the finished plan

Before the plan is shown to the user:
- F1, F2 and F3 are the first three rows, in order; `S-secure`, `S-rehearse-change` and U1 are present; U1 is the last core row and only `later` rows follow it;
- phase numbers match rule 2 (foundation 0, build 1, move and live 2, upkeep 3), and move steps exist only with two environments;
- every `requires` names a plan number that exists, and there are no cycles;
- every chosen layer is built by the step the rule 3 table names, every undecided layer has a decision (its own step, or listed in its building step), and no skipped layer has a step; a parent layer (rule 3) counts as decided and built through its children;
- the backup drill (or `S-decide-backup`) comes before the first data step, except the "just after" case of rule 5, which the drill's `why` must name;
- every `glue-missing` and `custom-work` gap has a step or a `GAPS.md` row;
- every enable row from rule 8 is present;
- each row has a `why`.

The user reads the plan and says yes before `tracking/checkpoints.yaml` is generated. A later change to the plan (a decision that adds a step, a reorder, a fix) is a guide proposal (`tracking/guide-proposals/README.md`, target this build): one diff covering the plan rows, the filled step files, the checkpoint rows and the plan's spec hash. The user applies it; the agent never writes `guide/`.

Basis: design v0.1 section 3.4, built on the source-pattern review's **keep** verdicts for the guide's principles (backup before data, restore-tested backups, rehearse first) and its finding that order and phase belong to the stack spec, not to entries (review section 5, gaps for build order, approval tier and assets). Field names follow stack-spec format 0.2 and the entry fields `holds_data` and `requires`.
