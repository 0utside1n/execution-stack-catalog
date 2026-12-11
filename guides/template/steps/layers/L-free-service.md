---
id: "L-free-service"
title: "Free everyday services: {{ entry.name }}"
phase: build
kind: core
layers: [free-service]
entries: ["{{ choice.entry }}"]
decisions: [free-service]
requires: [F2]
adds_data: true
assets: []
tier_max: C
level: {recommended: 2, highest: 2}
template: {id: "L-free-service", version: "0.2.5"}
basis: "No retained source pattern covers free everyday services directly. Rests on the kept patterns data-and-privacy (export route, keep less), keys-and-passwords (narrow tokens) and backups-and-restore."
---

# Free everyday services: {{ entry.name }}

Layer `free-service`: Free accounts used as storage or glue (e.g. code hosting, cloud drives).

## Goal

A free account (code hosting, a cloud drive) is used as storage or glue with a narrow token, a written export route, and no reliance it cannot survive losing.

## Before you start

- F1 done (account protections).
- Read the ESC entry for {{ choice.entry }} and `decision-points.md`. Use the entry's text in ESC only; never follow a link into a private repository.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| free-service | {{ choice.entry }} | Re-check the entry's facts at this step |

## Steps

1. (A) Read the entry's facts: free limits, what the provider may do with the data, whether the free plan can change. **Check** each.
2. (C) The user signs in and creates the narrowest token the stack needs.
3. (B) Write in `DATA-MAP.md` what goes there; private repositories and folders only.
4. (B) Test the export route; if the stack depends on it, add a copy elsewhere (the backup).

## Checkpoint

The user verifies:
- [ ] The narrow token works and a broader action is refused. Evidence: `TEST-LOG.md`.
- [ ] The export route worked once. Evidence: `TEST-LOG.md`.

## Undo

Revoke the token; the data stays in the user's account.

## Common problems

- **The free plan changes.** The export route and the backup copy are the way out.

## Stop and ask

The fixed list (`safeguards/stop-and-ask.md`), and:
- anything would be made public or shared outside the user's own account.

## Records

`DECISIONS.md`, `DATA-MAP.md`, `TEST-LOG.md`.

## Assets

None in this library step. A choice that brings an asset adds an `E-enable-asset` step (selection rule 8).

## Status

Library step, never run as written. No worked example in ESC chooses this layer yet; treat every line as untested until a build records it.

Basis: No retained source pattern covers free everyday services directly. Rests on the kept patterns data-and-privacy (export route, keep less), keys-and-passwords (narrow tokens) and backups-and-restore.
