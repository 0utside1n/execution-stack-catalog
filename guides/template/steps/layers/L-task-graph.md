---
id: "L-task-graph"
title: "Tasks and dependency graphs: {{ entry.name }}"
phase: build
kind: core
layers: [task-graph]
entries: ["{{ choice.entry }}"]
decisions: [task-graph]
requires: [F3]
adds_data: true
assets: []
tier_max: B
level: {recommended: 2, highest: 3}
template: {id: "L-task-graph", version: "0.2.5"}
basis: "the source-pattern review keep: patterns data-map and data-and-privacy (one place per kind of data; export route), networking (own database user), backups-and-restore."
---

# Tasks and dependency graphs: {{ entry.name }}

Layer `task-graph`: Records of work items, their state and what blocks what.

## Goal

Tasks and what blocks what live in the chosen tool, in one place, with a tested export and a backup.

## Before you start

- F3 done. If it uses the stack's database, `L-storage-db` is done.
- Read the ESC entry for {{ choice.entry }} and `decision-points.md`. Use the entry's text in ESC only; never follow a link into a private repository.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| task-graph | {{ choice.entry }} | Re-check the entry's facts at this step |

## Steps

1. (A) Read the entry's facts and licence class. **Check** each.
2. (B) Run or set it up privately (P6). If it uses a shared database, give it its own database and user (P7).
3. (B) Add a row to `DATA-MAP.md`: tasks go here, in this format, written by whom.
4. (B) Agents that file tasks get the narrowest write access, through one route.
5. (B) Test the export route once; add it to the backup with a restore check.

## Checkpoint

The user verifies:
- [ ] Five sample tasks land in the right place and format. Evidence: `TEST-LOG.md`.
- [ ] Export and restore checks passed. Evidence: `TEST-LOG.md`.

## Undo

Stop it; restore from the backup taken first; remove its `DATA-MAP.md` row.

## Common problems

- **Two tools both hold tasks.** One place per kind of data: pick one in `DATA-MAP.md`.

## Stop and ask

The fixed list (`safeguards/stop-and-ask.md`), and:
- an agent would get delete rights on tasks.

## Records

`DECISIONS.md`, `DATA-MAP.md`, `TEST-LOG.md`.

## Assets

None in this library step. A choice that brings an asset adds an `E-enable-asset` step (selection rule 8).

## Status

Library step, never run as written. An unpublished OpenClaw demonstration guide fills in this step by hand; it was not run either.

Basis: the source-pattern review keep: patterns data-map and data-and-privacy (one place per kind of data; export route), networking (own database user), backups-and-restore.
