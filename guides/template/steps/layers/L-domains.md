---
id: "L-domains"
title: "Domains and DNS: {{ entry.name }}"
phase: build
kind: core
layers: [domains]
entries: ["{{ choice.entry }}"]
decisions: [domains]
requires: [S-secure]
adds_data: false
assets: []
tier_max: C
level: {recommended: 2, highest: 2}
template: {id: "L-domains", version: "0.3.0"}
basis: "No retained source pattern builds public access. Rests on the kept patterns networking and tailnet-only-access (public access off by default; a separate hardened one-service step) and principle 6."
---

# Domains and DNS: {{ entry.name }}

Layer `domains`: Names and routing for anything public.

## Goal

If the user decides something must be public, exactly one service is published under a name, behind one front door with sign-in and encryption, and everything else stays private.

## Before you start

- `S-secure` done. The user has decided, in `DECISIONS.md`, which one service must be public and why.
- Read the ESC entry for {{ choice.entry }} and `decision-points.md`. Use the entry's text in ESC only; never follow a link into a private repository.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| domains | {{ choice.entry }} | Re-check the entry's facts at this step |

## Steps

1. (A) Read the entry's facts: registrar or DNS provider, account protections, renewal. **Check** each.
2. (C) The user registers or configures the name and protects the account (two-factor, a registrar lock if offered).
3. (B) One front door publishes the service, with encryption and sign-in. No other port opens.
4. (B) Write the public surface in the stack README: name, service, who can sign in.
5. (A) Test from outside: only that service answers, and only after sign-in.

## Checkpoint

The user verifies:
- [ ] From outside, only the chosen service answers, and only after sign-in. Evidence: `TEST-LOG.md`.
- [ ] Everything else still answers only privately. Evidence: `TEST-LOG.md`.

## Undo

Remove the DNS record and close the front door; the service returns to private only.

## Common problems

- **A second service becomes reachable.** Its port was published outside the front door; close it.

## Stop and ask

The fixed list (`safeguards/stop-and-ask.md`), and:
- more than one service would become public;
- a service would be public without sign-in.

## Records

`DECISIONS.md`, `TEST-LOG.md`, stack README.

## Assets

None in this library step. A choice that brings an asset adds an `E-enable-asset` step (selection rule 8).

## Status

Library step, never run as written. No worked example in ESC chooses this layer yet; treat every line as untested until a build records it.

Basis: No retained source pattern builds public access. Rests on the kept patterns networking and tailnet-only-access (public access off by default; a separate hardened one-service step) and principle 6.
