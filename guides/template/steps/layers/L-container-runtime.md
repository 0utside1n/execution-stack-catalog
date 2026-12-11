---
id: "L-container-runtime"
title: "Container runtime: {{ entry.name }}"
phase: build
kind: core
layers: [container-runtime]
entries: ["{{ choice.entry }}"]
decisions: [container-runtime]
requires: [F2]
adds_data: false
assets: []
tier_max: C
level: {recommended: 2, highest: 2}
template: {id: "L-container-runtime", version: "0.2.5"}
basis: "the source-pattern review keep: patterns compose-layout, images-and-pinning, agent-server-limits (the runtime's admin group is near-root), templates/stack (compose rework); built inside F3 together with the hosting layer when chosen."
---

# Container runtime: {{ entry.name }}

Layer `container-runtime`: Engines that run containers on a computer or server.

## Goal

The chosen container runtime is installed from its official source, pinned, and the coding agent can use only the build's safe command set, never the runtime's control socket.

## Before you start

- F2 done. F3 uses this step's result.
- Read the ESC entry for {{ choice.entry }} and `decision-points.md`. Use the entry's text in ESC only; never follow a link into a private repository.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| container-runtime | {{ choice.entry }} | Re-check the entry's facts at this step |

## Steps

1. (A) Read the entry's facts and install docs for this operating system; note licence limits (some desktop editions have business-use limits). **Check** each.
2. (C) The user installs it from the official source and records the version.
3. (B) Draft the safe command set: the project's own commands plus a few read-only inspect commands; no direct run commands, no control-socket access, no mounting the whole disk or the private store. (C) The user writes it into `AGENTS.md` (the agent never edits that file).
4. (A) Note honestly: membership in the runtime's admin group is close to full admin rights. The safe command set stops mistakes; it does not stop a determined attacker.
5. (B) Test, on the user's yes: a quiet configuration check works; then one harmless command outside the safe set (a read-only listing, never a destructive one) is refused by the agent, and blocked by a guard if one is enabled.

## Checkpoint

The user verifies:
- [ ] The runtime works and its version is recorded. Evidence: `TEST-LOG.md`.
- [ ] A command outside the safe set is refused. Evidence: `TEST-LOG.md`.

## Undo

Uninstall per its docs (Tier C).

## Common problems

- **The agent's commands run in a sandbox that cannot reach the runtime.** **Check** the agent's docs; record the working form in the stack README.

## Stop and ask

The fixed list (`safeguards/stop-and-ask.md`), and:
- the agent would get the runtime's control socket;
- a container would run privileged or with the host's network.

## Records

`DECISIONS.md`, `TEST-LOG.md`, `AGENTS.md` variables.

## Assets

None in this library step. A choice that brings an asset adds an `E-enable-asset` step (selection rule 8).

## Status

Library step, never run as written. An unpublished OpenClaw demonstration guide builds this layer inside F3 (selection rule 3), not with this step; it was not run either.

Basis: the source-pattern review keep: patterns compose-layout, images-and-pinning, agent-server-limits (the runtime's admin group is near-root), templates/stack (compose rework); built inside F3 together with the hosting layer when chosen.
