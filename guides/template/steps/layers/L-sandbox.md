---
id: "L-sandbox"
title: "Sandboxes and remote runners: {{ entry.name }}"
phase: build
kind: core
layers: [sandbox]
entries: ["{{ choice.entry }}"]
decisions: [sandbox]
requires: [F3]
adds_data: false
assets: []
tier_max: C
level: {recommended: 2, highest: 2}
template: {id: "L-sandbox", version: "0.3.0"}
basis: "Model and runtime design review; the source-pattern review patterns keys-and-passwords, networking, images-and-pinning and agent-server-limits as used by L-serverless and L-container-runtime; principles P1, P4-P10 and P13."
---

# Sandboxes and remote runners: {{ entry.name }}

Layer `sandbox`: Isolated environments for running agent or untrusted code on demand, including local execution confinement and remote runner lifecycle controls.

## Goal

The chosen sandbox confines a made-up task to its approved execution and data boundary, with a tested stop path and bounded usage. The user knows what the confinement covers and what it does not cover.

## Before you start

- F3 done. The chosen hosting or local runtime and any required dependencies must be ready first; use rule 4 and the entry's actual prerequisites, not a guessed dependency.
- Read the ESC entry for {{ choice.entry }} and `decision-points.md`. Use the entry's text in ESC only; never follow a link into a private repository.
- Use a disposable scratch or rehearsal area, not real user data, the private store or production credentials. If later work will introduce persistent user data, plan the data step and backup and restore under rule 5 first.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| sandbox | {{ choice.entry }} | Re-check the entry's facts at this step; distinguish local command confinement from a managed runner and record the isolation limits |

## Steps

1. (A) Read the entry and official docs for the chosen mode. **Check** isolation boundary, supported commands or tools, host and filesystem access, network defaults, identity and secrets, duration, resource limits, plan and billing behaviour, persistence, and supported start/status/stop or equivalent local controls. Do not call a container or a permission prompt a proven security boundary. (P2, P10-P12)
2. (C) The user chooses the account or local runtime, allowed inputs and outputs, resource and spending limits, allowed network access, maximum run time and who may start or stop work. The user holds the credentials; no private store, host-wide access or production credentials go to the sandbox. **Check** the chosen tool can enforce the boundary. (P1, P6-P7, P13)
3. (B) Draft the sandbox configuration or runner adapter for review using the chosen tool's supported interface. Pin versions, use a narrow identity and a disposable work area, make network access private or off unless separately approved, and specify limits and cleanup. Reuse built-in controls first. If any deny rule or write boundary relies on the sandbox, set the tool's fail-closed option so it refuses to run instead of running unconfined when the sandbox cannot start (Claude Code: `sandbox.failIfUnavailable: true`; on native Windows, where its sandbox is unsupported, Claude Code then will not start, so use WSL2). Do not count on a permission deny rule alone to stop writes made by shell scripts. **Check** each setting against the selected mode, including what the tool does when the sandbox fails or runs in a hosted environment; note any unsupported operation in `GAPS.md`. (P3-P7, P10)
4. (C) The user applies sign-in, keys, account, billing, firewall, host-admin or network settings. **Check** the official instructions. If a cap or boundary cannot be applied, stop rather than starting a less restricted or unapproved runner. (P1, P6-P7, P13)
5. (B) With the user's yes, run a harmless made-up task inside the approved disposable area; verify the output and the reported execution state. Test confinement with only synthetic canary data and a harmless outside-boundary request that should be denied, without reading real host or user files. Judge each write test by the file's state on the host, not by the task's own output: inside a sandbox a blocked folder can appear writable and report success while the real file is unchanged. Test the supported stop/timeout path and confirm the task no longer runs; use a local safe fixture for limit cases, not real quota exhaustion. **Check** the actual mode's behaviour; for local command confinement use its supported equivalent controls and mark unsupported remote operations not applicable. No paid remote run without explicit scoped approval. (P8-P10)
6. (B) Record the pinned version, supported controls and their limits, start/result/stop evidence, and approved cleanup procedure. Record unrun checks or weak boundaries in `GAPS.md`; do not treat an unrun test as a pass. Leave any real data import and permanent workload for separately approved work. (P10-P13)

## Checkpoint

The user verifies:
- [ ] A harmless made-up task completes only in the approved area; version and output are recorded. Evidence: `TEST-LOG.md`.
- [ ] The tested outside-boundary request is denied; the scope and limitations of the isolation are recorded. Evidence: `TEST-LOG.md`, `GAPS.md` if a control is unavailable.
- [ ] The stop or timeout path works for the chosen mode; the execution is no longer running and any billed usage is recorded. Evidence: `TEST-LOG.md`.
- [ ] The user confirms the data, credential and spending boundary, and knows what may remain after the run. Evidence: `DECISIONS.md`, `DATA-MAP.md` if persistent data is introduced in an approved data step.

## Undo

Stop the disposable execution using the chosen tool's supported stop path; return to the previously approved configuration. The user revokes dedicated credentials and authorizes any deletion of real data or persistent resources. Charges already incurred and data already sent outside cannot be undone.

## Common problems

- **A task needs an operation outside the confinement.** Check whether the operation is required and supported; do not disable the boundary to make the test pass.
- **A runner cannot confirm it stopped.** Check its lifecycle and billing state; do not start another run until the user knows the first one's state.

## Stop and ask

The fixed list (`safeguards/stop-and-ask.md`), and:
- the proposed run would reach real host or user data, a production credential, the private store or an unapproved network destination;
- confinement, stop controls, maximum usage or billing limits cannot be verified;
- a privileged mode or a wider permission would be needed;
- an outside-boundary request succeeds, or the execution cannot be confirmed stopped.

## Records

`DECISIONS.md`, `TEST-LOG.md`, `GAPS.md`, `DATA-MAP.md` if data is added, stack README.

## Assets

None in this library step. A choice that brings an asset adds an `E-enable-asset` step (selection rule 8).

## Status

Library step, never run as written. No worked example in ESC chooses this new layer yet; treat every line as untested until a build records it.

Basis: Model and runtime design review; the source-pattern review patterns keys-and-passwords, networking, images-and-pinning and agent-server-limits as used by L-serverless and L-container-runtime; principles P1, P4-P10 and P13.
