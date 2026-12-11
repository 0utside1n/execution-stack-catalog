---
id: "G-glue"
title: "Glue: {{ gap.what }}"
phase: build
kind: core
layers: []
entries: []
decisions: []
requires: []
adds_data: false
assets: []
tier_max: C
level: {recommended: 2, highest: 2}
template: {id: "G-glue", version: "0.3.0"}
basis: "the source-pattern review keep: pattern glue (reuse before build, simplest glue first); principle 4; selection rule 7"
---

# Glue: {{ gap.what }}

## Goal

Two chosen pieces that the spec says do not connect by themselves ({{ gap.between }}) work together, using the simplest connection that exists, with nothing hidden.

## Before you start

- Both ends exist and pass their own checkpoints. An end that would use this glue (for example the monitoring step's phone alerts) closed its checkpoint on a channel that works without it (selection rule 7).

## Decisions

| Choice | What to decide |
|---|---|
| Glue kind | Which of the kinds below, simplest first |

## Steps

1. (A) **Search before building**, and show the user what was found: what each tool already offers (API, webhooks, built-in integrations, import and export); the workflow tool's integrations, if one is chosen; tool servers for assistants (vendor's official ones first, then maintained community ones; check what they can write, not only read); the agent platform's own plugins or skills; vendor examples. Record for each candidate its maintainer, latest release date, licence, and the permissions it asks for.
2. (B) Pick the simplest glue that works, in this order: a direct HTTP call with the narrowest token; a scheduled or event workflow; a tool server for assistants (read-only first, one token per agent); a small adapter service (pinned official base, a health check, no secrets inside the image, backed up and monitored if it holds state); a watched folder with a clear owner, never holding secrets.
3. (B) Glue the agent writes lives in the build repo with a header comment: what it does, why nothing existing worked, how to remove it. It uses the narrowest token, never hard-coded; it fails loudly; it treats outside text as data.
4. (C) Installing third-party code (a plugin, skill or tool server) is the user's yes, after the agent has read the code.
5. (B) The user approves before the glue first runs. Check it with one real use.

## Checkpoint

The user verifies:
- [ ] One real item crosses the connection correctly. Evidence: `TEST-LOG.md`.
- [ ] A broken input fails loudly (an error or alert, not silence). Evidence: `TEST-LOG.md`.
- [ ] Any test an end ran on a stand-in channel passes again through the glue. Evidence: `TEST-LOG.md`.
- [ ] The glue is in the build repo with its header, or the reused integration is recorded. Evidence: commit id.
- [ ] If it holds state, it is in the backup and the monitoring. Evidence: stack README.

## Undo

Remove the glue (its header says how) and revoke its token.

## Common problems

- **A streaming connection stalls behind a proxy.** Turn off the proxy's buffering and compression for that route. **Check** the proxy's docs.

## Stop and ask

The fixed list, and: the glue would need a token that can write, send messages or spend.

## Records

`DECISIONS.md` (glue kind and why), `TEST-LOG.md`, `DATA-MAP.md` if data now flows somewhere new.

## Assets

If the glue is a catalogued asset, enable it through `E-enable-asset` instead.

## Status

Library step, never run as written.
