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
- No item is ticked without evidence: a test-log row, a command result, or the user's own confirmation with the date.
- `DECISIONS.md` and `GAPS.md` rows are added, never deleted. A changed decision is a new row that names the old one.
- Rule ids in these files refer to the build's own `AGENTS.md` (R-ESC-01 to R-ESC-15).

Basis: the source-pattern review rated the guide's tracking templates **keep** (`RESUME.md`, `DECISIONS.md`, `TEST-LOG.md`, `SESSION-LOG.md`, `DATA-MAP.md`, `guide-proposals/README.md`) and **rework** (`GAPS.md`, tracking `README.md`: they named the guide's own rule id and skills; `checkpoints.yaml`: fixed rows). Asset `build-tracking-kit`. Rewritten here with the same fields and jobs; the fixed rows become generated rows and the guide-specific names become R-ESC ids and build variables (design v0.1 section 3.5).
