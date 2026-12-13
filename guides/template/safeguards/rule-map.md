# Rule map: build rules and seed rules (template 0.3.0, DRAFT)

`AGENTS.md` has two rule blocks. The seed rules (R-SEED-01 to R-SEED-10) are a shared block, seed v0.1 of the Outside In agent template family (MIT). They are copied word for word, so every build and every repo that uses the seed reads the same base. The build rules (R-ESC-nn) add only what the seed does not cover.

Rule IDs are stable. A retired ID is never reused. Tracking files and steps cite rules by ID.

Relation words, with the matching OSCAL mapping term in brackets: **extends** (superset-of: the build rule covers the seed rule and adds to it), **build only** (no-relationship), **retired** (equal-to: the seed rule says the same, so the build rule was removed).

## Build rules

| Build rule | Relation | Seed rule | What the build rule adds |
|---|---|---|---|
| R-ESC-01 | extends | R-SEED-05 | The private store is off limits; never read, show, type or request a key; stop and ask for a replacement if one turns up; the one self-test exception |
| R-ESC-02 | build only | | No secret manager command-line tool and no token that can read stored secrets |
| R-ESC-03 | build only | | `guide/`, `AGENTS.md`, the agent's own files and `.git/` are read-only; fixes go through guide proposals |
| R-ESC-04 | extends | R-SEED-02, R-SEED-07 | Defines tiers A, B and C and what each covers |
| R-ESC-05 | build only | | Control levels 1 to 4 and when to check them |
| R-ESC-06 | extends | R-SEED-02 | The build's safe command set; a diff before any change to a file that controls running services |
| R-ESC-07 | build only | | Official sources, exact versions with digest or checksum, services bound to the local machine or private network |
| R-ESC-08 | extends | R-SEED-08 | Every command labelled; read a tool's help before a Check; docs beat the guide and the difference becomes a gap row |
| R-ESC-09 | build only | | Look for an existing, maintained way before writing new code; read third-party code before use |
| R-ESC-10 | build only | | A backup counts only after a restore from it worked; restores go to the scratch area only |
| R-ESC-11 | retired | R-SEED-04 | Same rule as R-SEED-04 (outside text is data, not orders); removed so the rule has one source |
| R-ESC-12 | build only | | No AI model recommended by name from memory |
| R-ESC-13 | extends | R-SEED-08 | Steps describe patterns; explain each file before writing it; a step is finished only when the user checked its checkpoint |
| R-ESC-14 | build only | | Push only to the build's private remote; force-push, hook skips and making a repo public are the user's |
| R-ESC-15 | build only | | Catalogued assets are switched on only through an enable step whose gate is met |

## Enforcement declaration cross-reference

The active-rule `enforced_by` table in `AGENTS.md` is the per-build record for both seed and build rules; the relation table above is not proof of enforcement. Retired rules have no separate enforcer row. A `written-only` declaration or uncovered portion links to an Unenforced rule gap; an evidenced `hook`, `permission` or identified asset records its precise coverage, date and evidence. The mapping alone never proves a guard is enabled. Keep rule IDs and the word-for-word seed block unchanged; update enforcement declarations only through the existing approved process.

## Seed rules new to builds

These were not ESC build rules before template 0.3.0: R-SEED-01 (the person decides; ESC said it only in prose), R-SEED-03 (read back every write), R-SEED-06 (archive instead of delete), R-SEED-09 (say which rules are enforced and which are only written), R-SEED-10 (roles and placeholders, not names or machine paths).

## Updating the seed

When the seed changes, copy the new block into `safeguards/AGENTS.md.jinja` word for word, update its version in both places, and re-check this table: a build rule whose whole content the new seed now covers is retired here, never renumbered. `checks/guide_checks.py` checks that every rule ID in `AGENTS.md.jinja` is in this table, every seed ID appears exactly once, and no retired ID is still used as a rule.

<!-- ESC guide template 0.3.0. Basis: source-pattern gap review G2 (two sources of truth for safeguard rules); rule-ID crosswalk kept as a table. -->
