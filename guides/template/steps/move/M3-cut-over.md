---
id: "M3"
title: "Cut over to the live host"
phase: move
kind: core
layers: []
entries: []
decisions: []
requires: [M2]
adds_data: false
assets: []
tier_max: C
level: {recommended: 2, highest: 2}
template: {id: "M3", version: "0.2.5"}
basis: "the source-pattern review keep: pattern rollback (fallback and one-copy rule); rework: milestone 2.3 (sound structure; product-specific commands left out)"
---

# Cut over to the live host

## Goal

The live host is the one in use. The rehearsal copy is stopped, its tokens are revoked, and it is kept as the way back.

## Before you start

- M2 done and its checks passed.

## Decisions

None.

## Steps

1. (B) Write the rollback steps (how to go back to the rehearsal copy) and walk through them once on paper with the user.
2. (B) Stop the rehearsal copy's services that talk to outside accounts (messaging, email, webhooks) before starting them on the live host. **Only one running copy may answer each outside account.**
3. (C) The user revokes the rehearsal copy's tokens for those accounts and creates new ones for the live host.
4. (B) Start those services on the live host; check each with one real use.
5. (A) Compare versions and data between the two copies.

## Checkpoint

The user verifies:
- [ ] Same versions and data on both copies; new keys on the live host; the old tokens are refused. Evidence: `TEST-LOG.md`.
- [ ] Exactly one copy answers each outside account. Evidence: `TEST-LOG.md`.
- [ ] The live host is reachable only over the private network. Evidence: `TEST-LOG.md`.
- [ ] Rollback steps are written and walked through. Evidence: stack README.

## Undo

Follow the written rollback: stop the live services, issue tokens to the rehearsal copy again, start it.

## Common problems

- **Messages answered twice, or not at all.** Two copies share an account, or neither holds a valid token. Stop one copy.

## Stop and ask

The fixed list, and:
- any outside account would be turned on at the live host while the rehearsal copy still answers it;
- the same version tag now resolves to a digest other than the one recorded.

## Records

`TEST-LOG.md`, stack README, `RESUME.md` (environment now live).

## Assets

None.

## Status

Library step, never run as written.
