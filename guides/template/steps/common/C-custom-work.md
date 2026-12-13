---
id: "C-custom-work"
title: "Custom work: {{ gap.what }}"
phase: build
kind: core
layers: []
entries: []
decisions: []
requires: []
adds_data: false
assets: []
tier_max: B
level: {recommended: 2, highest: 3}
template: {id: "C-custom-work", version: "0.4.0"}
basis: "the source-pattern review keep: patterns glue and model-routing (rework, preferences removed); principles 3, 4 and 10; selection rule 7"
---

# Custom work: {{ gap.what }}

## Goal

Build only the gap no catalog entry fills, with a small, visible implementation, pinned data contracts where applicable, and evidence for its maturity. ESC owns the outer stack, plan, approvals, tracking and cross-stack interface; Spec Kit supplies the inner custom-work design and implementation artifacts.

## Before you start

- Read the spec's `custom_work` list and the `gaps` row for this item. Match a legacy string or a format 0.4 object by its `what`; do not reinterpret a legacy string as a contract or force unrelated migration.
- Read the relevant `links`, `never_store`, `egress_allow` and `policy_enforcement` declarations and the current `DATA-MAP.md`. An absent declaration is unstated, not permission. When egress is specified, default deny: an empty list permits no domains. A declaration or `written-only` enforcer is not proof of runtime enforcement.
- If the filled step introduces user data, mark that step as adding data and retain the existing backup/restore and safety ordering. Resolve any missing scope or higher approval before implementing.
- Read `formats/maturity.json` in ESC: custom work starts at the lowest level and moves up only with evidence.

## Decisions

| Choice | What to decide |
|---|---|
| Approach | The simplest thing that could work, after `G-glue` step 1's search found nothing to reuse |
| Data interface | Which records and ports are needed; which JSON Schema version and exact bytes are agreed; whether an optional ODCS export adds value |
| Stack boundary | Which counterpart, dataset, direction, version and contract reference are explicitly agreed; what remains forbidden to store or send |

## Steps

1. (A) Search again for something maintained that does this (`G-glue` step 1). If found, propose using it instead: a guide proposal that replaces this step, which the user applies.
2. (B) Write the inner design using the Spec Kit artifact structure (existing approved tooling only, or equivalent files by hand; no fork, new extension or guard activation). Keep a short README pointer to the feature artifacts and what the build may touch, failure and removal paths.
   - `spec.md`: independently testable user scenarios, requirements, success criteria and refusal/escalation cases. Explicitly request contract and integration tests for data interfaces; the upstream task template makes tests optional unless requested. Route unresolved clarification markers to `GAPS.md` as questions.
   - `plan.md`: name the actual feature paths, dependencies, constraints, `data-model.md` and `contracts/` when applicable. Its Constitution Check must pass before research and be rechecked after design; include the outer ESC plan, scope, backup, approvals, `never_store` and `egress_allow`. An inner constitution may narrow these, never widen them. Missing or contradictory authority stops the affected action.
   - `tasks.md`: trace tasks to requirements, actual files and contract tests. Carry the filled ESC action tiers and approval boundaries into the tasks; no task tick, constitution claim or checklist mark replaces an ESC approval or verified checkpoint. Raise affected tiers when the outer rules require it; never lower them.
   - Source: [Spec Kit v1.5.0 templates at the pinned revision](https://github.com/github/spec-kit/tree/425e9b14305d3e19547f36b9371c849c96fe6a74/templates) (spec, plan, tasks, constitution). These artifacts are inner inputs, not a second stack selector or evidence register.
3. (B) For each custom record interface, write a JSON Schema in the build repo. Use format 0.4 `custom_work[].contracts` pointers: relative path resolved within the agreed build root, SHA-256 of the exact complete file bytes, version and `kind: json-schema`. An ODCS export contract may be added with `kind: odcs`, but cannot replace the record schema. A non-record custom item may remain a legacy string; do not invent a contract where no interface exists. Record the contract's versioning, invalid input handling and retraction/supersession semantics. A retraction is an explicit new record referencing the prior record, not silent deletion; validate its timestamp and referent, preserve earlier evidence, reject self-links, missing referents and cycles. A superseding record names what it supersedes. JSON Schema validates record shape; referential and lifecycle checks need separate semantic tests.
   - For a cross-stack port, each spec records `links[]` with the other spec ID, same dataset, exact stable `contract_ref` and version, and opposite `direction` (`export`/`import`). Resolve both pins to agreed contract bytes and verify SHA-256 before use. Check both sides, not just one declaration; missing counterpart, ambiguous reference, direction/version/dataset mismatch or different contract bytes leaves the link unverified. Record the existing `link-contract-match` result when the checker actually runs; a shape-valid spec alone is not a pass. Do not send data or create a live connection just to check this interface.
   - A changed contract hash invalidates prior contract-dependent evidence even if the version string did not change. Reopen the affected checkpoint through the existing guide proposal/tracking workflow, keep the previous hash and evidence, reconcile both endpoints and re-run applicable tests before accepting a new pin. Do not silently refresh a checksum or treat an unversioned breaking change as compatible.
   Gate: the design, constitution check, exact contract pins and matching counterpart declarations (if applicable) are reviewed; unresolved safety or compatibility questions remain open, and no unauthorized data operation proceeds.
4. (B) Build in the build repo only, with a header comment like glue. Prefer plain code over a model: rules first, a small model only where rules cannot decide, a capable model only for work that needs it. If a model is used, force the output shape, check it, retry once, then hand to the next tier or to the user. Sensitive text never goes to an outside API. Do not treat the inner plan as authority to store, send, enable or spend; implement only the outer-approved scope.
5. (B) Run approved tests with synthetic or otherwise explicitly permitted samples first, including at least one refusal or escalation. For a record interface include valid and malformed records, unknown version, retraction and supersession (missing or cyclic referents), changed-hash invalidation, and a matching and mismatching counterpart (if applicable). Check the never-store and default-deny egress behavior with safe fixtures; do not exercise a forbidden destination. Write actual command, expected and observed result and contract hash to `TEST-LOG.md`; skipped or not-run is not pass. Record unresolved cases in `GAPS.md` and leave affected checkpoints open.
6. (B) Write its maturity level in the stack README, no higher than verified evidence supports.

## Checkpoint

The user verifies:
- [ ] The design note and inner spec/plan/tasks pointers match what was built, including the Constitution Check and outer tier boundaries. Evidence: README diff and feature artifact paths.
- [ ] Applicable record schemas have verified path, version, exact SHA-256 and JSON Schema validation; optional ODCS does not substitute. Counterpart link, version, direction, dataset and hash are reconciled, or the affected checkpoint stays open. Evidence: spec pointers and `TEST-LOG.md`.
- [ ] Applicable storage and egress declarations, actual enforcement and open gaps are recorded without claiming written-only rules are enforced. Evidence: `DATA-MAP.md`, `TEST-LOG.md`, `GAPS.md`.
- [ ] The tests ran, including a refuse or escalate case. Evidence: `TEST-LOG.md`.
- [ ] The maturity level is written and no higher than the evidence supports. Evidence: README.

## Undo

Remove it using the approved removal path (its header says how) and revoke any token it used within the applicable approval. Preserve prior contract and test evidence; coordinate version withdrawal or explicit retraction with the counterpart before removing its interface. Do not silently delete records or claim previously exported bytes can be recalled.

## Common problems

- **Contract hash changes.** Reopen the affected checkpoint; version and reconcile the counterpart, then repeat tests.
- **One spec claims a matching link.** Verify the reciprocal declaration and exact contract bytes; otherwise keep it unverified.
- **A task is ticked but a test is absent.** Leave the ESC checkpoint open and record the missing evidence.
- **It grows.** If it needs more than a small file or two, stop and ask whether a catalog entry or a different stack choice would be better.

## Stop and ask

The fixed list, and: the custom work would hold a secret, send messages outside, or spend money; an inner task would exceed an outer gate; a contract or counterpart is missing, mismatched or unapproved; a forbidden storage or egress operation is requested.

## Records

Stack README (feature pointers and maturity), `stack-spec.json` (contract pointers and links), `DATA-MAP.md` (actual data and egress scope), `TEST-LOG.md` (test results and exact contract hash), `GAPS.md` (clarifications, unverified enforcement and anything left open) and `checkpoints.yaml` through the existing workflow. Offer an ESC proposal if the work could become a catalog pattern.

**Synthetic interface example (illustrative only, not a test receipt or permission).** The build-relative file `contracts/synthetic-record.schema.json` would contain the following UTF-8 JSON, with LF line endings and one final LF. Its SHA-256 is `4eb66054a2fdac3390a6aea9bce467418cdb501d57599c2b8182ac7d5b562c9a`. The path is build-relative. Standalone illustrative copies are in `spec/examples/contract-link/` in the catalog.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "urn:example:synthetic-record:1.0.0",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "record_id",
    "version",
    "status"
  ],
  "properties": {
    "record_id": {
      "type": "string",
      "minLength": 1
    },
    "version": {
      "const": "1.0.0"
    },
    "status": {
      "enum": [
        "active",
        "retracted"
      ]
    },
    "supersedes": {
      "type": "string",
      "minLength": 1
    },
    "retracted_at": {
      "type": "string",
      "format": "date-time"
    }
  },
  "if": {
    "properties": {
      "status": {
        "const": "retracted"
      }
    }
  },
  "then": {
    "required": [
      "supersedes",
      "retracted_at"
    ]
  },
  "else": {
    "not": {
      "required": [
        "retracted_at"
      ]
    }
  }
}
```

Two minimal format 0.4 spec examples, producer and consumer respectively, reference those same bytes and version. The empty `checks` arrays are deliberate: no result is asserted. The empty egress list and written-only enforcement are declarations only, not permission or proof of enforcement.

```json
{
  "format_version": "0.4",
  "spec_id": "synthetic-producer",
  "catalog_ref": "12cd430b380429cc20e26b6a6f619e0d28011e3e",
  "created": "2026-01-01",
  "choices": [],
  "checks": [],
  "gaps": [
    {
      "what": "Synthetic record adapter",
      "kind": "custom-work"
    }
  ],
  "custom_work": [
    {
      "what": "Synthetic record adapter",
      "contracts": [
        {
          "path": "contracts/synthetic-record.schema.json",
          "sha256": "4eb66054a2fdac3390a6aea9bce467418cdb501d57599c2b8182ac7d5b562c9a",
          "version": "1.0.0",
          "kind": "json-schema"
        }
      ]
    }
  ],
  "links": [
    {
      "to_spec": "synthetic-consumer",
      "dataset": "synthetic-records",
      "contract_ref": "contracts/synthetic-record.schema.json",
      "version": "1.0.0",
      "direction": "export"
    }
  ],
  "never_store": [
    "credentials",
    "personal data"
  ],
  "egress_allow": [],
  "policy_enforcement": {
    "never_store": {
      "enforced_by": "written-only"
    },
    "egress_allow": {
      "enforced_by": "written-only"
    }
  }
}
```

```json
{
  "format_version": "0.4",
  "spec_id": "synthetic-consumer",
  "catalog_ref": "12cd430b380429cc20e26b6a6f619e0d28011e3e",
  "created": "2026-01-01",
  "choices": [],
  "checks": [],
  "gaps": [
    {
      "what": "Synthetic record adapter",
      "kind": "custom-work"
    }
  ],
  "custom_work": [
    {
      "what": "Synthetic record adapter",
      "contracts": [
        {
          "path": "contracts/synthetic-record.schema.json",
          "sha256": "4eb66054a2fdac3390a6aea9bce467418cdb501d57599c2b8182ac7d5b562c9a",
          "version": "1.0.0",
          "kind": "json-schema"
        }
      ]
    }
  ],
  "links": [
    {
      "to_spec": "synthetic-producer",
      "dataset": "synthetic-records",
      "contract_ref": "contracts/synthetic-record.schema.json",
      "version": "1.0.0",
      "direction": "import"
    }
  ],
  "never_store": [
    "credentials",
    "personal data"
  ],
  "egress_allow": [],
  "policy_enforcement": {
    "never_store": {
      "enforced_by": "written-only"
    },
    "egress_allow": {
      "enforced_by": "written-only"
    }
  }
}
```

For example, a record with `record_id` "sample-1", `version` "1.0.0" and `status` "active" is structurally valid. A later record "sample-2" with status "retracted", `supersedes` "sample-1" and an explicit UTC `retracted_at` can retract it. The consumer must resolve the referent and preserve history; an absent referent, self-reference or cycle is invalid even if shape validation succeeds. No network transfer is implied.

## Assets

None.

## Status

Library step, never run as written.
