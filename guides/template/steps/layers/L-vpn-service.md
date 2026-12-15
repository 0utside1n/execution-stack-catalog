---
id: "L-vpn-service"
title: "Commercial VPN service: {{ entry.name }}"
phase: build
kind: core
layers: [vpn-service]
entries: ["{{ choice.entry }}"]
decisions: [vpn-service]
requires: [F3]
adds_data: false
assets: []
tier_max: C
level: {recommended: 2, highest: 2}
template: {id: "L-vpn-service", version: "0.4.0"}
basis: "Added 2026-12-15 with the torrent and VPN layers. Principles: user decides and pays; isolate before trust; test the block, not the setting."
---

# Commercial VPN service: {{ entry.name }}

Layer `vpn-service`: Paid or free VPN accounts that carry outbound traffic to the internet. Reaching your own services is the private-network layer.

## Goal

The user has an account that allows the traffic the stack needs, knows its price and end date, and no key is stored in the repo.

## Before you start

- F3 done.
- Know what the VPN is for. It hides the home address from the sites and peers the app contacts; it does not check files.
- Read the ESC entry for {{ choice.entry }} and `decision-points.md`. Use the entry's text in ESC only; never follow a link into a private repository.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| vpn-service | {{ choice.entry }} | Re-check the entry's facts at this step |

## Steps

1. (A) Read the entry's facts: price for one month and for longer terms, renewal price, refund window, allowed traffic on this plan, port forwarding, protocols, device limit. **Check** each on the provider's own page.
2. (C) The user picks the plan, creates the account, pays, and protects it with two-factor sign-in where offered.
3. (C) The user creates the key or configuration for the gateway and stores it where the credentials step says. The agent never sees it.
4. (B) Put the renewal date and the refund deadline in the upkeep calendar.

## Checkpoint

The user verifies:
- [ ] The plan allows the traffic type, read on the provider's page. Evidence: `DECISIONS.md`.
- [ ] Price, renewal date and refund deadline are written down. Evidence: `DECISIONS.md`.
- [ ] No key or password is in the repo. Evidence: secret scan.

## Undo

The user cancels the plan inside the refund window and revokes the key.

## Common problems

- **Free plan connects but torrents do not move.** Many free plans disable torrent traffic; read the plan's own page.

## Stop and ask

The fixed list (`safeguards/stop-and-ask.md`), and:
- a price, term or renewal differs from what the user approved;
- a key or password would be pasted into a chat, a log or the repo.

## Records

`DECISIONS.md`.

## Assets

None in this library step. A choice that brings an asset adds an `E-enable-asset` step (selection rule 8).

## Status

Library step, never run as written. Added with the torrent and VPN layers (2026-12-15).
