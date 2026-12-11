---
id: "C-custom-work"
title: "Custom work: {{ gap.what }}"
phase: build
kind: core
layers: []
entries: []
decisions: []
requires: []
adds_data: false
assets: []
tier_max: B
level: {recommended: 2, highest: 3}
template: {id: "C-custom-work", version: "0.2.4"}
basis: "the source-pattern review keep: patterns glue and model-routing (rework, preferences removed); principles 3, 4 and 10; selection rule 7"
---

# Custom work: {{ gap.what }}

## Goal

Something the spec marks as custom work (no catalog entry provides it) is built in the build repo, small and visible, with its maturity level stated honestly.

## Before you start

- Read the spec's `custom_work` list and the `gaps` row for this item.
- Read `formats/maturity.json` in ESC: custom work starts at the lowest level and moves up only with evidence.

## Decisions

| Choice | What to decide |
|---|---|
| Approach | The simplest thing that could work, after `G-glue` step 1's search found nothing to reuse |

## Steps

1. (A) Search again for something maintained that does this (`G-glue` step 1). If found, propose using it instead: a guide proposal that replaces this step, which the user applies.
2. (B) Write a short design in the stack README: what it does, inputs and outputs, what it may touch, how it fails, how to remove it.
3. (B) Build it in the build repo, with a header comment like glue. Prefer plain code over a model: rules first, a small model only where rules cannot decide, a capable model only for work that needs it. If a model is used, force the output shape, check it, retry once, then hand to the next tier or to the user. Sensitive text never goes to an outside API.
4. (B) Test it on real samples, including at least one that must be refused or escalated. Record the results.
5. (B) Write its maturity level in the stack README.

## Checkpoint

The user verifies:
- [ ] The design note exists and matches what was built. Evidence: README diff.
- [ ] The tests ran, including a refuse or escalate case. Evidence: `TEST-LOG.md`.
- [ ] The maturity level is written and no higher than the evidence supports. Evidence: README.

## Undo

Remove it (its header says how) and revoke any token it used.

## Common problems

- **It grows.** If it needs more than a small file or two, stop and ask whether a catalog entry or a different stack choice would be better.

## Stop and ask

The fixed list, and: the custom work would hold a secret, send messages outside, or spend money.

## Records

Stack README, `TEST-LOG.md`, `GAPS.md` for anything left open. Offer an ESC proposal if the work could become a catalog pattern.

## Assets

None.

## Status

Library step, never run as written.
