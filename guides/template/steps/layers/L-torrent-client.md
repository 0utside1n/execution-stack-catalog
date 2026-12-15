---
id: "L-torrent-client"
title: "Torrent client: {{ entry.name }}"
phase: build
kind: core
layers: [torrent-client]
entries: ["{{ choice.entry }}"]
decisions: [torrent-client]
requires: [F3]
adds_data: true
assets: []
tier_max: C
level: {recommended: 2, highest: 2}
template: {id: "L-torrent-client", version: "0.4.0"}
basis: "Added 2026-12-15 with the torrent and VPN layers. Principles: user decides and pays; isolate before trust; test the block, not the setting."
---

# Torrent client: {{ entry.name }}

Layer `torrent-client`: Programs that download, seed and manage torrents.

## Goal

The client downloads into an isolated folder, its web page is private and has its own password, and it cannot reach the home network.

## Before you start

- F3 done.
- The file check works (layer `file-check`). If a VPN is used, the gateway's tests passed (layer `vpn-gateway`).
- Read the ESC entry for {{ choice.entry }} and `decision-points.md`. Use the entry's text in ESC only; never follow a link into a private repository.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| torrent-client | {{ choice.entry }} | Re-check the entry's facts at this step |

## Steps

1. (A) Read the entry's facts: current version and security fixes, default login and listening address, engine version, features that run programs. **Check** each, and the entry's version floor.
2. (B) Pin the version. Run it as an ordinary user with only the incoming folder writable and its web page on this computer only.
3. (C) The user sets the web password.
4. (B) Turn off running programs on completion. Set upload, download and disk limits, and a seeding rule the user chose.
5. (B) Block private address ranges from the client, then test it: a home address fails and the internet works.
6. (B) Download one official Linux installer torrent from its publisher's page. Compare the finished file with the publisher's checksum, then run it through the file check.

## Checkpoint

The user verifies:
- [ ] The web page needs a password and does not open from another device. Evidence: `TEST-LOG.md`.
- [ ] The client cannot reach a home-network address. Evidence: `TEST-LOG.md`.
- [ ] The test file matched the publisher's checksum and reached the cleared folder. Evidence: `TEST-LOG.md`.

## Undo

Pause all torrents, stop the client, keep the incoming folder isolated until the user decides.

## Common problems

- **Downloads are slow.** Without a forwarded port fewer peers can connect; this is a speed matter, not a fault.
- **The password changed after a restart.** Some images make a new one until the user sets their own.

## Stop and ask

The fixed list (`safeguards/stop-and-ask.md`), and:
- the web page would be reachable from outside this computer;
- a search plugin or extension from an unknown author would be added;
- a test shows the client reaching the home network.

## Records

`DECISIONS.md`, `DATA-MAP.md`, `TEST-LOG.md`.

## Assets

None in this library step. A choice that brings an asset adds an `E-enable-asset` step (selection rule 8).

## Status

Library step, never run as written. Added with the torrent and VPN layers (2026-12-15).
