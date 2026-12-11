# Decision points (template 0.3.0, DRAFT)

How a guide step presents a choice. Used by every step that lists a layer under **Decisions**, and by every decision step (`D-decide-layer`).

1. **Read** the ESC entries for the layer (every entry tagged for it), the entries the earlier choices depend on, and the build's earlier decisions in `tracking/DECISIONS.md`.
2. **Check that the facts are still true.** Open each option's official link. Check the version, licence, price or free-tier limits, and anything the step relies on. Say what changed since the entry's `checked` date. An entry fact marked `lead-only` or `excerpt-only` has not been checked in full; say so.
3. **Present by tier.**
   - **Small, reversible choices inside the build** (a folder name, a file layout): recommend one option, name one alternative, and wait for the user's yes. Nothing is chosen silently (P1).
   - **Everything else:** show at least three options where the catalog has them, each with what it needs, cost, licence limits, glue needed, and what it rules out later. If a lens is shown, name it and its assumptions. Say which you would pick and why in one sentence. The user decides. A Tier C setup is done by the user.
   - Never choose a provider, a region, a server size or a model for the user.
   - Where entries record them (format 0.3), show for each option whether it can act on accounts (`acts_on_accounts`), whether it is deterministic, and the role a language model plays in it (`llm_role`). Unknown is said as unknown. An option that can act on accounts is set up and switched on by the user (Tier C).
   - For market data and other trading layers, also show each option's `asset_classes` against the spec's `asset_classes`, and its `feed` facts: history, live or delayed, granularity, delivery, stated cost and terms, and whether it serves adjusted, point-in-time, delisted and option-history data. Prices in `feed.cost` are as stated on the entry's checked date; re-check them (step 2).
4. **Record** the choice in `tracking/DECISIONS.md`: date, layer, ESC entry id, choice, why, revisit when. Ask before marking it Decided.
5. **Keep the spec in step.** In the same commit, write the choice into `stack-spec.json` and recompute its SHA-256 in `.esc/build.json`. If the choice changes which steps apply, or the plan's recorded spec hash, write a guide proposal (target this build) holding the plan rows, the filled step files, the checkpoint rows and the new hash. The user applies it; the agent never writes `guide/`.

A choice that is not in the ESC catalog is fine. Research it the same way, and offer an ESC proposal (`tracking/guide-proposals/README.md`, target ESC).

Basis: the source-pattern review rated the guide's `options/README.md` decision procedure **keep** ("check facts against sources at build time; the tier sets the ceremony; the user decides"). Rewritten here to read ESC entries and lenses in place of the guide's own option files (design v0.1 section 2), with the spec-sync rule from design section 4.2.
