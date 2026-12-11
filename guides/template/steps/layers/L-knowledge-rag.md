---
id: "L-knowledge-rag"
title: "Knowledge, vector and RAG: {{ entry.name }}"
phase: build
kind: core
layers: [knowledge-rag]
entries: ["{{ choice.entry }}"]
decisions: [knowledge-rag]
requires: [F3]
adds_data: true
assets: []
tier_max: B
level: {recommended: 2, highest: 3}
template: {id: "L-knowledge-rag", version: "0.3.0"}
basis: "the source-pattern review keep: patterns backups-and-restore, networking (no published ports for stores), data-and-privacy; model-routing (rework: embeddings by a small model, sensitive text stays local)."
---

# Knowledge, vector and RAG: {{ entry.name }}

Layer `knowledge-rag`: Search by meaning, embeddings, retrieval for assistants.

## Goal

Search by meaning works over the chosen sources: one embedding model recorded, an index that can be rebuilt from its sources, no published ports, and a backup or a tested rebuild.

## Before you start

- The store it uses is running (`L-storage-db`, if shared), and the embedding model is reachable (`L-model-access`).
- Read the ESC entry for {{ choice.entry }} and `decision-points.md`. Use the entry's text in ESC only; never follow a link into a private repository.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| knowledge-rag | {{ choice.entry }} | Re-check the entry's facts at this step |

## Steps

1. (A) Read the entry's facts. **Check** the version and the embedding model's own limits.
2. (B) Record the embedding model and its version: changing it later means rebuilding the index.
3. (B) List the sources it indexes in `DATA-MAP.md`. Sensitive sources are embedded only by a local model, if the data note (F1) says so.
4. (B) The index publishes no port; only the services that query it can reach it (P6, P7).
5. (B) Either back up the index with a restore check, or prove the index can be rebuilt from its sources and time it.
6. (B) Test retrieval with five questions whose answers the user knows.

## Checkpoint

The user verifies:
- [ ] Five known questions find the right source. Evidence: `TEST-LOG.md`.
- [ ] Restore or rebuild worked, with its time. Evidence: `TEST-LOG.md`.
- [ ] No published port for the index. Evidence: `TEST-LOG.md`.

## Undo

Drop the index; it is rebuilt from its sources.

## Common problems

- **Results get worse after a model change.** Old and new embeddings were mixed; rebuild the index.

## Stop and ask

The fixed list (`safeguards/stop-and-ask.md`), and:
- sensitive sources would be sent to an outside embedding provider.

## Records

`DECISIONS.md` (model, sources), `DATA-MAP.md`, `TEST-LOG.md`.

## Assets

None in this library step. A choice that brings an asset adds an `E-enable-asset` step (selection rule 8).

## Status

Library step, never run as written. An unpublished OpenClaw demonstration guide fills in this step by hand; it was not run either.

Basis: the source-pattern review keep: patterns backups-and-restore, networking (no published ports for stores), data-and-privacy; model-routing (rework: embeddings by a small model, sensitive text stays local).
