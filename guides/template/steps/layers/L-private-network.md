---
id: "L-private-network"
title: "Private network and access: {{ entry.name }}"
phase: build
kind: core
layers: [private-network]
entries: ["{{ choice.entry }}"]
decisions: [private-network]
requires: [S-secure]
adds_data: false
assets: []
tier_max: C
level: {recommended: 2, highest: 2}
template: {id: "L-private-network", version: "0.3.0"}
basis: "the source-pattern review keep: patterns tailnet-only-access (narrow access rules, protected identity account, a second way in), networking (bind to loopback or the private address); principle 6."
---

# Private network and access: {{ entry.name }}

Layer `private-network`: How devices reach self-hosted services without exposing them: mesh VPNs, reverse proxies, tunnels.

## Goal

Only devices the user has joined to a private network can reach the stack; no service is exposed to the internet, and the access rules permit just what each service needs.

## Before you start

- The services to reach are running and listen only locally.
- Read the ESC entry for {{ choice.entry }} and `decision-points.md`. Use the entry's text in ESC only; never follow a link into a private repository.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| private-network | {{ choice.entry }} | Re-check the entry's facts at this step |

## Steps

1. (A) Read the entry's facts: coordination service (hosted or self-run), default access rules, key expiry. **Check** each.
2. (C) The user creates the account, protects it (two-factor, device approval), and joins each device.
3. (B) Services listen on the private address only where they must be reached. (C) The user sets the host firewall to allow inbound only from the private network, from lines the agent prepared.
4. (B) Draft narrow access rules: one rule per service, added at the step that adds the service. Never fix a timeout by allowing everything. (C) The user applies them and keeps the old copy.
5. (B) Put device-key expiry in the upkeep calendar.
6. (A) Test from a phone on mobile data: each service answers by name; from a device off the network, nothing answers.

## Checkpoint

The user verifies:
- [ ] Each service answers from a joined device. Evidence: `TEST-LOG.md`.
- [ ] Nothing answers from outside the network. Evidence: `TEST-LOG.md`.
- [ ] The rules list exactly what runs. Evidence: rules file in the build.

## Undo

The user restores the old rules; devices leave the network.

## Common problems

- **Locked out after a rule change.** Keep a second way in (the provider console or a second admin device).

## Stop and ask

The fixed list (`safeguards/stop-and-ask.md`), and:
- a rule would allow every device to reach everything;
- public access would be turned on.

## Records

`DECISIONS.md`, `TEST-LOG.md`, stack README.

## Assets

None in this library step. A choice that brings an asset adds an `E-enable-asset` step (selection rule 8).

## Status

Library step, never run as written. An unpublished OpenClaw demonstration guide fills in this step by hand; it was not run either.

Basis: the source-pattern review keep: patterns tailnet-only-access (narrow access rules, protected identity account, a second way in), networking (bind to loopback or the private address); principle 6.
