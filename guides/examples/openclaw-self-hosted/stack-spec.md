# Self-hosted OpenClaw assistant — planning only

Status: never built. This is a list of choices, not a build guide, a recommendation or a tested installation. See [stack-spec.json](stack-spec.json), format 0.4. Catalog revision: `f2e84859cdfee73bd28d97c8134e1fe72c1391a7`.

## What it is

A personal AI agent that runs on your own computer first and on a private server later, with its own database, backups, password vault, task tables, workflows and monitoring. You reach it over a private network; nothing is public.

## Suggested order

1. Container runtime, then one working agent with its dashboard.
2. Backups, and a restore you have seen work.
3. Password vault, then the database.
4. Local models, vector search, task tables and written agent limits.
5. Private network, then the move to the live server.
6. Workflows and monitoring on the live server.

## What you still decide

- Where backups are kept, the server provider, and the main model provider.
- Notes tool, skills, coding agent, the companion apps and attachments.
- How alerts reach your phone.

## Before anyone builds it

- Prove the safety limits on the actual host. A container is not a full safety boundary for an agent.
- Restore a backup into a separate place and open the data.
- Recheck every version, licence and cost; the catalog records dates, not live facts.
- Use the [guide template](../../template/README.md) to turn your finished choices into steps.
