---
id: "L-trading"
title: "Trading desk: decide the parts"
phase: build
kind: core
layers: [trading]
entries: ["{{ choice.entry }}"]
decisions: [trading]
requires: [F3]
adds_data: false
assets: []
tier_max: B
level: {recommended: 2, highest: 3}
template: {id: "L-trading", version: "0.3.0"}
basis: "Added 2026-12-05 with the trading layers (pilot). Principles: user decides; no orders by agents; data out of git."
---

# Trading desk: decide the parts

Layer `trading`: Parts of a personal trading desk: charts, rules, signal records, journals, options analytics, backtests. Facts only; no part here is trading advice.

## Goal

The chosen part is set up for the user's trading desk, with its limits written down and nothing able to place orders unless the user decided it.

## Before you start

- F3 done.
- Read the ESC entry and `decision-points.md`. Use the entry's text in ESC only; never follow a link into a private repository.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| trading | {{ choice.entry }} | Re-check the entry's facts at this step |

## Steps

1. (A) Read the trading child layers in `formats/layers.json` and decide which the user needs: charting, rules, signal record, journal, options analytics, backtest, market data, broker gateway.
2. (B) Record each choice, and each layer left out, in `DECISIONS.md`.
3. (B) Write the no-orders rule into `AGENTS.md` unless the user decides otherwise: orders, even paper orders, are the user's own action (Tier C).

## Checkpoint

The user verifies:
- [ ] The choice and its limits are in `DECISIONS.md`.
- [ ] Nothing in this layer can place an order unless the user decided it.

## Undo

Stop the part and remove its folder; restore data from the backup taken first.

## Common problems

- **The tool changed since the entry was checked.** Re-read its docs and update the entry with a new `checked` date.

## Stop and ask

The fixed list (`safeguards/stop-and-ask.md`), and:
- the user wants any part to place orders automatically.
- a line would place, change or cancel an order on any account (paper included), switch a strategy from backtest or paper to live without a written, dated decision, or publish or upload strategy files, results or statements (trading Tier C; selection-rules.md rule 3, Acts on accounts).

## Records

`DECISIONS.md`, `DATA-MAP.md`, `TEST-LOG.md`.

## Assets

None in this library step. A choice that brings an asset adds an `E-enable-asset` step (selection rule 8).

## Status

Library step, never run as written. Added as part of the trading-layers pilot (2026-12-05).
