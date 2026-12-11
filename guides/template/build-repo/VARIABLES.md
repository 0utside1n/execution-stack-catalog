# Build variables (template 0.3.0, DRAFT)

This file is not copied into a build. It lists the variables that the `.jinja` files in this template use. Step F2 fills them when it makes the build repo. Names are flat snake_case, so a Copier question of the same name could fill them later (`step-format.md` section 1).

| Variable | Meaning | Example value | Filled from |
|---|---|---|---|
| `build_name` | Short name for this build, no personal names | `assistant-stack` | the user |
| `esc_repo_url` | Where the ESC repository is | `<ESC repository URL>` | the template's origin |
| `template_version` | Template version copied | `0.3.0` | `TEMPLATE_VERSION` |
| `template_commit` | ESC commit the template came from | a commit id | git |
| `catalog_commit` | ESC commit the stack spec was made against | a commit id | the spec's `catalog_ref` |
| `spec_sha256` | SHA-256 of `stack-spec.json` | 64 hex characters | computed |
| `generated_date` | Day the guide was generated | `YYYY-MM-DD` | the clock |
| `private_store` | Folder outside this repo for secrets and data; the agent never reads it | a path on the user's machine | the user, at F1 |
| `environments` | Where the build runs, in order | `own computer (rehearse), rented server (live)` | the spec (rule 2) |
| `agent_level_default` | Starting control level, 1 to 4 | `2` | the spec, else 2 |
| `coding_agent` | The coding agent used, or `none chosen` | an ESC entry id | the spec, else `none chosen` |
| `agent_file` | The extra instruction file that agent reads, if any | `CLAUDE.md` | the agent's docs |
| `guide_fix_method` | How a guide fix is proposed | `by hand (tracking/guide-proposals/README.md)` | F2 |
| `safe_commands` | The runtime's allowed command set, in one line | `the project's own compose commands in stack/ plus read-only inspect commands` | F3 (written as `set at step 0.3` until then) |

A value not known when the build repo is made is written `set at step <n>`, never left blank. Never put a secret, a password, an account number, an email address or a personal name in a variable. A path to the private store is allowed; the store's contents are not.

Basis: design v0.1 sections 3.5 and 4.1 (build-repo files with variables) and the source-pattern review's rework note on the tracking templates and AGENTS.md (guide-specific names become variables).
