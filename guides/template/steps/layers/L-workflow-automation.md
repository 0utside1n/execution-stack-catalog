---
id: "L-workflow-automation"
title: "Workflow automation: {{ entry.name }}"
phase: build
kind: core
layers: [workflow-automation]
entries: ["{{ choice.entry }}"]
decisions: [workflow-automation]
requires: [F3]
adds_data: true
assets: []
tier_max: C
level: {recommended: 2, highest: 2}
template: {id: "L-workflow-automation", version: "0.3.0"}
basis: "the source-pattern review keep: patterns glue (reuse first; workflow exports without credentials), keys-and-passwords, backups-and-restore; principle 4."
---

# Workflow automation: {{ entry.name }}

Layer `workflow-automation`: Triggers, schedules and glue between services without (or with little) code.

## Goal

The chosen workflow tool runs privately, its credentials are kept in the tool's own store or the private store, its workflows are exported to the build repo without credentials, and its data is backed up.

## Before you start

- F3 done. The services its first workflow will use are running.
- Read the ESC entry for {{ choice.entry }} and `decision-points.md`. Use the entry's text in ESC only; never follow a link into a private repository.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| workflow-automation | {{ choice.entry }} | Re-check the entry's facts at this step |

## Steps

1. (A) Read the entry's facts, licence class and the tool's docs for this version. **Check** each.
2. (B) Run it with the F3 layout, pinned, private (P6). If it is hosted, write what it can reach.
3. (C) The user creates its admin sign-in and enters every connection credential in the tool's own store; one narrow credential per connection.
4. (B) Build the first workflow from the tool's existing integrations before any custom code (P4).
5. (B) Export each workflow to the build repo **without credentials**; check the export holds none.
6. (B) Add its data to the backup; run a restore check. Add a heartbeat for scheduled workflows.

## Checkpoint

The user verifies:
- [ ] The first workflow ran once on real input. Evidence: `TEST-LOG.md`.
- [ ] Exported workflows in the build hold no credentials (scan clean). Evidence: `TEST-LOG.md`.
- [ ] A restore check passed. Evidence: `TEST-LOG.md`.

## Undo

Disable the workflow, revoke its credentials, restore the tool's data from the backup taken first.

## Common problems

- **A workflow fails silently.** Every workflow needs an error path that alerts (`L-monitoring`).

## Stop and ask

The fixed list (`safeguards/stop-and-ask.md`), and:
- a workflow would send messages outside, spend money or delete data without a person's yes.

## Records

`DECISIONS.md`, `TEST-LOG.md`, `DATA-MAP.md`, build repo exports.

## Assets

None in this library step. A choice that brings an asset adds an `E-enable-asset` step (selection rule 8).

## Status

Library step, never run as written. An unpublished OpenClaw demonstration guide fills in this step by hand; it was not run either.

Basis: the source-pattern review keep: patterns glue (reuse first; workflow exports without credentials), keys-and-passwords, backups-and-restore; principle 4.
