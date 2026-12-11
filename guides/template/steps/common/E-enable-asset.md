---
id: "E-enable-asset"
title: "Enable asset: {{ asset.name }}"
phase: build
kind: core
layers: []
entries: []
decisions: []
requires: []
adds_data: false
assets: [{asset: "{{ asset.id }}", gate: "{{ asset.enable_gate.needs }}"}]
tier_max: C
level: {recommended: 1, highest: 2}
template: {id: "E-enable-asset", version: "0.2.5"}
basis: "the source-pattern review asset format 0.1 (verification block and enable gate); safeguards catalogued, never copied or switched on by the template; selection rule 8"
---

# Enable asset: {{ asset.name }}

## Goal

A catalogued asset (a guard, a scanner, a settings preset, a script, a skill) is switched on in this build only after its gate is met, and its own tests have been run here.

## Before you start

- Read the asset's file in ESC `assets/`: `does`, `runs`, `verification` (status, risk, `before_use`, tests, known gaps) and `enable_gate`.
- The asset's code lives in its source repository; ESC does not hold copies. Getting the code is part of this step.

## Decisions

| Choice | What to decide |
|---|---|
| Enable now | The user's yes, given only after the gate is met |

## Steps

1. (A) Show the user the asset's `before_use` text, its `verification.status`, its `risk_if_wrong`, its `known_gaps` and its gate, word for word.
2. (A, then B for tests) Check the gate:
   - `none`: nothing more is needed.
   - `user-yes`: the user's yes.
   - `user-yes-after-test`: (B) after the user's yes, run each listed test in a throwaway setup first; record each result.
   - `user-yes-after-outside-review`: **stop** until a review by a different reviewer is recorded, then the user's yes.
3. (C) The user fetches the asset's code from its source at the recorded commit and reads it (or has it read to them). The agent never fetches and runs code by itself.
4. (C) The user enables it, using the asset's own instructions. **Check** each command.
5. (B) Run the asset's tests in this build and record them.

## Checkpoint

The user verifies:
- [ ] The gate was met, with evidence. Evidence: `TEST-LOG.md` or the review record.
- [ ] Each listed test ran in this build, with its result. Evidence: `TEST-LOG.md`.
- [ ] Any rule the asset enforces moves from "Unenforced rule" to Fixed in `GAPS.md`. Evidence: the row.

## Undo

Follow the asset's own disable steps. A guard that blocks its own removal is disabled by the user in their own terminal.

## Common problems

- **A test fails.** The asset stays off. Record it in `GAPS.md` and, if the fault is in the asset, offer an ESC proposal.

## Stop and ask

The fixed list, and:
- the gate is `user-yes-after-outside-review` and no review is recorded;
- the asset's code differs from the recorded commit;
- a test fails.

## Records

`TEST-LOG.md`, `GAPS.md`, `DECISIONS.md` (enabled, with date).

## Assets

This step is the asset's enable step.

## Status

Library step, never run as written. The template never sets or lowers an asset's gate.
