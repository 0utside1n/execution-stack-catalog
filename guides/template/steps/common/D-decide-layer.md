---
id: "D-decide-layer"
title: "Decide: {{ layer.name }}"
phase: build
kind: core
layers: []
entries: []
decisions: ["{{ choice.layer }}"]
requires: []
adds_data: false
assets: []
tier_max: C
level: {recommended: 2, highest: 2}
template: {id: "D-decide-layer", version: "0.2.5"}
basis: "the source-pattern review keep: options/README.md decision procedure (rewritten as decision-points.md); selection rule 6"
---

# Decide: {{ layer.name }}

## Goal

A layer the spec left undecided is decided (or deliberately skipped) just before a step needs it, and the spec and plan are updated to match.

## Before you start

- Read `decision-points.md` and every ESC entry tagged for `{{ choice.layer }}`.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| {{ choice.layer }} | undecided | The spec's `why` for leaving it open: {{ choice.why }} |

## Steps

1. (A) Gather the options and check their facts (`decision-points.md` steps 1 and 2).
2. (B) Present them by tier (step 3). Never pick a provider, region, size or model for the user.
3. (C or B) The user decides, or skips the layer (only if `formats/layers.json` marks it optional).
4. (B) Record and keep the spec in step (steps 4 and 5): `DECISIONS.md`, `stack-spec.json`, `.esc/build.json`, and a guide proposal that adds the layer's step to the plan.
5. (C) The user reads the proposal and applies it to `guide/`.

## Checkpoint

The user verifies:
- [ ] A Decided row in `DECISIONS.md`. Evidence: the row.
- [ ] `stack-spec.json` and its SHA-256 in `.esc/build.json` match. Evidence: `TEST-LOG.md`.
- [ ] The user applied the plan proposal; the plan holds the new layer step (or none, if skipped). Evidence: the proposal file and `plan.yaml` `local_edits`.

## Undo

A new decision row; revert the spec and plan commit.

## Common problems

- **No ESC entry fits.** A choice outside the catalog is fine; research it the same way and offer an ESC proposal.

## Stop and ask

The fixed list, and: the user wants to skip a layer that `formats/layers.json` marks as not optional.

## Records

`DECISIONS.md`, `stack-spec.json`, `.esc/build.json`, a file in `tracking/guide-proposals/`.

## Assets

None.

## Status

Library step, never run as written.
