# Guide template changelog

A build records its template version in `.esc/build.json`. An update pull request in a build quotes the lines for the versions it crosses.

## 0.3.0 (unreleased)

- Safeguards: `AGENTS.md.jinja` now opens its rules with the shared seed block (R-SEED-01 to R-SEED-10, seed v0.1), copied word for word, followed by the build rules. R-ESC-11 is retired because it was the same rule as R-SEED-04; its ID is not reused. New `safeguards/rule-map.md` maps every build rule to the seed and is copied to `guide/safeguards/`. Builds gain four rules: read back every write (R-SEED-03), archive instead of delete (R-SEED-06), say which rules are enforced (R-SEED-09) and roles instead of names (R-SEED-10).

## 0.2.4

- Last version before this changelog existed.
