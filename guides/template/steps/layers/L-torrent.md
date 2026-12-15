---
id: "L-torrent"
title: "Torrent retrieval: decide the parts"
phase: build
kind: core
layers: [torrent]
entries: ["{{ choice.entry }}"]
decisions: [torrent]
requires: [F3]
adds_data: false
assets: []
tier_max: B
level: {recommended: 2, highest: 2}
template: {id: "L-torrent", version: "0.4.0"}
basis: "Added 2026-12-15 with the torrent and VPN layers. Principles: user decides and pays; isolate before trust; test the block, not the setting."
---

# Torrent retrieval: decide the parts

Layer `torrent`: Parts of a personal torrent setup: clients, search, rented servers. File checks and VPN layers are shared with other stacks.

## Goal

The user knows which parts the stack needs and in which order they go in.

## Before you start

- F3 done.
- Read the ESC entry for {{ choice.entry }} and `decision-points.md`. Use the entry's text in ESC only; never follow a link into a private repository.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| torrent | {{ choice.entry }} | Re-check the entry's facts at this step |

## Steps

1. (A) Read the torrent child layers in `formats/layers.json` and the shared layers `file-check`, `vpn-service` and `vpn-gateway`. Decide which the user needs.
2. (B) Record each choice, and each layer left out, in `DECISIONS.md`. A stack without a VPN shows the home address to other peers; write down that the user accepts or rejects this.
3. (B) Order: file check first, VPN next if used, then the client, then search. A rented server still needs the file check at home.

## Checkpoint

The user verifies:
- [ ] The choices and what was left out are in `DECISIONS.md`.
- [ ] The user decided about the VPN knowing what peers can see. Evidence: `DECISIONS.md`.

## Undo

Nothing runs in this step; change the decision rows.

## Common problems

- **A ready-made stack seems to cover everything.** Compare its parts with the decisions; most do not check files.

## Stop and ask

The fixed list (`safeguards/stop-and-ask.md`), and:
- a part would be installed before the file check works.

## Records

`DECISIONS.md`.

## Assets

None in this library step. A choice that brings an asset adds an `E-enable-asset` step (selection rule 8).

## Status

Library step, never run as written. Added with the torrent and VPN layers (2026-12-15).
