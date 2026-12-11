---
id: "L-hosting"
title: "Hosting and infrastructure: {{ entry.name }}"
phase: build
kind: core
layers: [hosting]
entries: ["{{ choice.entry }}"]
decisions: [hosting]
requires: [F2]
adds_data: false
assets: []
tier_max: B
level: {recommended: 2, highest: 3}
template: {id: "L-hosting", version: "0.3.0"}
basis: "the source-pattern review keep: patterns compose-layout, networking, memory-budget (rework: measure, then record); principle 9. Built inside F3 (selection rule 3)."
---

# Hosting and infrastructure: {{ entry.name }}

Layer `hosting`: Where things run and are kept.

## Goal

It is written down where each piece runs (which environment, which hosting mode), and each environment's limits are measured, not guessed.

## Before you start

- Followed by F3; this file is its pattern.
- Read the ESC entry for {{ choice.entry }} and `decision-points.md`. Use the entry's text in ESC only; never follow a link into a private repository.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| hosting | {{ choice.entry }} | Re-check the entry's facts at this step |

## Steps

1. (A) From the spec's `piece_modes` (and `environments`, if present), list each piece and where it runs.
2. (B) For each environment you run yourself: measure free memory, disk and CPU once, and set a limit per service from measurement plus headroom. Write "measure, then record"; never copy another machine's figures.
3. (B) For hosted pieces: write the plan, its limits and its cap.
4. (B) Optional services sit behind switches (profiles or flags) so a small machine can run fewer of them.

## Checkpoint

The user verifies:
- [ ] The where-it-runs table is in the stack README. Evidence: README.
- [ ] Each self-run environment has measured limits recorded. Evidence: `TEST-LOG.md`.

## Undo

Edit the README; nothing runs yet.

## Common problems

- **The machine is too small.** Turn off optional services, lower a limit, or move a piece to another environment. Do not starve the operating system.

## Stop and ask

The fixed list (`safeguards/stop-and-ask.md`), and:
- a piece would move to a paid plan.

## Records

Stack README, `TEST-LOG.md`.

## Assets

None in this library step. A choice that brings an asset adds an `E-enable-asset` step (selection rule 8).

## Status

Library step, never run as written. No worked example in ESC chooses this layer yet; treat every line as untested until a build records it.

Basis: the source-pattern review keep: patterns compose-layout, networking, memory-budget (rework: measure, then record); principle 9. Built inside F3 (selection rule 3).
