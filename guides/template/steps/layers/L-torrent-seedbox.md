---
id: "L-torrent-seedbox"
title: "Seedbox: {{ entry.name }}"
phase: build
kind: core
layers: [torrent-seedbox]
entries: ["{{ choice.entry }}"]
decisions: [torrent-seedbox]
requires: [F3]
adds_data: false
assets: []
tier_max: C
level: {recommended: 2, highest: 2}
template: {id: "L-torrent-seedbox", version: "0.4.0"}
basis: "Added 2026-12-15 with the torrent and VPN layers. Principles: user decides and pays; isolate before trust; test the block, not the setting."
---

# Seedbox: {{ entry.name }}

Layer `torrent-seedbox`: Rented servers that download and seed torrents away from home.

## Goal

A rented server does the downloading and seeding, and files still pass the check at home before use.

## Before you start

- F3 done.
- The file check works at home (layer `file-check`).
- Read the ESC entry for {{ choice.entry }} and `decision-points.md`. Use the entry's text in ESC only; never follow a link into a private repository.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| torrent-seedbox | {{ choice.entry }} | Re-check the entry's facts at this step |

## Steps

1. (A) Read the entry's facts: price, storage, upload limit, refund window, root or no root, backups, payment rules. **Check** each on the provider's own page.
2. (C) The user orders, pays and sets a new password used nowhere else.
3. (B) Draft the settings: encrypted file transfer only, web pages behind a login, limits under the plan's upload cap.
4. (B) Test with one official Linux installer: download there, copy home encrypted, compare with the publisher's checksum, run the file check.
5. (B) Put the renewal date and refund deadline in the upkeep calendar. Treat the server as temporary storage.

## Checkpoint

The user verifies:
- [ ] The test file matched the publisher's checksum at home. Evidence: `TEST-LOG.md`.
- [ ] Price, renewal date and refund deadline are written down. Evidence: `DECISIONS.md`.
- [ ] No private files are on the server. Evidence: the user's own check.

## Undo

Copy off what is wanted, delete the files there, and the user cancels the plan.

## Common problems

- **The plan has no root access.** The container layout does not apply; use the provider's own apps.

## Stop and ask

The fixed list (`safeguards/stop-and-ask.md`), and:
- a price or term differs from what the user approved;
- private files or reused passwords would go to the server.

## Records

`DECISIONS.md`, `TEST-LOG.md`.

## Assets

None in this library step. A choice that brings an asset adds an `E-enable-asset` step (selection rule 8).

## Status

Library step, never run as written. Added with the torrent and VPN layers (2026-12-15).
