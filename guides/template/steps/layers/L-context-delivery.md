---
id: "L-context-delivery"
title: "Context delivery: {{ entry.name }}"
phase: build
kind: core
layers: [context-delivery]
entries: ["{{ choice.entry }}"]
decisions: [context-delivery]
requires: [F2]
adds_data: false
assets: []
tier_max: B
level: {recommended: 2, highest: 3}
template: {id: "L-context-delivery", version: "0.2.4"}
basis: "the source-pattern review keep: tracking kit (asset build-tracking-kit), AGENTS.md (rework: read-X-when-Y table), session routine generalised from the start/verify/close skills."
---

# Context delivery: {{ entry.name }}

Layer `context-delivery`: Getting the right rules, files and facts into each session (project files, packets, indexes).

## Goal

Every agent session starts with the right rules and facts and no more: instruction files, the resume note, and a read-X-when-Y table, kept small and current.

## Before you start

- F2 done (the tracking kit and `AGENTS.md` exist).
- Read the ESC entry for {{ choice.entry }} and `decision-points.md`. Use the entry's text in ESC only; never follow a link into a private repository.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| context-delivery | {{ choice.entry }} | Re-check the entry's facts at this step |

## Steps

1. (A) List what each agent in the stack must know at session start, and what it needs only sometimes.
2. (B) Always-loaded files stay short: rules, not history. Anything needed only sometimes goes in a read-X-when-Y table with a pointer.
3. (B) If the chosen entry is a tool (a context index, a packet builder), set it up privately and write what it reads and what it may never read (the private store, secrets).
4. (B) Test: start a fresh session with no chat history; it must say where the build stands from the files alone.

## Checkpoint

The user verifies:
- [ ] A fresh session resumes correctly from the files alone. Evidence: `TEST-LOG.md`.
- [ ] No always-loaded file holds a secret or a private address. Evidence: scan in `TEST-LOG.md`.

## Undo

Revert the instruction-file commit.

## Common problems

- **Instructions drift between agents.** One source per rule; other files point to it.

## Stop and ask

The fixed list (`safeguards/stop-and-ask.md`), and:
- a context tool would read the private store or another person's data.

## Records

`DECISIONS.md`, `TEST-LOG.md`.

## Assets

None in this library step. A choice that brings an asset adds an `E-enable-asset` step (selection rule 8).

## Status

Library step, never run as written. An unpublished OpenClaw demonstration guide fills in this step by hand; it was not run either.

Basis: the source-pattern review keep: tracking kit (asset build-tracking-kit), AGENTS.md (rework: read-X-when-Y table), session routine generalised from the start/verify/close skills.
