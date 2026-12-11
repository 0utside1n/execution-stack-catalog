---
id: "L-approvals"
title: "Approvals and safe writes: {{ entry.name }}"
phase: build
kind: core
layers: [approvals]
entries: ["{{ choice.entry }}"]
decisions: [approvals]
requires: [F3]
adds_data: false
assets: []
tier_max: B
level: {recommended: 2, highest: 3}
template: {id: "L-approvals", version: "0.2.4"}
basis: "the source-pattern review keep: pattern levels-and-tiers; safety (rework); the guard hook and settings are catalogued as assets with gates, never enabled by this step."
---

# Approvals and safe writes: {{ entry.name }}

Layer `approvals`: Gates that stop an agent writing, deleting or spending without a human yes; audit trails.

## Goal

The running agents in the stack cannot write, delete, send or spend without a person's yes, and that rule is written, tested, and enforced where an enforcement exists.

## Before you start

- The agents that act on the user's behalf are running.
- Read the ESC entry for {{ choice.entry }} and `decision-points.md`. Use the entry's text in ESC only; never follow a link into a private repository.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| approvals | {{ choice.entry }} | Re-check the entry's facts at this step |

## Steps

1. (A) List every action each running agent can take that writes, deletes, sends, publishes or spends.
2. (B) For each: where the yes happens (the platform's own approval setting, a workflow approval step, or a person running it), and what is logged.
3. (B) Use the platform's own approval features first (P4). **Check** their docs for this version.
4. (B) Write the approval map in the stack README.
5. (B) Any guard or hook that would enforce it is a catalogued asset: it gets an `E-enable-asset` step, never a quiet install.
6. (B) Test, on the user's yes, against a harmless target the user set up (for example a message to the user's own test channel): ask an agent to do that gated action; it must stop and ask. Never test with a real outside send, delete or payment.

## Checkpoint

The user verifies:
- [ ] A gated action stopped and asked. Evidence: `TEST-LOG.md`.
- [ ] The approval map is written. Evidence: README.
- [ ] Actions with no enforcement are rows in `GAPS.md` (Unenforced rule). Evidence: the rows.

## Undo

Revert the settings commit; approvals return to the platform defaults.

## Common problems

- **Too many prompts.** Batch by step at level 3 (levels-and-tiers); never by turning approvals off.

## Stop and ask

The fixed list (`safeguards/stop-and-ask.md`), and:
- any change would lower an approval or remove a log.

## Records

Stack README, `TEST-LOG.md`, `GAPS.md`.

## Assets

None in this library step. A choice that brings an asset adds an `E-enable-asset` step (selection rule 8).

## Status

Library step, never run as written. An unpublished OpenClaw demonstration guide fills in this step by hand; it was not run either.

Basis: the source-pattern review keep: pattern levels-and-tiers; safety (rework); the guard hook and settings are catalogued as assets with gates, never enabled by this step.
