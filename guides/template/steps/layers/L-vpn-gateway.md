---
id: "L-vpn-gateway"
title: "VPN gateway for apps: {{ entry.name }}"
phase: build
kind: core
layers: [vpn-gateway]
entries: ["{{ choice.entry }}"]
decisions: [vpn-gateway]
requires: [F3]
adds_data: false
assets: []
tier_max: C
level: {recommended: 2, highest: 2}
template: {id: "L-vpn-gateway", version: "0.4.0"}
basis: "Added 2026-12-15 with the torrent and VPN layers. Principles: user decides and pays; isolate before trust; test the block, not the setting."
---

# VPN gateway for apps: {{ entry.name }}

Layer `vpn-gateway`: Containers and network layouts that send one app's traffic only through a VPN and stop it when the VPN is down.

## Goal

The chosen app reaches the internet only through the VPN, and has no internet at all when the VPN is down.

## Before you start

- F3 done.
- A VPN account and its key exist (layer `vpn-service`), kept where the credentials step says.
- Read the ESC entry for {{ choice.entry }} and `decision-points.md`. Use the entry's text in ESC only; never follow a link into a private repository.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| vpn-gateway | {{ choice.entry }} | Re-check the entry's facts at this step |

## Steps

1. (A) Read the entry's facts: protocols, needed privileges, kill switch, how apps attach, port forwarding for this provider, known leaks. **Check** each.
2. (B) Pin the version. Write the gateway's settings with the key kept in a private file outside git. Grant only the privileges the entry names.
3. (B) Attach the app to the gateway's network and publish its web page on this computer only.
4. (C) The user puts the key in place and starts the gateway.
5. (B) Test before any real use: the app's public address is the VPN's; stop the tunnel and the app has no internet; restart the gateway and nothing leaks during start-up.
6. (B) If port forwarding is used, confirm the app uses the current port after a reconnect.

## Checkpoint

The user verifies:
- [ ] The app's public address is not the home address. Evidence: `TEST-LOG.md`.
- [ ] With the tunnel stopped, the app cannot reach the internet. Evidence: `TEST-LOG.md`.
- [ ] The same holds during a restart. Evidence: `TEST-LOG.md`.

## Undo

Stop the app, then the gateway. Do not start the app on the normal network unless the user decides it.

## Common problems

- **The web page stopped opening after attaching the app.** The port is now published by the gateway, not the app.
- **The app lost its connection after the gateway restarted.** Restart the app as well.

## Stop and ask

The fixed list (`safeguards/stop-and-ask.md`), and:
- any test shows the home address;
- the gateway asks for more privileges than its entry names.

## Records

`DECISIONS.md`, `TEST-LOG.md`, stack README.

## Assets

None in this library step. A choice that brings an asset adds an `E-enable-asset` step (selection rule 8).

## Status

Library step, never run as written. Added with the torrent and VPN layers (2026-12-15).
