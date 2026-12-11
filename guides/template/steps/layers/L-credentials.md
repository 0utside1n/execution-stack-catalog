---
id: "L-credentials"
title: "Credentials and secrets: {{ entry.name }}"
phase: build
kind: core
layers: [credentials]
entries: ["{{ choice.entry }}"]
decisions: [credentials]
requires: [F2]
adds_data: false
assets: []
tier_max: C
level: {recommended: 2, highest: 2}
template: {id: "L-credentials", version: "0.3.0"}
basis: "the source-pattern review keep: pattern keys-and-passwords (three groups of secrets; one file per secret; values never seen by the agent; rotation); principle 13."
---

# Credentials and secrets: {{ entry.name }}

Layer `credentials`: Where keys and tokens live and how they are rotated.

## Goal

Every secret has one home: the password manager as the master copy, and one file per secret in the private store for services that need it. The agent knows names only.

## Before you start

- F2 done (the private store exists).
- Read the ESC entry for {{ choice.entry }} and `decision-points.md`. Use the entry's text in ESC only; never follow a link into a private repository.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| credentials | {{ choice.entry }} | Re-check the entry's facts at this step |

## Steps

1. **Floor check** (A): for each chosen entry that lists `floors` (for example a secret scanner), run each floor's check and compare the result with its `min` (step-format.md section 2a). Below the minimum: stop and ask. A check that cannot run is a Check, not a pass.
   Gate: every floor is met or the user has decided what to do, before line 2
2. (A) List the stack's secrets in three groups: never on a machine (password manager master password, recovery codes, provider sign-ins, the full backup key); needed by running services (provider keys, database passwords, tokens, the add-only backup key); agents' own access (one token per agent, read-only first).
3. (C) The user creates each value and stores it in the password manager; for the second group, also one file each in the private store, readable only by the service that needs it.
4. (B) The agent writes the secret **names** in the stack files and a names-only example; services read secrets from mounted files where they can.
5. (B) Write a rotation schedule for the most exposed keys in the stack README.
6. (A) Check: no value in any tracked file, commit, log or message (secret scan clean).

## Checkpoint

The user verifies:
- [ ] Every named secret exists (checked by name, never by value). Evidence: `TEST-LOG.md`.
- [ ] The secret scan of the build is clean. Evidence: `TEST-LOG.md`.
- [ ] No shared environment file holds several secrets. Evidence: `TEST-LOG.md`.

## Undo

Revoke and recreate any secret; the old file is replaced by the user.

## Common problems

- **A service only reads environment variables.** Use a per-service settings file inside the private store, never a shared one.

## Stop and ask

The fixed list (`safeguards/stop-and-ask.md`), and:
- a value appears anywhere the agent can see it;
- a secret store's tool would be run by the agent.

## Records

Stack README (names, rotation), `TEST-LOG.md`.

## Assets

None in this library step. A choice that brings an asset adds an `E-enable-asset` step (selection rule 8).

## Status

Library step, never run as written. An unpublished OpenClaw demonstration guide fills in this step by hand; it was not run either.

Basis: the source-pattern review keep: pattern keys-and-passwords (three groups of secrets; one file per secret; values never seen by the agent; rotation); principle 13.
