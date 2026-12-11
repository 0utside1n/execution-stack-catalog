---
id: "L-chat-client"
title: "Chat and assistant clients: {{ entry.name }}"
phase: build
kind: core
layers: [chat-client]
entries: ["{{ choice.entry }}"]
decisions: [chat-client]
requires: [F3]
adds_data: true
assets: []
tier_max: C
level: {recommended: 2, highest: 2}
template: {id: "L-chat-client", version: "0.3.0"}
basis: "the source-pattern review keep: patterns networking, keys-and-passwords, safety (one copy per outside account); principle 6. The guide's chat-channel milestones were OpenClaw-specific (not carried)."
---

# Chat and assistant clients: {{ entry.name }}

Layer `chat-client`: Where a person talks to a model: vendor apps and alternative front ends.

## Goal

The user can talk to the assistant through the chosen client, signed in safely, reachable only where intended, and with a clear record of where conversations are kept.

## Before you start

- The services the client talks to are running (model access, or the agent workspace).
- Read the ESC entry for {{ choice.entry }} and `decision-points.md`. Use the entry's text in ESC only; never follow a link into a private repository.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| chat-client | {{ choice.entry }} | Re-check the entry's facts at this step |

## Steps

1. (A) Read the entry's facts: where conversations are stored, what the client sends to outside providers, which sign-in it uses. **Check** each against the vendor's docs.
2. (C) The user signs in or creates any account and key the client needs; the agent names the settings only.
3. (B) If the client is self-hosted: listen only locally or on the private network (P6); keys through the secret delivery chosen at F3.
4. (B) If it connects to outside messaging accounts: only one running copy may answer each account. Write which copy that is.
5. (B) Write where conversations are stored, how long, and how to delete one, in `DATA-MAP.md`.
6. (B) If it stores conversations on a host you run, add them to the backup with a restore check.

## Checkpoint

The user verifies:
- [ ] One real conversation works end to end. Evidence: `TEST-LOG.md`.
- [ ] The client is reachable only where intended. Evidence: `TEST-LOG.md`.
- [ ] Conversation storage and deletion are written in `DATA-MAP.md`. Evidence: the row.
- [ ] If stored on your host: a restore check passed. Evidence: `TEST-LOG.md`.

## Undo

Sign out and revoke the client's tokens; stop the self-hosted client and restore its data folder from the backup taken first.

## Common problems

- **Two copies answer one account.** Stop one; revoke its tokens.

## Stop and ask

The fixed list (`safeguards/stop-and-ask.md`), and:
- the client would send conversations to a provider the data note (F1) does not allow.

## Records

`DECISIONS.md`, `DATA-MAP.md`, `TEST-LOG.md`.

## Assets

None in this library step. A choice that brings an asset adds an `E-enable-asset` step (selection rule 8).

## Status

Library step, never run as written. An unpublished OpenClaw demonstration guide builds this layer inside the agent workspace step (merged, rule 3) (selection rule 3), not with this step; it was not run either.

Basis: the source-pattern review keep: patterns networking, keys-and-passwords, safety (one copy per outside account); principle 6. The guide's chat-channel milestones were OpenClaw-specific (not carried).
