---
id: "M0"
title: "Ready to move"
phase: move
kind: core
layers: []
entries: []
decisions: []
requires: [S-rehearse-change]
adds_data: false
assets: []
tier_max: B
level: {recommended: 2, highest: 3}
template: {id: "M0", version: "0.3.0"}
basis: "Ready-to-move review: rehearsal, restore-tested backups, explicit cutover and rollback, launch readiness checklist; selection rule 2."
---

# Ready to move

## Goal

Verify that a rehearsed build is ready for the move steps, with evidence and the user's recorded readiness decision before M1. This step is not a deployment or live-use approval.

## Before you start

- Rehearse and live environments are present (or both are established by selection rule 2's fallback); a one-environment build has no M0.
- `S-rehearse-change` is done. Review all applicable rehearsal/build checkpoints before M0; each is done with evidence or legitimately skipped with a dated decision. Required, failed, unrun or unresolved checkpoints cannot be skipped to pass this review.
- Read the current stack spec, plan, data map, test log, decisions and open gaps. Confirm the review type and current scope without copying secrets or personal data into records.

## Decisions

Record the rehearsal/live identifiers, reviewed commit or input versions, light or full review and reason, reviewer, date, evidence pointers and the user's readiness outcome (`ready` or `not ready`) in `DECISIONS.md`. Light is allowed only if no chosen entry acts on accounts and the live environment is confirmed not to hold personal data. Full is required if either condition is true or the applicable account capability or personal-data classification remains unresolved; paper accounts count. These are review depths, not action tiers.

## Steps

1. (A) Review all pre-move checkpoints and admission decisions; record gaps and the disposition of legitimate skips. Verify that the reviewed configuration is the one proposed to move. Check that no secret, personal data or live endpoint is present in the rehearsal evidence.
2. (B) Rebuild from a fresh clone of the exact reviewed version with a different project name and non-production secrets or synthetic substitutes in an isolated non-production environment. **Check** the build/run commands against the tool's own documentation. Record version, clone/project identity, input pins, commands or procedure, exit/result, smoke check and evidence in `TEST-LOG.md`; do not print secret values or connect to live accounts. Failed, skipped or unrun is not a pass.
3. (A) Verify a passed restore drill against the relevant backup (date, by, result, backup identifier, restore target and evidence); if evidence is absent or stale for the proposed data/configuration, keep M0 open and arrange an authorized non-production drill. Never overwrite live data. Record where backups will be kept, scope, schedule, access controls, and who is responsible in `DATA-MAP.md` and `TEST-LOG.md`.
4. (A) Write the proposed rollback procedure (trigger, responsible person, reversible version/configuration/data state, recovery sequence and validation); link evidence from rehearsal. Name live monitoring checks, expected signals, alerts, responder, backup/restore responsibilities and stop conditions. If the plan is not recoverable, do not move.
5. (B) Full review only: use non-production or synthetic fixtures to verify account actions are disabled or isolated, access and egress are limited, sensitive data is not exposed, and failure/rollback/restore and monitoring alerts behave as intended. Confirm permissions, data classification, allowed destinations, retention and applicable stop-and-ask gates; record evidence, outstanding issues and a reviewer other than the implementer when the applicable review policy requires one. Do not test with live or paper account actions, real personal data or production secrets. Light review records why these extra checks are not applicable; it still requires Steps 1–4.
6. (A) Present the evidence and unresolved gaps for the user's readiness decision. Record `ready` only when the applicable checks pass and the user verifies the checkpoint. A changed reviewed input or material new gap reopens the review. M1 remains blocked until M0 is done; all later approvals and stop-and-ask gates remain separate.

## Checkpoint

The user verifies:
- [ ] Exact reviewed inputs, rehearsal/live identifiers, review depth and its reason are recorded; required preceding checkpoints are done or legitimately skipped with a decision.
- [ ] A fresh-clone isolated rehearsal with a different project name and non-production secrets passed with saved smoke evidence.
- [ ] A relevant restore drill passed, rollback is written and supported by rehearsal evidence, and live monitoring, backup and responder responsibilities are named.
- [ ] Full review evidence passes when required; otherwise the light review rationale is recorded. No outstanding required or unknown check is treated as passed.
- [ ] The user recorded the readiness outcome and evidence links; M1 explicitly requires this completed checkpoint. No live action was authorized by this review.

## Undo

Do not start the move. Stop the isolated rehearsal under its existing cleanup rules; reopen M0 and record a new readiness decision if inputs or evidence change. Keep the prior evidence and do not touch the live environment.

## Common problems

- **Fresh clone works only with a developer's machine state.** Keep M0 open; make dependencies and inputs reproducible in the approved rehearsal scope.
- **Restore or rollback evidence is stale or missing.** Repeat the permitted drill against the proposed inputs and link the new evidence; do not infer a pass from an earlier different build.
- **Account capability or live data classification is unclear.** Use the full review, resolve the uncertainty, and keep M0 open while any required check is unknown.

## Stop and ask

The fixed list (`safeguards/stop-and-ask.md`), and:
- a required check is failed, skipped, unrun or unresolved; a material gap or changed reviewed input invalidates readiness.
- a proposed check would use production secrets, connect to a real or paper trading account, access real personal data, alter a live system or incur unapproved cost.
- the user has not verified readiness, or any later step would require a separate permission or approval. M0 never supplies that approval.

## Records

`DECISIONS.md`, `DATA-MAP.md`, `TEST-LOG.md`, `GAPS.md`, `checkpoints.yaml`, reviewed input pins and rehearsal/rollback evidence pointers.

## Assets

None. Existing asset gates and separate approvals remain unchanged.

## Status

Library step, never run as written.
