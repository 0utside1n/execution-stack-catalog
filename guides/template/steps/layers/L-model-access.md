---
id: "L-model-access"
title: "Models and model access: {{ entry.name }}"
phase: build
kind: core
layers: [model-access]
entries: ["{{ choice.entry }}"]
decisions: [model-access]
requires: [F1]
adds_data: false
assets: []
tier_max: C
level: {recommended: 2, highest: 2}
template: {id: "L-model-access", version: "0.2.4"}
basis: "the source-pattern review keep: pattern keys-and-passwords (capped, narrow keys); model-routing and memory-budget (rework: cheapest capable tool first; measure, then size; one user's preferences and figures removed); rule: no model names from memory."
---

# Models and model access: {{ entry.name }}

Layer `model-access`: Hosted model providers, routers and proxies, local model runtimes and embedding models.

## Goal

The stack reaches the models it needs: hosted providers with capped, narrow keys, and any local runtime sized by measurement. The user chose every model; the guide names none.

## Before you start

- F1 done (provider accounts, caps, the data note).
- Read the ESC entry for {{ choice.entry }} and `decision-points.md`. Use the entry's text in ESC only; never follow a link into a private repository.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| model-access | {{ choice.entry }} | Re-check the entry's facts at this step |

## Steps

1. (A) Read the entry's facts and the provider's current model and pricing pages. Never name a model from memory; say what to look for.
2. (C) The user picks each model and creates one key per service, each with a cap.
3. (B) For a local runtime: run it privately, pinned, with no published port; measure memory and speed under load before choosing model sizes.
4. (B) Route each task to the cheapest tool that does it well: plain code first, then a small model, then a capable one. Sensitive text never goes to an outside provider unless the data note (F1) allows it.
5. (B) Write which service uses which provider and model, and why, in `DECISIONS.md`.

## Checkpoint

The user verifies:
- [ ] Each service reaches its model with its own key. Evidence: `TEST-LOG.md`.
- [ ] Each key has a cap (or its absence is written). Evidence: `DECISIONS.md`.
- [ ] A local runtime, if any, has no published port and measured limits. Evidence: `TEST-LOG.md`.

## Undo

Revoke the keys; stop the local runtime.

## Common problems

- **A provider is down or capped.** A second provider or a cheaper tier keeps things working; say so, never retry in a loop.

## Stop and ask

The fixed list (`safeguards/stop-and-ask.md`), and:
- a key without a cap would be used;
- sensitive data would go to a provider the data note does not allow.

## Records

`DECISIONS.md`, `TEST-LOG.md`.

## Assets

None in this library step. A choice that brings an asset adds an `E-enable-asset` step (selection rule 8).

## Status

Library step, never run as written. An unpublished OpenClaw demonstration guide fills in this step by hand; it was not run either.

Basis: the source-pattern review keep: pattern keys-and-passwords (capped, narrow keys); model-routing and memory-budget (rework: cheapest capable tool first; measure, then size; one user's preferences and figures removed); rule: no model names from memory.
