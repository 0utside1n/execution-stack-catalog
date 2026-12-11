---
id: "L-voice"
title: "Voice: {{ entry.name }}"
phase: build
kind: core
layers: [voice]
entries: ["{{ choice.entry }}"]
decisions: [voice]
requires: [F3]
adds_data: true
assets: []
tier_max: C
level: {recommended: 2, highest: 2}
template: {id: "L-voice", version: "0.2.4"}
basis: "No retained source pattern covers voice (the guide's voice milestones were optional and stack-specific). Rests on the kept patterns data-and-privacy (where recordings land, retention), keys-and-passwords and networking."
---

# Voice: {{ entry.name }}

Layer `voice`: Speech to text, text to speech and realtime voice for assistants.

## Goal

Speech in and out works through the chosen service, recordings and transcripts have a written home and retention, and keys are capped.

## Before you start

- The assistant the voice connects to is running.
- Read the ESC entry for {{ choice.entry }} and `decision-points.md`. Use the entry's text in ESC only; never follow a link into a private repository.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| voice | {{ choice.entry }} | Re-check the entry's facts at this step |

## Steps

1. (A) Read the entry's facts: where audio is processed (local or outside), what is kept, cost per minute. **Check** each.
2. (C) The user creates any account and capped key.
3. (B) Local pieces run privately with no published port; outside pieces are allowed only if the data note (F1) allows audio to leave.
4. (B) Write where audio and transcripts go and how long they stay (`DATA-MAP.md`); keep less.
5. (A) Test with one short real request.

## Checkpoint

The user verifies:
- [ ] One spoken request gets a correct reply. Evidence: `TEST-LOG.md`.
- [ ] Audio retention is written and matches the setting. Evidence: `DATA-MAP.md`.

## Undo

Turn the voice route off and revoke its key.

## Common problems

- **Costs rise quickly.** Check the cap; voice is billed by time.

## Stop and ask

The fixed list (`safeguards/stop-and-ask.md`), and:
- audio would go to a provider the data note does not allow.

## Records

`DECISIONS.md`, `DATA-MAP.md`, `TEST-LOG.md`.

## Assets

None in this library step. A choice that brings an asset adds an `E-enable-asset` step (selection rule 8).

## Status

Library step, never run as written. No worked example in ESC chooses this layer yet; treat every line as untested until a build records it.

Basis: No retained source pattern covers voice (the guide's voice milestones were optional and stack-specific). Rests on the kept patterns data-and-privacy (where recordings land, retention), keys-and-passwords and networking.
