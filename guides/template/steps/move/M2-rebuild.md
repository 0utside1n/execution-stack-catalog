---
id: "M2"
title: "Rebuild on the live host from the build repo, with restored data"
phase: move
kind: core
layers: []
entries: []
decisions: []
requires: [M1]
adds_data: true
assets: []
tier_max: C
level: {recommended: 2, highest: 2}
template: {id: "M2", version: "0.2.5"}
basis: "the source-pattern review keep: patterns backups-and-restore, keys-and-passwords; milestone 2.2 structure"
---

# Rebuild on the live host from the build repo, with restored data

## Goal

A written recipe in the build rebuilds the live host's stack from scratch. The live host has fresh secrets, data restored from backup, and its own backups that it cannot delete. The rebuild has been timed.

## Before you start

- M1 done. The latest build-phase backup is fresh.

## Decisions

None (backup storage for the live host may reuse the build-phase choice, with new keys).

## Steps

1. (B) The live host gets the build by pulling it from the build repo; nobody edits the live copy in place.
2. (C) The user creates **fresh** secret values for the live host and puts them in its private store. Values are never copied from the build phase.
3. (C) The user creates new backup keys for the live host (add-only on the host, full key in the password manager only).
4. (B) Restore data from the build-phase backup into the scratch area, check it, then (C) the user moves it into place.
5. (B) Start the stack; check each service with one real use.
6. (B) Schedule the live host's own backups and their heartbeat.
7. (C) The user creates a throwaway host (it may cost a little; the user picks it). If selecting a host distribution with LTS releases, choose a supported LTS of the chosen distro. Match the live host's distribution, release and relevant compatibility where needed to rehearse the recipe; record differences and do not claim that a different release proves the live one. (B) The agent follows the recipe on it end to end and times it. (C) The user destroys the throwaway host after.

## Checkpoint

The user verifies:
- [ ] Each service has a fresh live snapshot. Evidence: `TEST-LOG.md`.
- [ ] The live host's key cannot delete backups. Evidence: `TEST-LOG.md`.
- [ ] A restore from the live backup matched. Evidence: `TEST-LOG.md`.
- [ ] The rebuild drill worked, with its time. Evidence: `TEST-LOG.md`.
- [ ] The recipe holds no secret (scan clean). Evidence: `TEST-LOG.md`.

## Undo

Stop the live stack. The build-phase stack is still running and untouched.

## Common problems

- **A service starts with old secrets.** A value was copied, not created fresh. Rotate it.

## Stop and ask

The fixed list, and:
- any backup credential would land in the build, tracking or a message;
- the full backup key would be stored on the host;
- the recipe would run anything as admin that the user has not read.

## Records

`TEST-LOG.md`, stack README (rebuild recipe), `DATA-MAP.md` if locations changed.

## Assets

None.

## Status

Library step, never run as written.
