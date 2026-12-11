---
id: "L-monitoring"
title: "Monitoring and alerts: {{ entry.name }}"
phase: build
kind: core
layers: [monitoring]
entries: ["{{ choice.entry }}"]
decisions: [monitoring]
requires: [S-secure]
adds_data: false
assets: []
tier_max: C
level: {recommended: 2, highest: 3}
template: {id: "L-monitoring", version: "0.2.5"}
basis: "the source-pattern review keep: pattern monitoring (one tested channel first, few alerts that say what to do, an independent no-AI check, read-only access for monitors)."
---

# Monitoring and alerts: {{ entry.name }}

Layer `monitoring`: Uptime checks, metrics, logs, dashboards, update notices and phone alerts.

## Goal

The user hears about real problems on their phone, without noise: service down, disk or memory pressure, a missed backup, spend near a cap, and new versions (as a notice).

## Before you start

- At least one service runs. A notification route is chosen. If reaching that route needs glue (a `glue-missing` gap, selection rule 7), this step closes first: it tests alerts on a channel that works without the glue (for example the tool's own built-in notifier, or email), and the glue step then re-runs the alert test on the chosen route. If that glue step is `kind: later`, add a `GAPS.md` row for the untested route.
- Read the ESC entry for {{ choice.entry }} and `decision-points.md`. Use the entry's text in ESC only; never follow a link into a private repository.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| monitoring | {{ choice.entry }} | Re-check the entry's facts at this step |

## Steps

1. (B) One tested notification channel first. (C) If that channel needs a new account or key, the user sets it up.
2. (B) Add an uptime check per service, a heartbeat from each scheduled job, and a few resource rules (disk, memory, repeated restarts, backup age).
3. (B) Each alert says what to do first. Remove alerts that never lead to an action.
4. (B) Monitors that read the runtime or host folders get read-only access; no monitoring tool gets admin rights; agents may read health but never act on it with admin rights.
5. (B) Version notices for pinned pieces are notices, not alarms, and never update anything.
6. (B) An independent check outside the stack, with no AI, notices when the whole host stops answering.
7. (B) Test, on the user's yes: stop one non-critical service on purpose; the alert arrives, then start it and the recovery notice arrives.

## Checkpoint

The user verifies:
- [ ] A test alert of each kind reached the phone, or, when the phone route waits on a glue step, the channel used until then. Evidence: `TEST-LOG.md`.
- [ ] Stopping a service raised an alert and a recovery notice. Evidence: `TEST-LOG.md`.
- [ ] No monitor has write access to the runtime or host. Evidence: build repo file.

## Undo

Stop the monitoring service; remove its checks.

## Common problems

- **Two monitors need a bridge.** That is a glue gap (`G-glue`).

## Stop and ask

The fixed list (`safeguards/stop-and-ask.md`), and:
- a monitor would need the runtime's control socket with write access.

## Records

`DECISIONS.md`, `TEST-LOG.md`, stack README.

## Assets

None in this library step. A choice that brings an asset adds an `E-enable-asset` step (selection rule 8).

## Status

Library step, never run as written. An unpublished OpenClaw demonstration guide fills in this step by hand; it was not run either.

Basis: the source-pattern review keep: pattern monitoring (one tested channel first, few alerts that say what to do, an independent no-AI check, read-only access for monitors).
