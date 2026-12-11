---
id: "L-agent-workspace"
title: "Agent workspaces and runtimes: {{ entry.name }}"
phase: build
kind: core
layers: [agent-workspace]
entries: ["{{ choice.entry }}"]
decisions: [agent-workspace]
requires: [F3]
adds_data: true
assets: []
tier_max: C
level: {recommended: 2, highest: 2}
template: {id: "L-agent-workspace", version: "0.2.5"}
basis: "the source-pattern review keep: patterns safety (read apart from act), keys-and-passwords, data-and-privacy, rollback; principles 1, 6, 7. OpenClaw-specific configuration (openclaw-config.md) is not carried; it belongs to the demo guide."
---

# Agent workspaces and runtimes: {{ entry.name }}

Layer `agent-workspace`: Long-running agents that use tools, keep sessions and act on the person's behalf.

## Goal

The chosen agent platform runs with one agent, fenced to its workspace, with an explicit tool list, keys out of plain text, memory and sessions on a known retention, and its data in the backup.

## Before you start

- F3 done. The backup step comes first or right after (selection rule 5).
- Read the ESC entry for {{ choice.entry }} and `decision-points.md`. Use the entry's text in ESC only; never follow a link into a private repository.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| agent-workspace | {{ choice.entry }} | Re-check the entry's facts at this step |

## Steps

1. (A) Read the entry's facts and the platform's current docs for this version: install, configuration source, where it keeps memory and sessions, its own security audit. **Check** each.
2. (B) Run it with the F3 layout, pinned, listening only locally or on the private network.
3. (C) The user enters provider keys through the platform's own prompt or secret mechanism; the agent names them only.
4. (B) Start with one agent. Give it an explicit tool list; no shell, no write, no send tools until a step needs them. An agent that reads untrusted text never gets those tools.
5. (B) Keep the platform's configuration source and agent instructions in the build repo; the user applies them to the live service.
6. (B) Decide and write memory and session retention, and how to delete an entry (`DATA-MAP.md`).
7. (B) Add its data to the backup; run a restore check.

## Checkpoint

The user verifies:
- [ ] The agent answers one real request. Evidence: `TEST-LOG.md`.
- [ ] Its tool list is explicit and minimal. Evidence: build repo file.
- [ ] A read outside its workspace fails. Evidence: `TEST-LOG.md`.
- [ ] No key in plain text in its configuration. Evidence: `TEST-LOG.md`.
- [ ] A restore check of its data passed. Evidence: `TEST-LOG.md`.

## Undo

Stop it, restore its data folder from the backup taken first, revert the configuration commit.

## Common problems

- **The platform's settings change between versions.** Read that version's docs, not a guide's memory of them; record differences in `GAPS.md`.

## Stop and ask

The fixed list (`safeguards/stop-and-ask.md`), and:
- a plugin, skill or tool server would be installed;
- an agent would get a write, send, shell or money tool.

## Records

`DECISIONS.md` (platform, tool lists, retention), `DATA-MAP.md`, `TEST-LOG.md`, stack README.

## Assets

None in this library step. A choice that brings an asset adds an `E-enable-asset` step (selection rule 8).

## Status

Library step, never run as written. An unpublished OpenClaw demonstration guide fills in this step by hand; it was not run either.

Basis: the source-pattern review keep: patterns safety (read apart from act), keys-and-passwords, data-and-privacy, rollback; principles 1, 6, 7. OpenClaw-specific configuration (openclaw-config.md) is not carried; it belongs to the demo guide.
