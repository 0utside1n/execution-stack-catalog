# Changelog

## Guide template 0.3.0

- Safeguards: `AGENTS.md.jinja` now opens its rules with the shared seed block (R-SEED-01 to R-SEED-10, seed v0.1), copied word for word, followed by the build rules. R-ESC-11 is retired because it was the same rule as R-SEED-04; its ID is not reused. New `safeguards/rule-map.md` maps every build rule to the seed and is copied to `guide/safeguards/`. Builds gain four rules: read back every write (R-SEED-03), archive instead of delete (R-SEED-06), say which rules are enforced (R-SEED-09) and roles instead of names (R-SEED-10).
- `checks/guide_checks.py` stops when the rules file and the rule map disagree.

## Guide template 0.2.5

- Distinguish dated catalog versions, evidence-backed asset minimums, actual artifact pins and supported host releases.
- Clarify supported-LTS selection and equivalent rehearsal without changing installation approval, safeguards, schemas or checker code.
- Update template release stamps; unchanged safeguard files retain their previous stamps. No end-to-end build is claimed.
