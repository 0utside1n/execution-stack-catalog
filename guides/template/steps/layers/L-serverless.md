---
id: "L-serverless"
title: "Serverless platforms: {{ entry.name }}"
phase: build
kind: core
layers: [serverless]
entries: ["{{ choice.entry }}"]
decisions: [serverless]
requires: [F3]
adds_data: false
assets: []
tier_max: C
level: {recommended: 2, highest: 2}
template: {id: "L-serverless", version: "0.2.4"}
basis: "No retained source pattern covers serverless platforms directly. Rests on the kept patterns keys-and-passwords (secrets only in the platform's store), networking (private by default), images-and-pinning (pin versions) and backups-and-restore."
---

# Serverless platforms: {{ entry.name }}

Layer `serverless`: Run code on demand without managing a server (e.g. Workers, Lambda).

## Goal

Code runs on the chosen serverless platform under the user's account, with secrets only in the platform's secret store, nothing public that should not be, pinned dependencies, and a spending limit.

## Before you start

- F3 chose the serverless project layout.
- Read the ESC entry for {{ choice.entry }} and `decision-points.md`. Use the entry's text in ESC only; never follow a link into a private repository.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| serverless | {{ choice.entry }} | Re-check the entry's facts at this step |

## Steps

1. (A) Read the entry's facts: free-tier limits, what happens at a limit (stop or bill), regions, data residency. **Check** each.
2. (C) The user creates the account and project, protects the account, and sets a spending limit or confirms the free tier cannot bill.
3. (B) Pin the platform's runtime version and every dependency; keep a lock file in the build repo.
4. (C) The user puts secrets into the platform's secret store; the agent names them only. Deploys are run by the user or by the repository's CI; the agent never holds a deploy token or a token that can read the secret store.
5. (B) Every endpoint needs sign-in or is private unless the user decides otherwise; write each endpoint and who can call it.
6. (B) Anything it stores goes in `DATA-MAP.md`, with an export and a restore test.

## Checkpoint

The user verifies:
- [ ] One request works end to end. Evidence: `TEST-LOG.md`.
- [ ] An unauthenticated call to a private endpoint is refused. Evidence: `TEST-LOG.md`.
- [ ] The spending limit or free-tier stop is confirmed. Evidence: user confirmed.

## Undo

Roll back to the previous deployment with the platform's own command; revoke the project's tokens if needed.

## Common problems

- **A free tier silently starts billing.** Confirm what happens at the limit before deploying.

## Stop and ask

The fixed list (`safeguards/stop-and-ask.md`), and:
- an endpoint would be public;
- the platform could bill without a cap.

## Records

`DECISIONS.md`, `DATA-MAP.md`, `TEST-LOG.md`, stack README.

## Assets

None in this library step. A choice that brings an asset adds an `E-enable-asset` step (selection rule 8).

## Status

Library step, never run as written. No worked example in ESC chooses this layer yet; treat every line as untested until a build records it.

Basis: No retained source pattern covers serverless platforms directly. Rests on the kept patterns keys-and-passwords (secrets only in the platform's store), networking (private by default), images-and-pinning (pin versions) and backups-and-restore.
