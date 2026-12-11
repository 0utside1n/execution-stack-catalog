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
| Trading | A chart component that must run inside a host app; one engine per strategy; libraries that must share one Python version range | Open: needs new relation types and stack checks, outside this change |
| Trading | Research-agent output must pass a rules layer before it reaches the engine | Open: needs a new stack check, outside this change |
| Trading | Data flow between layers (data to engine, rules to engine) | Open: needs flow edges in the layer list, outside this change |
| Research | A source-capture layer (collect, normalize) and entries for it | Open: new layer and entries, outside this change |
| Research | Rights per source and operation | Open: new entry block, outside this change |
| Research | Adopt an optional part only when it beats the baseline on a named evaluation | Open: new choice field, outside this change |
| Research | Data contracts of a custom build | Open: outside this change |
| Research | One stack's export feeding another stack | Open: cross-spec links, outside this change |
| Research | Data that must never be stored, and an egress allowlist | Open: tracking-kit rows, outside this change |
| Research | Keyword search through a built-in feature of a chosen database | Open: a catalog fact correction, outside this change |

The guide side of the same review (concrete commands, expected output, order-critical gates and version floors in guide steps) is covered by `guides/template/step-format.md` section 2a. Its effect shows in a generated guide, not in a spec.
