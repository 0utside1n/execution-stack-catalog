---
id: "L-backup"
title: "Backups and recovery: {{ entry.name }}"
phase: build
kind: core
layers: [backup]
entries: ["{{ choice.entry }}"]
decisions: [backup]
requires: [F3]
adds_data: false
assets: []
tier_max: B
level: {recommended: 2, highest: 3}
template: {id: "L-backup", version: "0.2.5"}
basis: "the source-pattern review keep: pattern backups-and-restore (add-only keys, restore drills), principle 8. Built inside S-backup-restore-drill (selection rules 3 and 5)."
---

# Backups and recovery: {{ entry.name }}

Layer `backup`: Copies kept somewhere else and the way back.

## Goal

What good looks like for the chosen backup tool: encrypted, off the machine, not deletable by the machine, and restored at least once. The steps are in `S-backup-restore-drill`.

## Before you start

- This file is the pattern `S-backup-restore-drill` follows for {{ entry.name }}.
- Read the ESC entry for {{ choice.entry }} and `decision-points.md`. Use the entry's text in ESC only; never follow a link into a private repository.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| backup | {{ choice.entry }} | Re-check the entry's facts at this step |

## Steps

1. (A) Read the entry's facts: encryption, how it supports add-only access, which storage places it can write to. **Check** each against the tool's docs.
2. (A) Confirm the storage place can refuse deletes from the machine's key (a permission-limited key, versioning or object lock, an append-only server, or an offline drive).
3. (B) Then follow `S-backup-restore-drill`.

## Checkpoint

The user verifies:
- [ ] See `S-backup-restore-drill`.

## Undo

See `S-backup-restore-drill`.

## Common problems

- **The tool has no add-only mode.** Use storage that refuses deletes by itself, or choose another tool.

## Stop and ask

The fixed list (`safeguards/stop-and-ask.md`), and:
- the storage place cannot refuse deletes from the machine's key.

## Records

See `S-backup-restore-drill`.

## Assets

None in this library step. A choice that brings an asset adds an `E-enable-asset` step (selection rule 8).

## Status

Library step, never run as written. An unpublished OpenClaw demonstration guide builds this layer inside the backup and restore drill (selection rule 3), not with this step; it was not run either.

Basis: the source-pattern review keep: pattern backups-and-restore (add-only keys, restore drills), principle 8. Built inside S-backup-restore-drill (selection rules 3 and 5).
