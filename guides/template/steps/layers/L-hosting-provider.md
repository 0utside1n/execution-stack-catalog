---
id: "L-hosting-provider"
title: "Hosting providers and VPS: {{ entry.name }}"
phase: build
kind: core
layers: [hosting-provider]
entries: ["{{ choice.entry }}"]
decisions: [hosting-provider]
requires: [F3]
adds_data: false
assets: []
tier_max: C
level: {recommended: 2, highest: 2}
template: {id: "L-hosting-provider", version: "0.2.5"}
basis: "the source-pattern review keep: patterns agent-server-limits, tailnet-only-access, networking; milestone 2.1 (rework: region hints removed). Built inside M1 when the build has move steps (selection rule 3)."
---

# Hosting providers and VPS: {{ entry.name }}

Layer `hosting-provider`: Rented servers and cloud credits.

## Goal

A rented always-on host is chosen by the user, hardened, reachable only privately, and the agent's rights on it are limited and tested.

## Before you start

- With move steps, M1 follows this pattern. With one environment, this is the build's own host step.
- Read the ESC entry for {{ choice.entry }} and `decision-points.md`. Use the entry's text in ESC only; never follow a link into a private repository.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| hosting-provider | {{ choice.entry }} | Re-check the entry's facts at this step |

## Steps

1. (A) Size from measurements plus headroom; propose a size class only.
2. (C) The user chooses the provider, region and size, creates the host and protects the account. For a host distribution with LTS releases, choose a supported LTS of the chosen distro; check official support and tool compatibility as specified in the step format.
3. (C) Firewall to the private network only, automatic security updates, a second way in kept open. The agent prepares lines; the user runs them.
4. (B) Draft the agent's own account and exact allowed admin commands; (C) the user reviews, syntax-checks and installs them.
5. (C) The user takes a provider snapshot of the hardened host.

## Checkpoint

The user verifies:
- [ ] Nothing answers on the public address. Evidence: `TEST-LOG.md`.
- [ ] Allowed command works; a listed-out one is refused. Evidence: `TEST-LOG.md`.

## Undo

The user destroys the host.

## Common problems

- **Locked out.** Use the provider's console.

## Stop and ask

The fixed list (`safeguards/stop-and-ask.md`), and:
- any step would open an internet port or remove the last way in.

## Records

`DECISIONS.md`, `TEST-LOG.md`, stack README.

## Assets

None in this library step. A choice that brings an asset adds an `E-enable-asset` step (selection rule 8).

## Status

Library step, never run as written. An unpublished OpenClaw demonstration guide leaves this layer undecided and decides it in M1, so it does not use this step; it was not run either.

Basis: the source-pattern review keep: patterns agent-server-limits, tailnet-only-access, networking; milestone 2.1 (rework: region hints removed). Built inside M1 when the build has move steps (selection rule 3).
