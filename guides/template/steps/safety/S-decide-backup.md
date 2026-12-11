---
id: "S-decide-backup"
title: "Decide how this stack is backed up"
phase: build
kind: core
layers: []
entries: []
decisions: [backup]
requires: [F3]
adds_data: false
assets: []
tier_max: C
level: {recommended: 2, highest: 2}
template: {id: "S-decide-backup", version: "0.3.0"}
basis: "the source-pattern review keep: principle 8 and pattern backups-and-restore; selection rule 5 (spec check backup-present)"
---

# Decide how this stack is backed up

## Goal

The spec has no backup choice, but the next step adds data. This step makes the choice, so `S-backup-restore-drill` can follow.

## Before you start

- The spec's `backup-present` check names the reason. Read it with the user.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| backup | undecided | Tool and storage place. "The hosted service's own export" can be a valid answer for hosted pieces; it still needs a restore test |

Follow `decision-points.md`.

## Steps

1. (A) List every piece that will hold data, and how each can be exported or dumped.
2. (B) Present the backup options from the catalog (`decision-points.md`), including where backups would be stored.
3. (C) The user decides. If the user decides not to back up a piece, the reason is written down.
4. (B) Update `stack-spec.json` and `.esc/build.json`, and write a guide proposal that adds `S-backup-restore-drill` before the first data step (`decision-points.md` step 5).
5. (C) The user applies the proposal to `guide/`.

## Checkpoint

The user verifies:
- [ ] A `DECISIONS.md` row for backup, Decided. Evidence: the row.
- [ ] The user applied the proposal: the plan holds the backup drill before the first data step, or a written reason for each piece left out. Evidence: `plan.yaml` `local_edits`.

## Undo

A later decision row can change the choice.

## Common problems

- **Only hosted services are used.** Their own export still needs a scheduled copy somewhere else and a restore test.

## Stop and ask

The fixed list, and: the user wants to go on with no backup for a piece that holds data they cannot recreate.

## Records

`DECISIONS.md`, `stack-spec.json`, `.esc/build.json`, a file in `tracking/guide-proposals/`.

## Assets

None.

## Status

Library step, never run as written.
