---
id: "U1"
title: "Keep it healthy"
phase: upkeep
kind: core
layers: []
entries: []
decisions: []
requires: []
adds_data: false
assets: []
tier_max: C
level: {recommended: 2, highest: 3}
template: {id: "U1", version: "0.2.4"}
basis: "the source-pattern review keep: patterns upkeep, monitoring, images-and-pinning, data-and-privacy; milestone 3.1 structure"
---

# Keep it healthy

## Goal

Routine work happens by itself, an independent check with no AI watches the stack from outside, every new version is announced, and the user's recurring jobs are written in their own calendar and each has been done once.

## Before you start

- Every other core step is done.

## Decisions

| Choice | What to decide |
|---|---|
| Calendar | Where reminders live: the user's own calendar, because a stack that is down cannot remind anyone |

## Steps

**Automatic:** security updates, log rotation, regular encrypted backups with heartbeats, uptime checks, and notices of new versions. No tool updates versions by itself: apps can migrate data on update.

**Independent check:** something outside the stack, with no AI, sees when the stack stops answering (for example a missed check-in) and tells the user.

**The user's routines, with the agent:**

| How often | Job |
|---|---|
| Weekly | Read the independent check and the alerts |
| Monthly | Restore test of one service · OS updates and a restart check · app updates one at a time (back up, rehearse database ones, update, check, record) · prune old images, never data · backup retention with the full key, dry run first · bills against caps |
| Quarterly | Rebuild drill on a throwaway host · review private-network devices and access rules · rotate the most exposed keys · data exports, stored with the backups |
| Twice a year | Host size and cost against measurements · check for a newer ESC template (route A) · re-check open gaps · if there is no private remote, confirm the backup covers the build and its restore worked |

1. (B) Write the routines into the stack README.
2. (C) The user puts each into their own calendar.
3. (B) Do each routine once, with the user, and record it. The parts that are Tier C stay the user's: key rotation, retention with the full backup key, creating and destroying a throwaway host, and anything that costs money.

## Checkpoint

The user verifies:
- [ ] A new-version notice (or a test notice) arrived. Evidence: `TEST-LOG.md`.
- [ ] The independent check alerted when a service was stopped on purpose, and sent a recovery notice. Evidence: `TEST-LOG.md`.
- [ ] The routines are in the calendar and each was done once. Evidence: `SESSION-LOG.md`.

## Undo

Remove calendar entries; the stack is unchanged.

## Common problems

- **Too many alerts.** Each alert must say what to do first. Remove any that never lead to an action.

## Stop and ask

The fixed list, and:
- any tool would update versions automatically;
- an agent would get admin rights on a host to help with upkeep.

## Records

Stack README (routines), `TEST-LOG.md`, `SESSION-LOG.md`.

## Assets

None. Assets with `enable: later` in the spec get their enable steps after this step (selection rule 8).

## Status

Library step, never run as written. Frequencies are a starting point, not a measured schedule.
