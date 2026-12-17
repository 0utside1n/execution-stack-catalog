# ESC formats v0.1 (DRAFT)

Execution-Safety-Coordination (ESC) is an open, unranked catalog of the parts of a personal AI assistant stack. Readers pick by hosting mode and layer; nothing is pruned or ranked for them.

Machine files are the record. This page explains them.

| File | What it holds |
|---|---|
| `layers.json` | Layer list (expandable; layers can nest with `parent`). |
| `hosting-modes.json` | Ways a piece can run (vendor app, paid hosted, own computer, VPS, free serverless, free service, trial credit). |
| `maturity.json` | Levels for custom work (idea → stable) and status for third-party projects. |
| `entry.schema.json` | One catalog entry: facts only. Format 0.4; 0.1–0.3 files stay valid. |
| `lens.schema.json` | A grading lens: named assumptions, grades and context best-practice labels, each tied to its assumptions. |
| `stack-spec.schema.json` | What a user's choices produce, for an implementing assistant. Format 0.4; 0.1–0.3 files stay valid. |
| `asset.schema.json` | One reusable asset (script, hook, skill, template, module, generator, glue...) with a required verification block. Format 0.2; 0.1 files stay valid. DRAFT, PROPOSED (not approved). |

## Rules for entries

1. Facts only. No rank, score or "best" inside an entry. Grades live in lenses.
2. Every fact that can change (price, free tier, version, licence) has an official source with an access time and a short marker. A summarising fetch is marked `excerpt-only`.
3. `pieces` lists each part that can be hosted differently, with every mode it supports.
4. `relations` are facts about fit (connects to, replaces, overlaps), using entry ids.
   - `layers` lists every layer whose job the product's own documentation says it does, not only the main one. When you add or recheck an entry, read through the whole of `layers.json`. Each extra layer has a source in the entry, and the reason goes in `notes`.
   - Do not tag a layer the product only connects to or resembles. The builder counts a chosen entry as filling its layer, so a wrong tag on a required layer makes a stack look complete when it is not. Say in `notes` why a likely-looking layer was left out.
5. Custom builds use `kind: custom-build` and a `custom_level`; third-party projects use `project_status`.
6. No personal material. Write "the owner" or "a user", never a name.
7. Entries are added, never silently removed. A wrong fact is corrected with a new `checked` date and a source.
8. Optional `pieces[].holds_data` is a boolean sourced for that exact piece. `true` makes the guide plan backup and restore for its user data; it does not claim a working backup or restore. Omitted means unknown, not false. Do not set `false` without evidence.
9. Optional `requires` is a list of hard prerequisite entry or layer IDs for guide ordering. Do not infer it from overlap, compatibility, or a merely optional integration. Omitted means unknown; an explicitly empty list means no known hard prerequisites. Keep IDs unique and do not create cycles. The fields are additive; existing format 0.1 entries remain valid. `checks/esc_check.py` validates field types and ID syntax, and stops on a `requires` target that is neither an entry nor a layer, a target listed twice, an entry that requires itself, and a cycle.

10. Entry format 0.2 adds optional `plan_required`, `quota`, `data_use`, `retired` and `stale_after`. All five require explicit `format_version: "0.2"` when present. Existing 0.1 entries (including legacy omitted version) remain valid; no mandatory migration. The facts describe the surveyed route, not a user's entitlement or authorization. Free does not mean every piece, plan or workload is free; identify the route in the quota scope or notes.
    - One quota object or a nonempty list of objects records distinct published meters. Each has nonempty `unit` and `scope`; optional finite nonnegative numeric `amount`, `reset` and `at_limit`. Omission means unknown; zero is literal zero. Do not repeat the same scope, unit and reset. Distinguish account, project, model, piece, tier, reset, one-time credit, concurrent limit and storage. A published allowance is not remaining balance or a hard spending cap. At-limit behavior is sourced text, not an enforcement policy.
    - `data_use` is scoped sourced text about training, retention or review; never infer permission to send data. Preserve original sources, access times, markers and full/excerpt labels when restructuring facts.
    - `retired` is the confirmed effective whole-entry retirement date (YYYY-MM-DD), not exclusion from a lens or retirement of one login route. Keep the record for history; the stack checker stops on a chosen or explicit undecided selection or instance of a retired entry. Skipped references, lens grades and relations may retain history. The checker does not itself control a viewer, gateway or service.
    - `stale_after` is a positive whole-day (`PnD`) or whole-hour (`PTnH`) ISO 8601 duration for fact recheck, not an automatic edit or a live freshness check. Suggested recheck intervals are 30 days for price/quota and seven days for model availability/retirement; use the shortest applicable window. Missing facets mean unknown, not false or free.

11. Entry format 0.3 adds optional `floors`, `acts_on_accounts`, `deterministic`, `llm_role`, `asset_classes` and `feed`, and needs explicit `format_version: "0.3"` or newer when any is present. Format 0.2 facets stay valid in a 0.3 file. No mandatory migration.
    - Each floor has `min` (the lowest version that meets the reason, as the tool prints it), `reason`, `check` (how a user reads the installed version) and one official `source` with access time. Optional `piece` names the piece; it is required when the entry has more than one piece. A prior report or a lead is not enough for a floor.
    - A floor is a published fact, not proof that a user's installed version meets it. Omitted means no floor is known, not that none exists. Guide steps read floors in a floor check line (`guides/template/step-format.md` section 2a).
    - Optional `acts_on_accounts` (boolean): the entry can place, change or cancel orders or otherwise act on a brokerage or exchange account, paper accounts included, directly or through a built-in or plugin connection. A stack spec that gives such a choice an `approval_tier` lower than C is stopped by the checker, and guide lines that act on it are Tier C. Optional `deterministic` (boolean): the same inputs give the same outputs. Optional `llm_role`: `none`, `optional`, `research` or `core`. Omitted means unknown; `false` is an explicit sourced fact. These are entry-level facts. A tool-level permission scheme such as MCP tool annotations (read-only, destructive) is related but describes one tool call, not a whole product.
    - Optional `asset_classes`: asset classes the entry can model, trade or serve data for (`equities`, `options`, `futures`, `fx`, `crypto`, `rates`, `credit`, `commodities`, `macro`, `prediction-markets`). Optional `feed` for market-data sources: `granularity` (required inside `feed`), `historical`, `live`, `delivery`, `cost`, `terms` as stated text, and booleans `prices`, `option_history`, `adjusted`, `point_in_time`, `delisted`. Omitted means unknown. The text fields follow the DCAT idea of temporal coverage, resolution and access service without its vocabulary, because sources state them in prose. A stated price goes stale: it is as of the entry's `checked` date.

**Version observations.** The entry field `version.latest` is a dated catalog fact as of `checked`, not a minimum requirement, installation default or reproducibility pin. A floor in `floors` is a minimum with its reason and source; it is not a pin either. A generated guide must not copy it as a pin. Choose and verify the artifact version actually used against its official source and record the exact pin and digest or checksum where applicable.

## Rules for assets

1. Every asset has a verification block. `untested` = no listed test has been run in a user's own setup (source-repo CI results may be listed but do not change the status); `partly-tested` = at least one user-side test passed and none failed; `tested` = at least one test was run in a user's setup and every test run in a user's setup passed, with who (a role) and when (listed source-repo CI rows are ignored for this); `failed` = any test failed.
2. The quality verdict (keep, rework, drop) names the official practice sources it rests on, with access times.
3. Guards, scanners and hardening assets never have an enable gate of `none`.
4. The asset names its source repo, path, commit and licence (`license.spdx` holds an SPDX id, where entries use `license.name`). Code is not copied into ESC until it is scrubbed and its licence allows it.

5. In an asset's `runs.requires` list, a stated minimum version is a floor, never a pin. Keep each item a runtime/tool string in the existing format. A floor needs a specific reason (such as a required feature, dependency or security fix) and an official source with access time and marker, explicitly tied to that minimum in the existing `notes` field or a linked distributable evidence receipt. If either is missing, omit the numeric minimum and mark it for recheck; do not invent schema fields or infer a floor from a tested release. This is distinct from entry `requires`, which lists prerequisite IDs.

6. Asset format 0.2 (0.1 files stay valid) adds optional `parts`, `module` and `source.version`, and the kinds `module` and `generator`; any of these needs `format_version: "0.2"`.
   - `parts` names the pieces of a family asset: one or more `core` parts, optional `add-on` parts, or a set of `variant` parts of which a build picks one. Parts are switched on through the asset's own gate. A part's `path` is null when the source is not distributed.
   - Kind `module` is an opt-in change applied to a build under stated conditions. It needs a `module` block: `applies_when` (layer or entry ids, or `any`), `undo`, `must_refuse` (versions of the module that would break a rule) and optional `conflicts` (asset ids).
   - Kind `generator` produces other files or records from inputs (for example a guide from a stack spec).
   - `source.version` is the source's release version, not a revision and not a pin.
   - The part and add-on relation follows the SPDX idea of optional components and variants, and the parent-child layout of software catalogs such as Backstage, without their vocabularies.

## Lenses

A lens is a switchable view. It states its assumptions in plain words. Each grade and each context label names the assumption ids it rests on, so a reader can see why and disagree. No lens is the default.

A context label (`best-practice-in-context`) says "in this situation, this is the usual good choice, because…". `common-choice-in-context` says many users pick it there. `avoid-in-context` names a situation where an option usually fits poorly. No label ever hides an option. A label's reasons stay within the lens's own assumptions.

## Sources and times

Access times are written `YYYY-MM-DD HH:MM Pacific`, meaning fixed UTC-7 (the project's clock convention). When several pages were read in one batch, the batch end time is used. Locators such as RR-n, DC-n or "Hub pointer" refer to the maintainer's private research registry; public readers cannot open them.

## Stack spec

A user's choices become `stack-spec.json` plus a generated `stack-spec.md`. Checks (connects, overlaps, licence, cost known, trial expiry, backup, approvals, credentials, restore drill planned) and gaps (unfilled layers, missing glue, custom work) are worked out from entry facts. The spec records choices only; it never says anything was installed or tested.

Format 0.2 (accepted with 0.1; every 0.1 file stays valid). All new fields are optional; using any of them needs `format_version: "0.2"`.

| Field | Meaning |
|---|---|
| `choices[].excluded_pieces` | Pieces left out on purpose, with an optional reason. |
| `choices[].pending_pieces` | Pieces still open: `need: decision` (use it or not) or `need: mode` (used, but where it runs is not picked). |
| `instances` and `choices[].piece_modes[].instance` | One running copy or account of one piece in one mode. Layers that share a copy name the same instance id. Optional `environment`, `count`, `note`. |
| `environments` | Where self-run pieces run, in order, with role `rehearse` or `live` (for example own computer, then a VPS). An instance's environment has the same mode as the instance. |
| `choices[].build_after` | Layer ids this choice is built after. |
| `choices[].approval_tier` | `A`, `B` or `C`, for this decision and its build step. |
| `choices[].assets` | Assets from `assets/` this choice brings, with `enable: now, later or no`. |
| `choices[].when` | `core`, `optional` or `later` for this choice's build step. |
| `agent_level_default` | Agent control level (1 to 4) a guide starts at. |

Format 0.3 (0.1 and 0.2 files stay valid; a 0.3 file may use every 0.2 field) adds `asset_classes`: the asset classes the stack must handle. A 0.3 spec that lists them has exactly one `asset-classes-covered` check: `ok` when a chosen entry in a layer under `trading` lists each class, `fail` when every chosen trading entry records its classes and one class is in none, `unknown` otherwise. `checks/esc_check.py` recomputes the result from the catalog and stops when it differs.

Rules:

1. In a 0.2 file every piece of a chosen entry is in exactly one place: used (`piece_modes`, one row per mode), excluded or pending. In a 0.1 file a piece left out means "not stated". Every instance is used by at least one `piece_modes` row.
2. Several chosen rows for one layer form a set: all of them are built (for example uptime checks plus notifications under monitoring). An open choice between options is one undecided row. Two chosen rows never name the same entry for the same layer.
3. A chosen row needs an entry. Pieces and modes must be ones the entry lists. Gap `between` ids are entry or layer ids.
4. How a piece is delivered (image, package, hosted service) is an entry fact and is not in the spec.

## Format 0.4 declarations

Earlier entry and spec records remain valid; there is no mandatory migration. New 0.4 fields, source kind, relation types, check names and the rights-unknown gap require explicit format 0.4. This format step declares shapes only; it does not claim the fitness functions or guide steps have been implemented.

| Field | Meaning |
|---|---|
| Entry `kind: source`, `capture_role` | Source versus fetcher/parser/normalizer product. |
| `terms_url`, `license.name`, `access_rights`, `status`, `blocked_by` | Source terms link, SPDX identifier or LicenseRef where known, access conditions, usable/blocked and blocking reason. The existing license object remains unchanged. |
| `rights` | All six operations: fetch, retain, extract, embed, export, publish. Each is an object with status allowed/disallowed/unknown and optional note. Missing permission is never allowed. |
| `rights_evidence[]`, `ai_preferences` | Source type, URL and checked date; optional separately recorded publisher preferences, using the pinned vocabulary revision. Missing publisher signal is not permission. |
| `relations.runs_inside`, `depends_on`, `part_of`, `cross_checks` | Possible hosts (one required), hard runtime dependencies distinct from guide ordering `requires`, composition, symmetric cross-check relation. |
| `runtime.python` | PEP 440 version specifier. |
| `lifecycle` | Renamed, merged or shut-down, effective date, optional successor; whole-entry retirement stays separate. |
| Layer `flow`, `domains` | Directional layer edges and per-domain required layer IDs. Existing optional flags stay intact. New layer IDs are added atomically with their required guide steps; `source-capture` and `trading-rule-library` are reserved for that content work. |
| Spec `domain`, `choices[].source_operations` | Explicit selected domain and source operations, never inferred rights. |
| Choice `admit_when` | Baseline, evaluation, metric, numeric threshold. |
| `custom_work` | Legacy strings or objects with what and contract pointers: path, SHA-256, version and kind (JSON Schema or ODCS). |
| `links` | Other spec ID, dataset, contract reference, version, export/import direction. |
| `never_store`, `egress_allow`, `policy_enforcement` | Forbidden storage categories and exact allowed domains; egress policy is default deny when specified, not runtime enforcement. Each applicable list can record its enforcer or written-only status. Omission is unstated, not authorization. |

The check vocabulary adds `rights-cover-use`, `component-without-host`, `runtime-range-overlap`, `two-engines`, `agent-without-rules-gate`, `flow-incomplete`, `link-contract-match`. The gap vocabulary adds `rights-unknown`. Values are declared here; later checks compute results rather than treating declarations as passing evidence.

### Terms map

| ESC term | Outside vocabulary / boundary |
|---|---|
| fetch | RFC 9309 robots exclusion; robots.txt is not legal authorization. |
| extract | TDMRep text/data mining and ODRL AI data-mining vocabulary. |
| embed | RSL ai-index and ODRL AI index vocabulary. |
| retain, export, publish | Catalog-local terms; no equivalence asserted. |
| license.name, access_rights | SPDX and DCAT dcterms:license / dcterms:accessRights. |
| terms_url | schema.org usageInfo. |
| allowed/disallowed/unknown | Three-state catalog decision inspired by IETF aipref y/n/missing, not the publisher signal itself. |
| depends_on, part_of | Backstage relation vocabulary; runs_inside and cross_checks have catalog-specific semantics. |
| flow.direction | CycloneDX direction vocabulary. |
| runtime.python | PEP 440. |
| admit_when | Promptfoo threshold and baseline evaluation concepts. |
| contracts and links | JSON Schema, ODCS, OpenLineage dataset names and stable reference/version conventions. |

## Unavailable evidence and assets

A catalog record with no distributable evidence sources uses an empty sources array and grade unchecked. It is not a verified product fact. A metadata-only asset with no distributable implementation uses null repo, path and commit, together with copied_into_esc false. A null is not a fabricated revision or installation permission. Existing exact source records remain valid. Historical entries excluded from new selections carry the retirement marker for this distribution; this does not assert that an external product has ceased operation.

## Versioning

Each file carries `format_version` (legacy entry format 0.1 also accepts omission). A change that breaks old files bumps the minor version and adds a line to `CHANGELOG.md`. An additive change may also bump it when the version changes what a missing value means (stack spec 0.2: a missing piece means "not stated" in 0.1 and is an error in 0.2); the checker then accepts both versions.
