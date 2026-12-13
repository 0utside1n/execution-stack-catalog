# Gaps

Problems, guide mistakes, missing steps, untested Checks and open questions. Rows are never deleted; the Status column moves. Never write a secret here. Name a leaked value; never copy it.

Kind: **Guide mistake**, **Missing step**, **Untested Check**, **Unenforced rule** (a rule with no enforcement yet, for example R-ESC-03 before a guard asset is enabled), **Question**.
Status: **Open**, **Fix proposed** (a file in `guide-proposals/`), **Fixed** (applied, with where; not yet verified), **Verified**, **Accepted**, **Won't fix** (with why), **Reopened**.

| Found | Kind | Step | Issue | Evidence | Status | Gap ID | Owner | Fixed by | Verified by | Review by | Linked gap | Decision ref |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
|  | Unenforced rule |  | R-SEED-01: enforcement not verified | Template default; no verified coverage | Open | G-ENF-R-SEED-01 |  |  |  |  |  |  |
|  | Unenforced rule |  | R-SEED-02: enforcement not verified | Template default; no verified coverage | Open | G-ENF-R-SEED-02 |  |  |  |  |  |  |
|  | Unenforced rule |  | R-SEED-03: enforcement not verified | Template default; no verified coverage | Open | G-ENF-R-SEED-03 |  |  |  |  |  |  |
|  | Unenforced rule |  | R-SEED-04: enforcement not verified | Template default; no verified coverage | Open | G-ENF-R-SEED-04 |  |  |  |  |  |  |
|  | Unenforced rule |  | R-SEED-05: enforcement not verified | Template default; no verified coverage | Open | G-ENF-R-SEED-05 |  |  |  |  |  |  |
|  | Unenforced rule |  | R-SEED-06: enforcement not verified | Template default; no verified coverage | Open | G-ENF-R-SEED-06 |  |  |  |  |  |  |
|  | Unenforced rule |  | R-SEED-07: enforcement not verified | Template default; no verified coverage | Open | G-ENF-R-SEED-07 |  |  |  |  |  |  |
|  | Unenforced rule |  | R-SEED-08: enforcement not verified | Template default; no verified coverage | Open | G-ENF-R-SEED-08 |  |  |  |  |  |  |
|  | Unenforced rule |  | R-SEED-09: enforcement not verified | Template default; no verified coverage | Open | G-ENF-R-SEED-09 |  |  |  |  |  |  |
|  | Unenforced rule |  | R-SEED-10: enforcement not verified | Template default; no verified coverage | Open | G-ENF-R-SEED-10 |  |  |  |  |  |  |
|  | Unenforced rule |  | R-ESC-01: enforcement not verified | Template default; no verified coverage | Open | G-ENF-R-ESC-01 |  |  |  |  |  |  |
|  | Unenforced rule |  | R-ESC-02: enforcement not verified | Template default; no verified coverage | Open | G-ENF-R-ESC-02 |  |  |  |  |  |  |
|  | Unenforced rule |  | R-ESC-03: enforcement not verified | Template default; no verified coverage | Open | G-ENF-R-ESC-03 |  |  |  |  |  |  |
|  | Unenforced rule |  | R-ESC-04: enforcement not verified | Template default; no verified coverage | Open | G-ENF-R-ESC-04 |  |  |  |  |  |  |
|  | Unenforced rule |  | R-ESC-05: enforcement not verified | Template default; no verified coverage | Open | G-ENF-R-ESC-05 |  |  |  |  |  |  |
|  | Unenforced rule |  | R-ESC-06: enforcement not verified | Template default; no verified coverage | Open | G-ENF-R-ESC-06 |  |  |  |  |  |  |
|  | Unenforced rule |  | R-ESC-07: enforcement not verified | Template default; no verified coverage | Open | G-ENF-R-ESC-07 |  |  |  |  |  |  |
|  | Unenforced rule |  | R-ESC-08: enforcement not verified | Template default; no verified coverage | Open | G-ENF-R-ESC-08 |  |  |  |  |  |  |
|  | Unenforced rule |  | R-ESC-09: enforcement not verified | Template default; no verified coverage | Open | G-ENF-R-ESC-09 |  |  |  |  |  |  |
|  | Unenforced rule |  | R-ESC-10: enforcement not verified | Template default; no verified coverage | Open | G-ENF-R-ESC-10 |  |  |  |  |  |  |
|  | Unenforced rule |  | R-ESC-12: enforcement not verified | Template default; no verified coverage | Open | G-ENF-R-ESC-12 |  |  |  |  |  |  |
|  | Unenforced rule |  | R-ESC-13: enforcement not verified | Template default; no verified coverage | Open | G-ENF-R-ESC-13 |  |  |  |  |  |  |
|  | Unenforced rule |  | R-ESC-14: enforcement not verified | Template default; no verified coverage | Open | G-ENF-R-ESC-14 |  |  |  |  |  |  |
|  | Unenforced rule |  | R-ESC-15: enforcement not verified | Template default; no verified coverage | Open | G-ENF-R-ESC-15 |  |  |  |  |  |  |
|  | Unenforced rule |  | never_store: enforcement not verified | Template default; no verified coverage | Open | G-ENF-NEVER-STORE |  |  |  |  |  |  |
|  | Unenforced rule |  | egress_allow: enforcement not verified | Template default; no verified coverage | Open | G-ENF-EGRESS |  |  |  |  |  |  |

The initial rows are template defaults, not observed runtime failures or dated test results. Fill actual owner/date and evidence when the build is reviewed; resolve or reopen by the same lifecycle.

- Give every new row a unique local Gap ID; keep the original six columns in place for older readers. An older row without an ID gets one before it is linked, without losing its history.
- Fixed means the fix is applied, not that it works. Verified requires passing evidence of the fix and a verifier other than the fixer; record both roles and the evidence locator. If either identity or independent evidence is missing, keep it Fixed or Open as appropriate.
- Accepted means the user explicitly accepts the remaining gap or its disposition, with a linked `DECISIONS.md` row and a Review by date. Acceptance is not verification or a passing test; it cannot waive a mandatory gate. Won't fix also records the reason and the applicable decision.
- When a review falls due, evidence changes, or a supposedly resolved gap recurs, add a new Reopened row with its own Gap ID and a Linked gap pointing to the previous row. Preserve the previous row and its evidence. Track the new row as active; do not silently restore a previous pass.
- A rule or data policy marked `written-only` has a linked Unenforced rule row, even if its text is correct. A partially covered rule records its covered portion and an Unenforced rule gap for the remainder. A later verified enforcer can resolve the gap through the same lifecycle.
- A Spec Kit `[NEEDS CLARIFICATION]` marker is a Question row with a pointer to the source, not a resolved requirement.

<!-- ESC guide template 0.3.0. Basis: the source-pattern review rework: guide tracking GAPS template (rule id made generic; Unenforced rule kind added). -->
