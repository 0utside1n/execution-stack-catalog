# Acceptance examples

Two stack specs drawn from real, separately maintained stacks: an options-focused trading research stack and an evidence-first research stack. They are acceptance cases for the catalog formats. If the formats cannot say something one of these stacks needs, that is listed below as a gap, either closed or open with a reason. Neither spec is a recommendation, and neither has been built from this catalog.

`checks/test_guide_checks.py` (class `AcceptanceSpecs`) checks both specs against the schema and the stack checks. It also checks that the trading spec is stopped when its order-capable engine is given an approval tier below C, and that its asset-class coverage is recomputed from the catalog.

They live here, not under `stacks/`, because `stacks/` is for a user's own private exports.

## What the specs could not say before, and where that stands

| Spec | Need | Status |
|---|---|---|
| Trading | Market-data feed facts: history, live, granularity, delivery, cost and terms, adjusted, point-in-time, delisted, option history | Closed: entry `feed` (entry format 0.3) |
| Trading | Whether a part can place orders or act on an account, whether it is deterministic, and the role of a language model in it | Closed: entry `acts_on_accounts`, `deterministic`, `llm_role`. A spec giving such a choice a tier below C is stopped |
| Trading | The asset classes the stack trades, and which entries cover them | Closed: entry and spec `asset_classes`, check `asset-classes-covered` |
| Trading | A chart component that must run inside a host app; one engine per strategy; libraries that must share one Python version range | Closed for representation and static checks: `runs_inside`, `runtime.python`, `component-without-host`, `two-engines`, `runtime-range-overlap`. Actual package solvability and strategy parity are not established. |
| Trading | Research-agent output must pass a rules layer before it reaches the engine | Closed for static warning: `agent-without-rules-gate`; the guide retains a separate runtime gate. |
| Trading | Data flow between layers (data to engine, rules to engine) | Closed for recorded trading edges: `flow`, `domains`, `flow-incomplete`; actual data transfer is not tested. |
| Research | A source-capture layer (collect, normalize) and entries for it | Closed: `source-capture` layer, catalog entries and guide; no source collection is activated. |
| Research | Rights per source and operation | Closed for representation and static checking: `rights`, `rights_evidence`, `source_operations`, `rights-cover-use` and `rights-unknown`; unresolved rights remain gaps. |
| Research | Adopt an optional part only when it beats the baseline on a named evaluation | Closed for design: `admit_when`, decision ordering and evidence tables; no real candidate evaluation or admission is claimed. |
| Research | Data contracts of a custom build | Closed for design: `custom_work[].contracts`, hash checks and synthetic contract examples. Real record lifecycle and deployment remain unverified. |
| Research | One stack's export feeding another stack | Closed for declarations: reciprocal `links`, contract version/hash checks and synthetic examples. No transfer or production interoperability is claimed. |
| Research | Data that must never be stored, and an egress allowlist | Closed for representation: `never_store`, `egress_allow`, policy tracking and written-only gap rows. Runtime enforcement remains unverified. |
| Research | Keyword search through a built-in feature of a chosen database | Closed for representation: SQLite FTS5 piece; acceptance examples record it pending, not selected. |

The guide side of the same review (concrete commands, expected output, order-critical gates and version floors in guide steps) is covered by `guides/template/step-format.md` section 2a. Its effect shows in a generated guide, not in a spec.
