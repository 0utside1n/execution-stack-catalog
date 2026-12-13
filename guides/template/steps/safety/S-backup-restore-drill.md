---
id: "S-backup-restore-drill"
title: "Backup and restore drill: {{ entry.name }}"
phase: build
kind: core
layers: [backup]
entries: ["{{ choice.entry }}"]
decisions: [backup]
requires: [F3]
adds_data: false
assets: []
tier_max: C
level: {recommended: 2, highest: 2}
template: {id: "S-backup-restore-drill", version: "0.4.0"}
basis: "the source-pattern review keep: pattern backups-and-restore (add-only keys, restore drills); principle 8; milestone 1.2 structure"
---

# Backup and restore drill: {{ entry.name }}

## Goal

Copies of the stack's data are encrypted and stored away from the machine. The machine can add to them but cannot remove them, and pulling one back into the scratch area has been done once, successfully.

## Before you start

- F3 done. The data that this backup will cover exists, or is about to (selection rule 5).
- The user has chosen where backups are stored (somewhere other than the machine itself, and preferably with another provider). If not, decide it here.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| backup | {{ choice.entry }} | Tool, storage place, retention |

## Steps

1. (C) The user sets up the storage place with **two separate keys**. One can only add, and the machine will use it. The other can also delete, and stays with the user. Both keys and the backup password are saved in the password manager, which holds the master copy of each; the delete-capable key is saved nowhere else. Pattern: backups that the machine cannot delete.
2. (C) The user puts working copies of the add-only key and the backup password into the private store, one file each, so scheduled backups can run. These are the only copies outside the password manager.
3. (B) Add backup and restore jobs that are off by default (switched on only when run on purpose). The backup job reads data read-only and writes only to the storage place. The restore job writes only to the scratch area. **Check** the tool's docs for each command.
4. (B) Databases are dumped with their own tool while they run; a running database's folder is never copied as files. Apps with their own export use it.
5. (B) Take the first backup: one tagged snapshot per service. Note each snapshot's ID for line 7.
   Expect: the snapshot list shows one new snapshot for each service, each with its own tag
   Gate: every service that holds data has a snapshot before line 6
6. (C) The user tries once, by hand, to delete a snapshot with the machine's key. It must be refused. If the store only hides deleted files, check the hidden copy is still there.
7. (B) Restore drill: restore one service's snapshot **by the ID noted at line 5** into the scratch area, never by "latest": once several services are backed up, "latest" can pick another service's snapshot. (C) The user compares by name and size. For a database, start a throwaway copy on an internal network with no ports, read row counts, then stop it and empty the scratch area.
   Gate: the restored copy holds every path the snapshot lists, before the backup counts (R-ESC-10)
8. (A) Confirm that a wrong password cannot read the backup.
9. (B) Schedule backups: before every risky change, and on a regular timer once the stack runs. A heartbeat after each success lets a missed backup raise an alert.
10. (B) Until the build has a private remote, the backup includes the build repo itself.

## Checkpoint

The user verifies:
- [ ] Each service has its own labelled snapshot. Evidence: `TEST-LOG.md`.
- [ ] Restored files agree with the originals on names and sizes. Evidence: `TEST-LOG.md`.
- [ ] The backup stays unreadable with the wrong password. Evidence: `TEST-LOG.md`.
- [ ] The user's deletion attempt with the machine's key was refused. Evidence: `TEST-LOG.md`.
- [ ] The delete-capable key exists only in the password manager. The add-only key and the backup password exist in the password manager and, as working copies, in the private store, and nowhere else. Evidence: user confirmed.
- [ ] No backup or restore job is switched on by default, and none can write to live data. Evidence: `TEST-LOG.md`.

## Undo

Remove the jobs and their settings. The stored backups stay; deleting them is the user's own Tier C action with the full key.

## Common problems

- **The add-only key can delete.** The storage place's permissions are wrong. Stop; fix them before relying on any backup.
- **A database restore is empty.** The dump ran against a stopped or wrong database. Check the dump job first.

## Stop and ask

The fixed list, and:
- the backup password or a storage key is about to be written into the build, a tracking row or a chat message;
- someone proposes storing the delete-capable key in the private store;
- deleting with the machine's key succeeds;
- a restore is aimed anywhere but the scratch area;
- the restored copy differs from the original.

## Records

`DECISIONS.md`: backup tool, place, retention. `TEST-LOG.md`: every check above. Stack README: what each service backs up. `DATA-MAP.md` if it changed. Record the latest `last_restore_test` for the service/snapshot in `DATA-MAP.md` with date, who performed the verification, the actual result (`pass`, `fail`, `skipped`, `not-run`) and the linked `TEST-LOG.md` row. Preserve previous attempts in the test log; a failed or omitted attempt never counts as a restore pass. A pass needs the exact snapshot and the scratch-area comparison evidence from line 7. No restore or other action is authorized by the record itself.

## Assets

None.

## Status

Library step, never run as written. Retention numbers are the user's choice; none is suggested here.
