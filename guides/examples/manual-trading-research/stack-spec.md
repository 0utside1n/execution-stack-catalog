# Manual trading research workspace — illustrative stack

Status: example only; not a tested installation, a recommendation, a person's configuration, or authority to act. See [stack-spec.json](stack-spec.json), format 0.4. Catalog revision: `ca2484d8ef21a86347d62736742ec836d078559b`. The [guide template](../../template/README.md) explains how a selected spec becomes a private build guide. The example deliberately leaves material decisions open.

## Layers and choices

- Native charting, rules and native backtesting: `tradingview-platform` and `pine`, using the catalog's vendor-app pieces. These are hypothetical selections; the same vendor service is used for charting and native analysis.
- Workspace and workflow alternatives: `opentraderworld` and `n8n` are undecided candidates, not an adopted or installed combination. Check license, exact release, permitted interfaces, resource use and placement; the catalog's workspace entry does not establish journal or backtest layer compatibility.
- Independent market data, journal, storage, retrieval, monitoring, approvals, recovery and credential handling remain undecided. The broker gateway is skipped: manual broker operation is outside the example. No order-capable route is authorized.

## Boundaries and interfaces

1. Native charting and analysis stay human-readable. No external automated collection, scraping, webhook ingestion or machine analysis of restricted chart-platform data. A separate authorized independent source must establish its rights for every intended operation.
2. Permitted independent data can later be staged with source, instrument, currency, UTC timestamp, revision, freshness, content digest and rights. Reproducibility needs exact input revisions, costs, gaps and test conditions. Native and independently sourced backtests are not automatically equivalent.
3. A journal can consume separately permitted broker exports, reconcile source totals and deduplicate corrected or partial fills. The broker is authoritative for actual fills. No broker write, credentials, paper trading or automated order execution is part of the example.
4. An observation is distinct from an order. A future observation contract may contain a schema version, stable observation identifier, rule revision, instrument and confirmed bar time; it must not carry an executable order or account instruction. An observation does not authorize transmission or scoring of restricted data.
5. A research producer may offer a versioned, read-only snapshot of reviewed findings, citations, relationships and retractions, with manifest hashes and a policy watermark. Consumer validates the actual peer contract, permissions, review state and withdrawals; no source writeback. A derived lexical/vector index must be rebuildable, and canonical evidence wins over stale index results. No machine-readable peer link is asserted until counterpart and contract are verified.
6. Optional workflows should preserve intake receipts, deterministic event IDs, permission and revision checks, reconciliation, retry bounds and failure states. Display is not control authority. Separate planned resources from actual observed state; a presentation surface never grants account access.

## Qualification before a real build

Pin releases and prove operation-specific rights, resource and cost eligibility. Verify synthetic import reconciliation, duplicate and correction handling, reproducible independent backtests, negative order-bypass tests, recovery/retry/restore, and snapshot/retraction checks. Determine approved destination, placement and authority before any actual action. The policy declarations in this example are written-only, not enforced.

The example is a data file and its plain-words brief. It is intentionally incomplete and is not a generated plan, a runtime test, or a deployment. Catalog checks can validate references and flag missing layers; they cannot establish legal entitlement, actual connections, safety or installation.
