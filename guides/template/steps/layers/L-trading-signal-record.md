---
id: "L-trading-signal-record"
title: "Signal record: {{ entry.name }}"
phase: build
kind: core
layers: [trading-signal-record]
entries: ["{{ choice.entry }}"]
decisions: [trading-signal-record]
requires: [F3]
adds_data: true
assets: []
tier_max: B
level: {recommended: 2, highest: 3}
template: {id: "L-trading-signal-record", version: "0.3.0"}
basis: "Added 2026-12-05 with the trading layers (pilot). Principles: user decides; no orders by agents; data out of git."
---

# Signal record: {{ entry.name }}

Layer `trading-signal-record`: Receive alert webhooks, record every signal and its outcome, optionally simulate fills.

## Goal

The chosen part is set up for the user's trading desk, with its limits written down and nothing able to place orders unless the user decided it.

## Before you start

- F3 done.
- Read the ESC entry for {{ choice.entry }} and `decision-points.md`. Use the entry's text in ESC only; never follow a link into a private repository.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| trading-signal-record | {{ choice.entry }} | Re-check the entry's facts at this step |

## Steps

1. (A) Read the entry's facts: where it stores signals, how it receives webhooks, whether order execution can be switched off. **Check** each.
2. (B) Set it up with execution limited to a simulator or switched off; record that in `DECISIONS.md`.
3. (B) Bind its ports to 127.0.0.1; reach it from outside only through a tunnel the user approves.
4. (B) Add its database to `DATA-MAP.md` and to the backup.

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
- the tool cannot run without a live broker account.
- a line would place, change or cancel an order on any account (paper included), switch a strategy from backtest or paper to live without a written, dated decision, or publish or upload strategy files, results or statements (trading Tier C; selection-rules.md rule 3, Acts on accounts).

## Records

`DECISIONS.md`, `DATA-MAP.md`, `TEST-LOG.md`.

## Assets

None in this library step. A choice that brings an asset adds an `E-enable-asset` step (selection rule 8).

## Status

Library step, never run as written. Added as part of the trading-layers pilot (2026-12-05).
