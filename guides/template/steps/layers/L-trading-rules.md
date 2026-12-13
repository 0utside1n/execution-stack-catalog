---
id: "L-trading-rules"
title: "Trading rules: {{ entry.name }}"
phase: build
kind: core
layers: [trading-rules]
entries: ["{{ choice.entry }}"]
decisions: [trading-rules]
requires: [F3]
adds_data: false
assets: []
tier_max: B
level: {recommended: 2, highest: 3}
template: {id: "L-trading-rules", version: "0.3.0"}
basis: "Added 2026-12-05 with the trading layers (pilot). Principles: user decides; no orders by agents; data out of git."
---

# Trading rules: {{ entry.name }}

Layer `trading-rules`: Where trading rules are written down and versioned (strategy cards, rule files, Pine libraries).

## Goal

The chosen part is set up for the user's trading desk, with its limits written down and nothing able to place orders unless the user decided it.

## Before you start

- F3 done.
- Read the ESC entry for {{ choice.entry }} and `decision-points.md`. Use the entry's text in ESC only; never follow a link into a private repository.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| trading-rules | {{ choice.entry }} | Re-check the entry's facts at this step |

## Steps

1. (A) Choose where rules live (cards, rule files, a script library) and keep them in the build repo with versions.
2. (B) Each rule names its source and is marked not validated until a test says otherwise.
3. (B) Record the format in `DECISIONS.md`.
4. (A) Before any validation run, write the hypothesis, intended market and horizon, testable rule/version, expected outcome, evaluation metric and pass criterion. Record the label horizon, data availability at decision time, planned cost assumptions, time-ordered evaluation split, purging and embargo plan, trial budget and untouched forward-test plan. Use a dated strategy version and evidence pointer; a result-driven change is a new version and counts as another trial, not a rewrite of the hypothesis.
5. (B) Link the rules version and hypothesis to the backtest evidence in `TEST-LOG.md`; keep raw data and sensitive results out of git. If the rule is custom work, carry its validation criteria into the custom build spec without replacing the guide checkpoint.

## Checkpoint

The user verifies:
- [ ] The choice and its limits are in `DECISIONS.md`.
- [ ] Nothing in this layer can place an order unless the user decided it.
- [ ] The dated hypothesis, version, evaluation plan and pass criterion precede the test; any changed rule has its own version and trial record. Evidence: `DECISIONS.md` and `TEST-LOG.md`. Unvalidated rules stay unvalidated.

## Undo

Stop the part and remove its folder; restore data from the backup taken first.

## Common problems

- **The tool changed since the entry was checked.** Re-read its docs and update the entry with a new `checked` date.

## Stop and ask

The fixed list (`safeguards/stop-and-ask.md`), and:
- a rule would need a number its source never gave, or validation would use future information or an outcome-selected hypothesis.
- a line would place, change or cancel an order on any account (paper included), switch a strategy from backtest or paper to live without a written, dated decision, or publish or upload strategy files, results or statements (trading Tier C; selection-rules.md rule 3, Acts on accounts).

## Records

`DECISIONS.md`, `DATA-MAP.md`, `TEST-LOG.md`.

## Assets

None in this library step. A choice that brings an asset adds an `E-enable-asset` step (selection rule 8).

## Status

Library step, never run as written. Added as part of the trading-layers pilot (2026-12-05).
