---
id: "L-skills-mcp"
title: "Skills, MCP and gateways: {{ entry.name }}"
phase: build
kind: core
layers: [skills-mcp]
entries: ["{{ choice.entry }}"]
decisions: [skills-mcp]
requires: [F3]
adds_data: false
assets: []
tier_max: C
level: {recommended: 2, highest: 2}
template: {id: "L-skills-mcp", version: "0.3.0"}
basis: "the source-pattern review keep: patterns glue (tool servers read-only first, one token per agent; read third-party code before use) and safety (installing a skill or tool server is stop-and-ask)."
---

# Skills, MCP and gateways: {{ entry.name }}

Layer `skills-mcp`: Tool connections for assistants: MCP servers, connector gateways, skill packs.

## Goal

Agents get tool connections (tool servers, connector gateways, skill packs) one at a time, read-only first, each from a known source, each with its own narrow token.

## Before you start

- The agents that will use the tools are running.
- Read the ESC entry for {{ choice.entry }} and `decision-points.md`. Use the entry's text in ESC only; never follow a link into a private repository.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| skills-mcp | {{ choice.entry }} | Re-check the entry's facts at this step |

## Steps

1. (A) For each tool connection: who publishes it, last update, licence, what it can read and **write**. Vendor's official ones first. **Check** each.
2. (C) Installing third-party code is the user's yes, after the agent has read the code or its manifest.
3. (B) Start read-only. One token per agent per connection, the narrowest scope, never shared.
4. (B) Agents that read untrusted text get no write, send or run tools through any connection.
5. (B) Write each connection in the stack README: what, who uses it, token scope, how to revoke.

## Checkpoint

The user verifies:
- [ ] Each connection works read-only for one real request. Evidence: `TEST-LOG.md`.
- [ ] Each token's scope is written and minimal. Evidence: README.
- [ ] An attempted write through a read-only connection fails. Evidence: `TEST-LOG.md`.

## Undo

Remove the connection and revoke its token.

## Common problems

- **A connection asks for broad scopes.** Look for a narrower one or a read-only mode before accepting.

## Stop and ask

The fixed list (`safeguards/stop-and-ask.md`), and:
- a connection would need write, send, run or money scopes.

## Records

`DECISIONS.md`, stack README, `TEST-LOG.md`.

## Assets

None in this library step. A choice that brings an asset adds an `E-enable-asset` step (selection rule 8).

## Status

Library step, never run as written. No worked example in ESC chooses this layer yet; treat every line as untested until a build records it.

Basis: the source-pattern review keep: patterns glue (tool servers read-only first, one token per agent; read third-party code before use) and safety (installing a skill or tool server is stop-and-ask).
