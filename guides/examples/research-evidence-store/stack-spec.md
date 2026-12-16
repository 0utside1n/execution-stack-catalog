# Evidence-first research stack — planning only

Status: never built. This is a list of choices, not a build guide, a recommendation or a tested installation. See [stack-spec.json](stack-spec.json), format 0.4. Catalog revision: `f2e84859cdfee73bd28d97c8134e1fe72c1391a7`.

## What it is

A place to collect permitted sources, pull out findings with exact citations, and keep honest records of what was and was not covered. It starts small on your own computer: one database file, keyword search, backups and a coding agent.

## Suggested order

1. Build the evidence store and test it offline on made-up records.
2. Prove that citations, withdrawals, export and restore work.
3. Add one permitted source, and check its usage rights for every step.
4. Compare a local model's findings with a person's.
5. Add vector search, scheduling or a server only if it measurably helps.

## What you still decide

- Which source comes first, and where keys are kept.
- Whether any text may go to a cloud model. By default it may not.
- Whether to add vector search, model routing or a server later.

## Before anyone builds it

- The evidence store app is custom work and does not exist yet.
- Missing usage rights mean "not allowed yet", not "allowed".
- Use the [guide template](../../template/README.md) to turn your finished choices into steps.
