---
id: "L-notes"
title: "Notes and second brain: {{ entry.name }}"
phase: build
kind: core
layers: [notes]
entries: ["{{ choice.entry }}"]
decisions: [notes]
requires: [F3]
adds_data: true
assets: []
tier_max: B
level: {recommended: 2, highest: 3}
template: {id: "L-notes", version: "0.2.4"}
basis: "the source-pattern review keep: patterns data-map, data-and-privacy, backups-and-restore; principle 13 (secrets never in notes)."
---

# Notes and second brain: {{ entry.name }}

Layer `notes`: Human-readable notes, linked pages, personal knowledge.

## Goal

Notes live in the chosen tool or folder, with a written rule for what goes there, a tested export, and a backup.

## Before you start

- F3 done.
- Read the ESC entry for {{ choice.entry }} and `decision-points.md`. Use the entry's text in ESC only; never follow a link into a private repository.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| notes | {{ choice.entry }} | Re-check the entry's facts at this step |

## Steps

1. (A) Read the entry's facts: storage format (plain files or a database), sync, licence. **Check** each.
2. (B) Set it up privately. Plain-file notes in a synced folder still need the backup; sync is not a backup.
3. (B) Add a row to `DATA-MAP.md` for long notes. Secrets, payment details and ID numbers never go in notes.
4. (B) Agents that write notes get one narrow route; agents that read untrusted text do not write notes directly.
5. (B) Test the export; add to the backup with a restore check.

## Checkpoint

The user verifies:
- [ ] A note written by an agent lands in the right place and format. Evidence: `TEST-LOG.md`.
- [ ] Export and restore checks passed. Evidence: `TEST-LOG.md`.

## Undo

Stop the tool; restore its folder or database from the backup taken first.

## Common problems

- **Sync conflicts.** Choose one writer per note folder, or the tool's own conflict handling. **Check** its docs.

## Stop and ask

The fixed list (`safeguards/stop-and-ask.md`), and:
- notes would be shared or published outside the user's devices.

## Records

`DECISIONS.md`, `DATA-MAP.md`, `TEST-LOG.md`.

## Assets

None in this library step. A choice that brings an asset adds an `E-enable-asset` step (selection rule 8).

## Status

Library step, never run as written. An unpublished OpenClaw demonstration guide leaves this layer undecided and decides it in a decision step, so it does not use this step; it was not run either.

Basis: the source-pattern review keep: patterns data-map, data-and-privacy, backups-and-restore; principle 13 (secrets never in notes).
