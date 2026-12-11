---
id: "F1"
title: "Prepare and decide"
phase: foundation
kind: core
layers: []
entries: []
decisions: [model-access, credentials]
requires: []
adds_data: false
assets: []
tier_max: C
level: {recommended: 1, highest: 2}
template: {id: "F1", version: "0.3.0"}
basis: "the source-pattern review rework: milestone 0.1 (sound structure; one machine's figures removed); keep: principles P1, P7, P13"
---

# Prepare and decide

## Goal

The user's own accounts are ready and protected, any spending has a hard cap, the private store has a place, and the first decisions are written down. Nothing is installed yet.

## Before you start

- The stack spec (`stack-spec.json` and `.md`) exists, and the user has read and said yes to the drafted plan. The build repo does not exist yet: this step's records are draft rows, committed at F2.
- The user has a password manager, or chooses one in this step.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| credentials | only if undecided in the spec | Where secret values live (a password manager is the master copy) |
| model-access | only if undecided in the spec | Which hosted provider, if any. The agent never picks the model or plan |
| model-access (first route) | only if the plan builds an agent before its `model-access` step | Which model and provider the agent uses until that step. The user picks it |

Follow `decision-points.md`.

## Steps

1. (A) Read the spec's `checks` and `gaps` with the user; list every account the stack needs. Pattern: P2.
2. (C) The user turns on two-factor sign-in or passkeys for the password manager and each account. Pattern: P1.
3. (C) The user sets a hard spending cap on every paid account that offers one, and notes any account that has none. Pattern: P7.
4. (C) The user turns on disk encryption on each machine in the build, with the recovery key in the password manager, or writes why it stays off. **Check** the operating system's own docs.
5. (A) If an older install of any chosen piece exists, list what it left behind (folders, services, ports). (C) The user backs it up and removes it. **Check** each tool's uninstall docs.
6. (B) Write two short notes as draft `DECISIONS.md` rows: what the user is protecting from what, and which kinds of data may go to which outside provider.
7. (C) The user picks where the private store will be: a folder outside any repository.
8. (C) If the plan builds an agent (agent workspace or chat client) before its `model-access` step, the user picks the agent's first model route: which model and provider it uses until that step, or no model until then. A new provider account goes through steps 2 and 3 before it is used. (B) Write it as a draft `DECISIONS.md` row. The agent never picks the model or plan. Pattern: P2.

## Checkpoint

The user verifies:
- [ ] Two-factor or passkeys on the password manager and every account. Evidence: user confirmed, date, in `TEST-LOG.md`.
- [ ] Spending caps set or their absence written down. Evidence: `DECISIONS.md` row.
- [ ] Disk encryption on, or the reason written. Evidence: `DECISIONS.md` row.
- [ ] Old installs backed up and removed, or confirmed absent. Evidence: `TEST-LOG.md`.
- [ ] Both notes written. Evidence: `DECISIONS.md` rows.
- [ ] The agent's first model route is written, when step 8 applies. Evidence: `DECISIONS.md` row.

## Undo

Nothing is installed. Decisions can be revised with a new `DECISIONS.md` row.

## Common problems

- **A provider has no hard cap.** Use a prepaid balance or a separate key with the lowest limit the provider offers; write it down.
- **The old install's leftovers are unclear.** Stop and ask; do not delete by guesswork.

## Stop and ask

The fixed list (`safeguards/stop-and-ask.md`), and:
- the uninstall would remove folders the user did not expect;
- a paid account has no cap and no prepaid option.

## Records

Draft rows, committed at F2: `DECISIONS.md` (credentials, model access, first model route, threat note, data note, disk encryption, caps) and `TEST-LOG.md` (account checks).

## Assets

None.

## Status

Library step, never run as written. Every tool-specific command is a **Check** until a build confirms it.
