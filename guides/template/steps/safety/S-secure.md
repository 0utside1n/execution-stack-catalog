---
id: "S-secure"
title: "Secure what runs"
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
template: {id: "S-secure", version: "0.2.4"}
basis: "the source-pattern review rework: milestone 1.3 (sound structure; product-specific commands left out); keep: patterns keys-and-passwords, networking; rework: safety (owner rule left out)"
---

# Secure what runs

## Goal

The first running service passes a security review: it listens only locally or on the private network, holds no key in plain text, its agents are fenced to their own workspace with an explicit tool list, and any built-in security audit is clean or every finding is explained.

## Before you start

- The first running service is up, and its backup step is done if it comes first (selection rule 5).
- Read `guide/safeguards/safety.md`.

## Decisions

| Choice | What to decide |
|---|---|
| Sandbox | Whether the agent platform runs tools in a sandbox, with the trade-off written down |
| Tool list | Which tools each agent gets; no shell until a step needs it |

## Steps

1. (A) List every listening address for the stack's services. Nothing may listen on all addresses or a public one. Pattern: P6.
2. (A) Run the service's own security audit, if it has one; list every finding. **Check** its docs.
3. (C) Move every key out of plain-text configuration into the secret delivery chosen at F3. The user enters values through the tool's own prompt; the agent only names them. Then audit again.
4. (B) Fence each agent to its own workspace, and give it an explicit tool list. An agent that reads untrusted text gets no tool that writes, sends or runs commands.
5. (B) Keep the service's configuration source and agent instructions in the build repo; the user applies them to the live service.
6. (B) Take a fresh backup.

## Checkpoint

The user verifies:
- [ ] No service listens on all addresses or a public address. Evidence: `TEST-LOG.md`.
- [ ] Every audit finding is fixed or explained. Evidence: `TEST-LOG.md`, `GAPS.md`.
- [ ] No key in plain text: asking the agent for its key reveals nothing, and a secret scan of the build is clean. Evidence: `TEST-LOG.md`.
- [ ] An agent's read outside its workspace fails. Evidence: `TEST-LOG.md`.
- [ ] A fresh backup exists. Evidence: `TEST-LOG.md`.

## Undo

Each change is one commit; revert it and restore the backup taken before it.

## Common problems

- **The service needs an environment variable, not a file.** Use its file-path variant if it has one; otherwise a per-service settings file inside the private store, never a shared one.

## Stop and ask

The fixed list, and:
- any output shows a key: stop, do not repeat it, tell the user to rotate it;
- a finding asks to change listening addresses, sign-in or network settings.

## Records

`TEST-LOG.md`, `GAPS.md`, `DECISIONS.md` (sandbox and tool lists).

## Assets

None.

## Status

Library step, never run as written.
