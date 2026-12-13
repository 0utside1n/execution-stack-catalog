# Data map

One approved table that says where each kind of information goes. Agents follow this table instead of carrying their own filing rules. The agent drafts it from the tools the user chose; the user approves it; it is revisited after any step that adds a place where data lands.

**Never stored anywhere in the stack:** keys, passwords, tokens, payment details, identity numbers.

## Stack-wide data policy declarations

Record the approved build-specific lists from `stack-spec.*`. Keep the fixed never-stored list above; additions can narrow what the build may handle, never relax existing rules. These are declarations, not permission to alter a running guard, firewall, or settings file.

| Policy field | Approved value / source | enforced_by | Verified coverage / evidence | Gap ref |
|---|---|---|---|---|
| `never_store` | Fixed exclusions above plus approved spec items | written-only | | G-ENF-NEVER-STORE |
| `egress_allow` | Default deny; record only approved domain names from the spec | written-only | | G-ENF-EGRESS |

Format 0.4 represents both lists as arrays of strings. Their enforcement declarations are `policy_enforcement.never_store.enforced_by` and `policy_enforcement.egress_allow.enforced_by`; use `hook`, `permission`, an exact catalogued asset or other identified enforcer, or `written-only`. Record the actual enforcer and a dated evidence reference for its scope. If enforcement is absent, unverified or only partial, record the uncovered part as `written-only` and link an Unenforced rule gap in `GAPS.md`. A declared enforcer, an installed asset, or an empty egress list is not proof of runtime denial. Do not infer approval or actual enforcement from a missing field in an older spec. No allowed domains means the declared policy permits no outbound destinations. A Spec Kit constitution may narrow these lists, never widen them.

## Data inventory

| Item / category | Purpose | Location | Recipients | Retention | Policy / evidence ref |
|---|---|---|---|---|---|

## Filing map

| Kind of information | Example | Where it goes | Format | Who may write | Who may read |
|---|---|---|---|---|---|
| Task | | | | | |
| Decision | | | | | |
| Long note | | | | | |
| File | | | | | |
| Contact | | | | | |

## Restore records

Record `last_restore_test` for each backup scope or service from the backup-and-restore drill. Keep earlier attempts in `TEST-LOG.md`; retain their evidence when the latest record changes. Never put a secret, live payload, or private location in this table.

| Backup scope / service | Snapshot ref | last_restore_test.date | last_restore_test.by | last_restore_test.result | TEST-LOG evidence ref |
|---|---|---|---|---|---|

Use the same four result values as `TEST-LOG.md`. An omitted, skipped, not-run or failed drill never counts as a successful restore; retain the last successful evidence separately by reference if the latest attempt is not a pass. A pass requires the actual pinned snapshot restored to scratch and the required comparisons recorded, not merely a backup job succeeding.

Test before relying on it: five sample items land in the right place and format with no extra instruction, and one item that must be refused (a password) is refused. Re-run after any change to the map or the filing method. Record the result in `TEST-LOG.md`.

<!-- ESC guide template 0.3.0. Basis: the source-pattern review keep: guide tracking DATA-MAP template; pattern data-map (rework: owner preferences removed). -->
