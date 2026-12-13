# Tracking kit (template 0.3.0, DRAFT)

Plain text files that let any agent session pick up where the last one stopped. Step F2 copies them into the build repo. No file here may ever hold a key, a password, a token, an account number or a private address.

## Where each thing goes

| Something happened | Goes to |
|---|---|
| A step was verified | its row in `tracking/checkpoints.yaml` (`status`, `evidence`) and one line in `RESUME.md` |
| A choice was made, or left pending | `tracking/DECISIONS.md` |
| A problem, a guide mistake, an untested Check, an open question | `tracking/GAPS.md` |
| A command or test was run | `tracking/TEST-LOG.md` |
| A session ended | `tracking/SESSION-LOG.md` |
| Where agents file each kind of information | `tracking/DATA-MAP.md` |
| A fix for the guide or for ESC | a file in `tracking/guide-proposals/` |

Step text is never copied into tracking files. Point to the step number instead.

## Copy map (template file → build repo path)

| Template file | Build path |
|---|---|
| `RESUME.md.jinja` | `RESUME.md` (repo root) |
| `checkpoints.yaml.jinja` | `tracking/checkpoints.yaml` (rows generated from `guide/plan.yaml`) |
| `README.md` (this file), `DECISIONS.md`, `GAPS.md`, `TEST-LOG.md`, `SESSION-LOG.md`, `DATA-MAP.md` | `tracking/` |
| `guide-proposals/README.md` | `tracking/guide-proposals/README.md` |
| `session-routine.md` | `guide/session-routine.md` (read-only) |

## Rules

- The agent changes `checkpoints.yaml` only in `status` and `evidence`, and only for the step being closed.
- No item is ticked without evidence: a passing test-log row, a command result that meets the check, or the user's own confirmation with the date where that checkpoint permits confirmation. Skipped and not-run never count as pass; permitted optional/later skips retain their decision reference and are not done. Spec Kit task and checklist ticks alone are not evidence.
- `DECISIONS.md` and `GAPS.md` rows are added, never deleted. A changed decision or reopened gap is a new row that names the old one. A fix is not verified by its fixer; acceptance needs a user decision and review date. Neither acceptance nor a skip waives a required check.
- Rule ids refer to the active seed and build rules in the build's own `AGENTS.md`; retired ids stay retired. Its `enforced_by` table and the policy rows in `DATA-MAP.md` distinguish written-only from evidenced coverage. Link written-only or uncovered portions to Unenforced rule gaps.
- Record baseline admission evaluations in `DECISIONS.md`, the actual check result in `TEST-LOG.md`, and the latest restore record per backup scope plus the stack-wide policy and inventory in `DATA-MAP.md`. Do not add a parallel tracking register.
- Existing table readers may use the original column positions. New columns are appended, not reordered. Older rows with missing fields retain their history; no missing result, enforcer or verifier is inferred to be a pass.

Basis: the source-pattern review rated the guide's tracking templates **keep** (`RESUME.md`, `DECISIONS.md`, `TEST-LOG.md`, `SESSION-LOG.md`, `DATA-MAP.md`, `guide-proposals/README.md`) and **rework** (`GAPS.md`, tracking `README.md`: they named the guide's own rule id and skills; `checkpoints.yaml`: fixed rows). Asset `build-tracking-kit`. Rewritten here with the same fields and jobs; the fixed rows become generated rows and the guide-specific names become R-ESC ids and build variables (design v0.1 section 3.5).
