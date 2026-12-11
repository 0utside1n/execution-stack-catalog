---
id: "L-storage-db"
title: "Databases and object storage: {{ entry.name }}"
phase: build
kind: core
layers: [storage-db]
entries: ["{{ choice.entry }}"]
decisions: [storage-db]
requires: [F3]
adds_data: true
assets: []
tier_max: C
level: {recommended: 2, highest: 2}
template: {id: "L-storage-db", version: "0.3.0"}
basis: "the source-pattern review keep: patterns networking (own database and user per app; no published port), backups-and-restore (dump while running, restore check), images-and-pinning, rollback (rehearse database updates)."
---

# Databases and object storage: {{ entry.name }}

Layer `storage-db`: Where structured data and files live.

## Goal

The chosen database or object store runs privately, each app has its own database and user, nothing reaches it from outside, and a dump-and-restore check has passed.

## Before you start

- F3 done. The backup step comes just before or after (selection rule 5).
- Read the ESC entry for {{ choice.entry }} and `decision-points.md`. Use the entry's text in ESC only; never follow a link into a private repository.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| storage-db | {{ choice.entry }} | Re-check the entry's facts at this step |

## Steps

1. (A) Read the entry's facts and this version's docs. **Check** each.
2. (B) Run it with the F3 layout, pinned; it publishes no port; only the services that need it share its network (P6, P7).
3. (C) The user creates the admin password and one password per app as files in the private store. (B) The agent writes an init script that creates one database and one user per app, with rights only on its own database, reading each password from its secret file inside the container; the agent never sees a value.
4. (B) Add a dump job using the database's own dump tool while it runs; never copy its data folder as files.
5. (B) Restore check: restore the newest dump into a throwaway copy on an internal network, read row counts, then remove it.
6. (B) Version updates follow `S-rehearse-change`: they may migrate data.

## Checkpoint

The user verifies:
- [ ] Each app connects with its own user and cannot read another app's database. Evidence: `TEST-LOG.md`.
- [ ] No published port. Evidence: `TEST-LOG.md`.
- [ ] Dump and restore check passed. Evidence: `TEST-LOG.md`.

## Undo

Stop it and restore its data from the backup taken first.

## Common problems

- **A restored dump is empty or old.** The dump job pointed at the wrong database or failed silently; add its heartbeat.

## Stop and ask

The fixed list (`safeguards/stop-and-ask.md`), and:
- a version update would migrate data that has not been rehearsed on a copy.

## Records

`DECISIONS.md`, `DATA-MAP.md`, `TEST-LOG.md`, stack README.

## Assets

None in this library step. A choice that brings an asset adds an `E-enable-asset` step (selection rule 8).

## Status

Library step, never run as written. An unpublished OpenClaw demonstration guide fills in this step by hand; it was not run either.

Basis: the source-pattern review keep: patterns networking (own database and user per app; no published port), backups-and-restore (dump while running, restore check), images-and-pinning, rollback (rehearse database updates).
