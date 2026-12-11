# Stop and ask: the fixed list (template 0.2.4, DRAFT)

Every step's **Stop and ask** section starts with this list, then adds its own items. "Stop and ask" means: do nothing more, say plainly what was about to happen and why it needs the user, and wait.

1. Anything would open a port to the internet, or listen on all network addresses.
2. Anything would touch live data: restore over it, migrate it, delete it, or move it.
3. Any Tier C action is next (`levels-and-tiers.md`).
4. A secret value appears anywhere (output, a file, a message). Do not repeat it; tell the user to rotate it.
5. A step would install or enable third-party code: an extension, plugin, skill, tool server, or catalogued asset.
6. A step would give an agent a tool that writes, sends messages, runs commands, or touches money.
7. Anything costs money or could start costing money.
8. A fact the step relies on differs from its source, or is still marked **Check**.
9. The action cannot be explained in three plain lines.
10. A check fails twice in a row.
11. The step would change `guide/`, `AGENTS.md`, the agent's settings, or a safeguard.

Basis: the source-pattern review rated the guide's milestone format **keep**, including its stop-and-ask sections, and its `safety.md` pattern **rework** (one owner-specific rule). This list gathers the stop-and-ask items that recur across the guide's milestones and its safety pattern, rewritten stack-neutral (design v0.1 section 3.6).
