---
id: "L-torrent-search"
title: "Torrent search: {{ entry.name }}"
phase: build
kind: core
layers: [torrent-search]
entries: ["{{ choice.entry }}"]
decisions: [torrent-search]
requires: [F3]
adds_data: true
assets: []
tier_max: C
level: {recommended: 2, highest: 2}
template: {id: "L-torrent-search", version: "0.4.0"}
basis: "Added 2026-12-15 with the torrent and VPN layers. Principles: user decides and pays; isolate before trust; test the block, not the setting."
---

# Torrent search: {{ entry.name }}

Layer `torrent-search`: Ways to find a torrent: publisher pages, indexer managers and self-built indexes.

## Goal

The user can find a torrent from a known source, and every result still goes through the file check.

## Before you start

- F3 done.
- Try the publisher's own page first. A search tool is only needed when that is not enough.
- Read the ESC entry for {{ choice.entry }} and `decision-points.md`. Use the entry's text in ESC only; never follow a link into a private repository.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| torrent-search | {{ choice.entry }} | Re-check the entry's facts at this step |

## Steps

1. (A) Read the entry's facts: login default, what it stores, which sites it contacts, known flaws. **Check** each.
2. (B) If it is software: pin the version, publish its page on this computer only, and send its traffic through the gateway if the user chose one.
3. (C) The user sets the login, picks the sources and enters any site account.
4. (B) Connect one download client. Test a search and one download of an official Linux installer.
5. (B) Add its settings to `DATA-MAP.md` and to the backup; they can hold site logins.

## Checkpoint

The user verifies:
- [ ] The page needs a login. Evidence: `TEST-LOG.md`.
- [ ] The source list is the user's own choice. Evidence: `DECISIONS.md`.
- [ ] A test result arrived in the client's isolated folder. Evidence: `TEST-LOG.md`.

## Undo

Disconnect it from the client, stop it, and remove stored site logins.

## Common problems

- **A source fails behind a challenge page.** Leave it out or let the user decide about an extra helper service; that helper is another part to secure.

## Stop and ask

The fixed list (`safeguards/stop-and-ask.md`), and:
- the tool has no login and its page would be reachable from another device;
- a source asks for payment or a new account.

## Records

`DECISIONS.md`, `DATA-MAP.md`, `TEST-LOG.md`.

## Assets

None in this library step. A choice that brings an asset adds an `E-enable-asset` step (selection rule 8).

## Status

Library step, never run as written. Added with the torrent and VPN layers (2026-12-15).
