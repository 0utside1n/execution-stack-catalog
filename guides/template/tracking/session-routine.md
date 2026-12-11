# Session routine (template 0.2.4, DRAFT)

Three moments in every session. Any agent can follow them by hand; a coding agent's skills or commands may automate them later, as catalogued assets with their own gates.

## Start

1. Read `RESUME.md` (front matter first), `guide/plan.yaml`, the current step's file, the open rows of `tracking/GAPS.md` and the Pending rows of `tracking/DECISIONS.md`.
2. Run the build's read-only check, if one exists. A failure comes first.
3. Compare `.esc/build.json` `template_version` with ESC's current `TEMPLATE_VERSION`. If ESC is newer, say so; the update is its own pull request (route A).
4. Say in a few lines where the build stands and what comes next.
5. Ask the level question (`guide/safeguards/levels-and-tiers.md`).

## Verify (read-only)

Walk the current step's Checkpoint. For each item report **PASS** (with the evidence and where it is recorded), **FAIL** (what was seen), or **ASK USER** (only the user can confirm it). Change nothing.

## Close

1. Tick nothing without evidence.
2. Change only this step's `status` and `evidence` in `tracking/checkpoints.yaml`.
3. Add the step's line to `RESUME.md`, a row to `tracking/SESSION-LOG.md`, and any Records the step names.
4. Commit after the user's yes.
5. If the build has no private remote yet, point out that losing this machine would lose the build, and offer two ways to cover it: a private remote, or confirming that the backup includes the repo.

Basis: generalised from the guide's milestone start, verify and close skills, which the source-pattern review rated **rework** (tied to one layout and one server alias). Asset `build-tracking-kit` (keep). Rewritten as a by-hand routine (design v0.1 section 3.5); the skills themselves stay in their source repo, catalogue-only.
