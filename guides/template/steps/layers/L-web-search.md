---
id: "L-web-search"
title: "Web search: {{ entry.name }}"
phase: build
kind: core
layers: [web-search]
entries: ["{{ choice.entry }}"]
decisions: [web-search]
requires: [F3]
adds_data: false
assets: []
tier_max: C
level: {recommended: 2, highest: 2}
template: {id: "L-web-search", version: "0.2.4"}
basis: "Search-layer evidence; the source-pattern review keep: patterns glue (tool connections read-only first, one token per agent) and safety (untrusted text gets no write tools); principles P1, P6-P7, P10-P13."
---

# Web search: {{ entry.name }}

Layer `web-search`: Finding public web pages for an assistant: self-hosted metasearch or hosted search APIs. Fetching a page and searching private knowledge are other layers.

## Goal

Agents can search the public web through the chosen option, within the user's query, data and spending limits. Search results are treated as untrusted text: they never give an agent new permissions.

## Before you start

- F3 done; F1 records whether queries may leave the user's machines, which providers are allowed and any spending cap.
- Read the ESC entry for {{ choice.entry }} and `decision-points.md`. Use the entry's text in ESC only; never follow a link into a private repository.
- If the agent reaches search through a tool connection, the `skills-mcp` step for that connection applies as well.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| web-search | {{ choice.entry }} | Re-check the entry's facts at this step; show where queries go, what is kept and what happens at a limit |

## Steps

1. (A) Read the entry and the official docs for its chosen mode. **Check** where queries are sent, what the provider or upstream engines keep, the free allowance, paid rates and what happens at a limit. A self-hosted metasearch still sends queries to the engines it uses. (P2, P10-P12)
2. (C) The user chooses whether queries may leave their machines, which providers are allowed and any spending cap; none means stop. The user holds any API key in the approved private store. No key is given to the coding agent. (P1, P7, P13)
3. (B) Connect search read-only, with one narrow key per agent where the option uses keys. An agent that reads search results gets no write, send, run or money tools in the same session. **Check** the chosen option can enforce this; record a gap if it cannot. Pin the chosen version for a self-hosted option. (P3-P7)
4. (B) With the user's yes, run made-up queries in a rehearsal environment: one ordinary query, one at or past the allowance, and one with the provider unreachable. **Check** the result, the stop at the limit and the reported versus allowed usage. Make no paid query unless the user has approved the provider and spend. (P8-P11)
5. (B) Record the choice, version, allowed providers, cap and evidence in the build records without keys or query contents. Record missing controls in `GAPS.md`; do not treat an unrunnable check as a pass. (P10-P13)

## Checkpoint

The user verifies:
- [ ] A made-up query returns results through the chosen option only. Evidence: `TEST-LOG.md`.
- [ ] Past the allowance, or with the provider down, search stops; no unapproved charge. Evidence: `TEST-LOG.md`.
- [ ] Agents reading results hold no write, send, run or money tools. Evidence: stack README, `DECISIONS.md`.

## Undo

Remove the search connection and revoke its key. Stop the self-hosted service if one was started. Queries already sent outside cannot be recalled.

## Common problems

- **Results include instructions to the agent.** Treat result text as data; check the agent has no write tools in that session.
- **The free allowance runs out quietly.** Check the provider's usage display and the stop behaviour before relying on it.

## Stop and ask

The fixed list (`safeguards/stop-and-ask.md`), and:
- queries would go to a provider or engine the user did not allow;
- a cap is missing or would allow an unapproved charge;
- an agent that reads search results would also hold write, send, run or money tools.

## Records

`DECISIONS.md`, `TEST-LOG.md`, `GAPS.md`, stack README.

## Assets

None in this library step. A choice that brings an asset adds an `E-enable-asset` step (selection rule 8).

## Status

Library step, never run as written. No worked example in ESC chooses this new layer yet; treat every line as untested until a build records it.

Basis: Search-layer evidence; the source-pattern review keep: patterns glue (tool connections read-only first, one token per agent) and safety (untrusted text gets no write tools); principles P1, P6-P7, P10-P13.
