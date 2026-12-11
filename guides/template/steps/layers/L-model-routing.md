---
id: "L-model-routing"
title: "Model routing and gateways: {{ entry.name }}"
phase: build
kind: core
layers: [model-routing]
entries: ["{{ choice.entry }}"]
decisions: [model-routing]
requires: [F3]
adds_data: false
assets: []
tier_max: C
level: {recommended: 2, highest: 2}
template: {id: "L-model-routing", version: "0.3.0"}
basis: "Model and runtime design review; the source-pattern review kept capped narrow keys, model-routing and memory-budget patterns as used by L-model-access; principles P1, P4-P7, P9-P13."
---

# Model routing and gateways: {{ entry.name }}

Layer `model-routing`: Choose and enforce which model or provider serves a request: allowed routes, budgets, quotas and fallbacks.

## Goal

The chosen route or gateway sends a request only to an approved model and provider, within the user's data and spending limits. A route that cannot meet those limits stops instead of silently changing providers or billing.

## Before you start

- F3 done; F1 records the allowed providers, accounts, caps and data note. Any model-access choices needed by this route must be ready first, or built in the same merged step under selection rules 3 and 4.
- Read the ESC entry for {{ choice.entry }} and `decision-points.md`. Use the entry's text in ESC only; never follow a link into a private repository.
- This step uses made-up requests, not live user data. If the route will put user data somewhere new (including retained prompts, logs or caches), settle that decision and the backup and restore plan under rule 5 before any data goes there.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| model-routing | {{ choice.entry }} | Re-check the entry's facts at this step; show allowed routes, data limits and what happens at a limit |

## Steps

1. (A) Read the entry and the official docs for its chosen mode. **Check** supported providers, routing features, allowed data use, logging and cache defaults, plan and quota limits, rate limits, fallback behaviour and what happens at a limit. Distinguish access to a model from choosing a route. (P2, P10-P12)
2. (C) The user chooses allowed providers and models, data classes, maximum spend and usage, and each permitted fallback; none means stop. The user chooses whether any paid route may be used and holds the separate narrow keys in the approved private store. No key is given to the coding agent. **Check** the provider's cap and account options. (P1, P7, P13)
3. (B) Draft the route policy and its checks for review: plain code when sufficient, then the least costly capable allowed model. Reuse the chosen gateway's supported controls before adding glue. Unknown eligibility, stale or unknown remaining allowance, missing data permission, exhaustion or an error must stop or use only a separately allowed route with a known remaining allowance. Keep request identity, bounded attempts and limit handling clear; no automatic paid fallback. **Check** the chosen tool can enforce these controls; record a gap if it cannot. Pin the chosen version. (P3-P5, P7, P10)
4. (C) The user applies account, key, billing and access settings, including any external-provider or network changes. **Check** the actual settings in the official docs. Keep the gateway private; disable prompt and response retention by default where supported. Stop if the data note or cap cannot be enforced. (P1, P6-P7, P13)
5. (B) With the user's yes, rehearse on made-up inputs in a scratch or rehearsal environment: one allowed route, one disallowed route, an exhausted or unknown allowance, and a simulated provider failure. Use local fixtures or a stub for failures; make no real billable test call unless the user has explicitly approved the named provider, data and spend. **Check** the observed route and stop result, and the reported versus allowed usage. Record limits and any untested behaviour. (P8-P11)
6. (B) Record the route choices, exact version, allowed fallback or stop, and evidence in the build records without keys, prompt contents or private user data. Record missing controls in `GAPS.md`; do not treat an unrunnable check as a pass. (P10-P13)

## Checkpoint

The user verifies:
- [ ] A made-up allowed request follows only the approved route; the result and usage are recorded. Evidence: `TEST-LOG.md`.
- [ ] Disallowed route, unknown/exhausted allowance and simulated provider failure stop or use only a pre-approved eligible fallback; no unintended paid route. Evidence: `TEST-LOG.md`.
- [ ] The user confirms the data note, cap and credential boundary; no retained user data is introduced without its rule 5 plan. Evidence: `DECISIONS.md`, `DATA-MAP.md` if applicable.
- [ ] Any gap or unrun check is explicit, and the route is not enabled when a required control is unproven. Evidence: `GAPS.md`, `TEST-LOG.md`.

## Undo

Stop routing through the new gateway; return to the previously approved route or stop requests. Restore the prior pinned policy in rehearsal first; the user revokes any dedicated keys and changes the account settings. Usage already billed or text already sent outside cannot be undone.

## Common problems

- **A route changes provider when one fails.** Check the allowlist, fallback order and limit handling; disable the route until the tests show it stays inside the user's choices.
- **A quota is not available in time to decide.** Check the gateway's accounting and data freshness; close that route rather than assume credit remains.

## Stop and ask

The fixed list (`safeguards/stop-and-ask.md`), and:
- a provider, model, data destination or fallback is not in the user's choices;
- a cap is missing, stale, exceeded or would allow an unapproved charge;
- the gateway would retain or forward user data outside the agreed boundary, or a key would reach the agent;
- a required routing control cannot be shown to work.

## Records

`DECISIONS.md`, `TEST-LOG.md`, `GAPS.md`, `DATA-MAP.md` if data is added, stack README.

## Assets

None in this library step. A choice that brings an asset adds an `E-enable-asset` step (selection rule 8).

## Status

Library step, never run as written. No worked example in ESC chooses this new layer yet; treat every line as untested until a build records it.

Basis: Model and runtime design review; the source-pattern review kept capped narrow keys, model-routing and memory-budget patterns as used by L-model-access; principles P1, P4-P7, P9-P13.
