---
id: "S-rehearse-change"
title: "Rehearse a change and its way back"
phase: build
kind: core
layers: []
entries: []
decisions: []
requires: [S-secure]
adds_data: false
assets: []
tier_max: B
level: {recommended: 2, highest: 2}
template: {id: "S-rehearse-change", version: "0.3.0"}
basis: "the source-pattern review keep: pattern rollback and principle 8; rework: milestone 1.4 (sound structure; one machine's figures removed)"
---

# Rehearse a change and its way back

## Goal

The user has seen a bad change fail and be rolled back, and knows how long it takes. Every later risky change follows the same routine.

## Before you start

- `S-secure` done and a fresh backup exists.

## Decisions

None.

## Steps

The routine for any risky change (a version update, a settings change, a new plugin or skill, a data migration, a network change):
1. (B) Back up the services the change touches and note their current versions and digests.
2. (B) Commit the build, so the old settings are one commit away.
3. (B) Write the undo in plain words before making the change.
4. (B) Make one change only. Check it with one real use.
5. (B) If it breaks: restore the old settings from git and the old version. If data was migrated, restore the matching backup too; going back a version does not undo a migration.

The rehearsal:
6. (B) Make a deliberate, harmless bad change to one service: on a copy of the service where one exists (P9), otherwise a visible, easily reversed setting on the real one, with the user watching. Watch it fail. Roll back with the routine. Confirm it works again, and time it.
7. (B) For a database service, rehearse on a copy first: restore the latest backup into the scratch area, run the old version then the new one against it. The time taken is the downtime estimate.

Changes that could lock the user out (firewall, SSH, private network): the agent drafts each command and its reversal, and the user is the one who runs them, with a second session or the provider's console open.

## Checkpoint

The user verifies:
- [ ] A deliberate bad change was rolled back and the service works again. Evidence: `TEST-LOG.md` with the time taken.
- [ ] The stack README's rollback steps match what was actually done. Evidence: README diff.

## Undo

Nothing to undo; the rehearsal ends with the service as it was.

## Common problems

- **The rollback needed data too.** The change migrated data. Note it in the README: that kind of change needs a restore, not only a version change.

## Stop and ask

The fixed list, and: a restore would overwrite anything newer than the backup.

## Records

`TEST-LOG.md`, stack README (rollback section).

## Assets

None.

## Status

Library step, never run as written.
