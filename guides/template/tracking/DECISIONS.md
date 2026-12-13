# Decisions

One row per choice, added at the step that makes it. Rows are never deleted: a changed decision is a new row that names the old one. Never a secret, key or account number.

Status: **Pending** (the step is waiting on this), **Decided**, **Revisit** (the revisit trigger fired).

| Date | Layer | ESC entry | Status | Choice | Why | Step | Revisit when | Decision ID |
|---|---|---|---|---|---|---|---|---|

Assign a unique local Decision ID to each row so accepted gaps and admission evaluations can point to the exact decision; older rows can receive an ID without changing their content.

## Optional-component admission gate

For every choice with `admit_when` in the stack spec, record the gate's baseline, evaluation, metric and threshold before the candidate is evaluated. Use the same evaluation set, conditions and metric definition for both scores; include the set size and whether higher or lower is better. A missing, skipped, failed or incomparable evaluation is not an admission. A candidate can be admitted only with observed evidence it beats the baseline and meets the recorded threshold, subject to the user's decision and existing gates. Reject if the completed comparison misses the criterion; defer if evidence or approval is missing. No threshold or score is invented.

| Component | Baseline | Evaluation | Set size | Metric / direction | Threshold | Baseline score | Candidate score | Decision | Date | Evidence ref | Owner decision ref |
|---|---|---|---|---|---|---|---|---|---|---|---|

Decision: `admit`, `reject`, `defer`. Link the choice's main decision row and relevant `TEST-LOG.md` evidence; preserve prior decisions and append a new row when the evaluation or criterion changes. A recorded acceptance of a gap does not turn a missing test into a pass.

<!-- ESC guide template 0.3.0. Basis: the source-pattern review keep: guide tracking DECISIONS template (same job and fields, plus an ESC entry column). -->
