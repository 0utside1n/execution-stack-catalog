---
id: "L-coding-agent"
title: "Coding agents: {{ entry.name }}"
phase: build
kind: core
layers: [coding-agent]
entries: ["{{ choice.entry }}"]
decisions: [coding-agent]
requires: [F1]
adds_data: false
assets: []
tier_max: C
level: {recommended: 2, highest: 2}
template: {id: "L-coding-agent", version: "0.3.0"}
basis: "the source-pattern review keep: AGENTS.md (rework: generic R-ESC rules), levels-and-tiers, safety; layered agent safety (permissions, sandbox, guard) catalogued as assets with gates (claude-code-bash-guard, git-secret-scan-hooks); built inside F2 (selection rule 3)."
---

# Coding agents: {{ entry.name }}

Layer `coding-agent`: Agents that write and run code in a repo or terminal for the user.

## Goal

The coding agent that builds the stack runs inside its safeguards: the build's `AGENTS.md`, its own settings preset, no access to the private store, and any guard enabled only through its gate.

## Before you start

- F2 follows this pattern.
- Read the ESC entry for {{ choice.entry }} and `decision-points.md`. Use the entry's text in ESC only; never follow a link into a private repository.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| coding-agent | {{ choice.entry }} | Re-check the entry's facts at this step |

## Steps

1. (A) Read the entry's facts and the agent's current docs: permission settings, sandbox, hooks, which instruction file it reads. **Check** each.
2. (C) The user signs in and chooses its plan.
3. (C) The agent drafts its own instruction file (agent-specific notes only, pointing at `AGENTS.md`); the user reads it and places it.
4. (C) The agent drafts a settings preset for the build's level: no bypass or fully automatic mode; deny reads of the private store; protect `guide/`, `AGENTS.md` and its own settings. The user reviews it and places it; the agent never edits its own settings. Such a preset is not a catalogued asset yet.
5. (B) Offer the guard and scanner assets with their gates (`E-enable-asset`).
6. (C) Self-test on the user's word: the private-store test of F2 step 7, and one harmless command the preset should block, which must be refused with a reason.

## Checkpoint

The user verifies:
- [ ] The self-test passed. Evidence: `TEST-LOG.md`.
- [ ] Its settings preset matches the level. Evidence: build repo file.

## Undo

Remove its settings preset; uninstall per its docs.

## Common problems

- **Settings syntax changes between versions.** Read that version's docs; record any change in `GAPS.md`.

## Stop and ask

The fixed list (`safeguards/stop-and-ask.md`), and:
- a setting would turn off approvals or the sandbox;
- a guard would be enabled without its gate.

## Records

`DECISIONS.md`, `TEST-LOG.md`, `GAPS.md`.

## Assets

None in this library step. A choice that brings an asset adds an `E-enable-asset` step (selection rule 8).

## Status

Library step, never run as written. An unpublished OpenClaw demonstration guide leaves this layer undecided and decides it in F2, so it does not use this step; it was not run either.

Basis: the source-pattern review keep: AGENTS.md (rework: generic R-ESC rules), levels-and-tiers, safety; layered agent safety (permissions, sandbox, guard) catalogued as assets with gates (claude-code-bash-guard, git-secret-scan-hooks); built inside F2 (selection rule 3).
