---
id: "L-file-check"
title: "File checks and release: {{ entry.name }}"
phase: build
kind: core
layers: [file-check]
entries: ["{{ choice.entry }}"]
decisions: [file-check]
requires: [F3]
adds_data: true
assets: []
tier_max: B
level: {recommended: 2, highest: 2}
template: {id: "L-file-check", version: "0.4.0"}
basis: "Added 2026-12-15 with the torrent and VPN layers. Principles: user decides and pays; isolate before trust; test the block, not the setting."
---

# File checks and release: {{ entry.name }}

Layer `file-check`: Isolate incoming files, verify publisher checksums, scan for malware and release only what passes.

## Goal

No incoming file is opened or used until it has passed a check that the user has seen fail on bad samples.

## Before you start

- F3 done.
- Decide the two folders: incoming (isolated) and cleared. Nothing but the check step copies between them.
- Read the ESC entry for {{ choice.entry }} and `decision-points.md`. Use the entry's text in ESC only; never follow a link into a private repository.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| file-check | {{ choice.entry }} | Re-check the entry's facts at this step |

## Steps

1. (A) Read the entry's facts: default and highest file-size limits, what happens above them, exit codes, encrypted archives, memory needs. **Check** each.
2. (B) Give the check no internet and read-only access to the incoming folder. Update signatures in a separate part that does have internet.
3. (B) Order of the check: refuse links and unfinished files, copy, then scan the copy. Stop on any result other than a clean exit. Report runnable files.
4. (B) Block password-protected archives. A file above the scanner's limit passes only with a checksum or signature from the publisher's own site.
5. (B) Test with harmless samples before real use: a clean file, a harmless test detection, an oversized file, a password-protected archive, a link, an unfinished file and a wrong checksum.

## Checkpoint

The user verifies:
- [ ] Only the clean sample reached the cleared folder; every other sample was stopped. Evidence: `TEST-LOG.md`.
- [ ] The scanner's report shows that the sample was really read, not skipped. Evidence: `TEST-LOG.md`.
- [ ] The user knows a clean scan lowers risk and does not prove a file is safe. Evidence: `DECISIONS.md`.

## Undo

Stop the check step. Files already cleared stay where they are; the incoming folder stays isolated.

## Common problems

- **The scan passed at once on a big file.** The file was above the size limit and was skipped; set the over-limit alert.
- **Released files no longer show the downloaded-from-the-internet warning.** Copying through a container can drop it; treat such files with the same care.

## Stop and ask

The fixed list (`safeguards/stop-and-ask.md`), and:
- the check would need internet access or write access to the incoming folder;
- the user is asked to turn off the computer's own antivirus.

## Records

`DECISIONS.md`, `DATA-MAP.md`, `TEST-LOG.md`.

## Assets

None in this library step. A choice that brings an asset adds an `E-enable-asset` step (selection rule 8).

## Status

Library step, never run as written. Added with the torrent and VPN layers (2026-12-15).
