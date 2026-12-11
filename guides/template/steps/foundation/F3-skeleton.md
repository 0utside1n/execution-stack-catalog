---
id: "F3"
title: "Skeleton: layout, sources, networks and secrets"
phase: foundation
kind: core
layers: [hosting, container-runtime]
entries: ["{{ choice.entry }}"]
decisions: [container-runtime]
requires: [F2]
adds_data: false
assets: []
tier_max: C
level: {recommended: 2, highest: 2}
template: {id: "F3", version: "0.2.5"}
basis: "the source-pattern review keep: milestone 0.3 structure; patterns compose-layout, images-and-pinning, networking, keys-and-passwords; templates/stack (compose.yaml rework)"
---

# Skeleton: layout, sources, networks and secrets

## Goal

Before any service runs, the build holds its layout and the rules every later step follows: where things run, which sources are trusted, how services reach each other, and how secrets reach services. The user has chosen each one.

## Before you start

- F2 done. This step follows ESC `guides/template/steps/layers/L-hosting.md` and, when a container runtime is chosen, `L-container-runtime.md`; it installs that runtime first.

## Decisions

Six choices, each a `DECISIONS.md` row (`decision-points.md`):

| Choice | What to decide |
|---|---|
| Layout | Which F3 form (selection rule 1): container layout, serverless project, or account checklist |
| Sources | Trust order for software: official, then the vendor's own registry, then community only with a stated reason |
| Pinning | Exact versions with a recorded digest or checksum; or digest in the file |
| Networks | Small private networks per group of services, or one shared network (weaker, the user's choice) |
| Secret delivery | One file per secret, mounted read-only, never a shared environment file |
| Runtime control | The safe command set the agent may use; no access to the runtime's control socket. The user writes it into `AGENTS.md` (Tier C) |

## Steps

1. (A) Read the hosting modes chosen in the spec; pick the F3 form by selection rule 1.
1a. (C) If a container runtime is chosen, the user installs it now, as `L-container-runtime` says.
2. (B) Container layout: one base file for all services and one small override per environment for anything that differs (ports, limits, profiles). Ports appear only in overrides. Set a fixed project name. Pattern: compose layout.
3. (B) Serverless project: one project per deployable unit, configuration in files, secrets only through the platform's secret store, set by the user. **Check** the platform's docs.
4. (B) Account checklist: for each hosted or vendor piece, list the account, plan, cap and export route.
5. (B) Write a names-only example settings file (no values) and the stack README with two tables: what runs (service, version and digest, data location, secret names, backup, export) and networks (network, members, internet yes or no).
6. (A) Validate the configuration quietly (a mode that prints nothing but the exit code). Only the user views full rendered configuration, because it may show secrets.

## Checkpoint

The user verifies (items that do not apply to the chosen form are marked `n/a: <form>` by the user, not by the agent):
- [ ] Quiet validation exits 0. Evidence: `TEST-LOG.md`.
- [ ] No environment file with values is tracked; the example lists names only. Evidence: `TEST-LOG.md`.
- [ ] The base file publishes no port. Evidence: `TEST-LOG.md`.
- [ ] The README states all six choices, each with a Decided row. Evidence: `DECISIONS.md`.

## Undo

Revert the commit. Nothing runs yet.

## Common problems

- **A vendor ships a full example configuration.** Read it; do not copy it whole. Take only what the chosen layout needs.
- **Values differ per machine.** They go in overrides or the names-only settings file, never in the base.

## Stop and ask

The fixed list, and:
- a fact differs from the ESC entry (write a `GAPS.md` row and offer a proposal);
- the user wants a choice that weakens a principle: they may decide knowingly; record why.

## Records

`DECISIONS.md`: six rows. `TEST-LOG.md`: validation. Stack README. The user updates `safe_commands` in `AGENTS.md`.

## Assets

None.

## Status

Library step, never run as written.
