# Test log

One row per command or test whose result counts as evidence. Write what actually came back, never what was expected to come back. Never paste a secret; if output holds one, write "value withheld" and rotate it.

| Date | Step | Command or test | Expected | Actual | What we did | Result | Evidence ref |
|---|---|---|---|---|---|---|---|

Result is exactly `pass`, `fail`, `skipped` or `not-run`. Pass means the check actually ran and its observed result met the stated criterion; fail means it ran and did not meet that criterion. Skipped records why a planned check was deliberately omitted; not-run records an unexecuted or not-completed check without a usable result. Never label either pass. A missing result in an older row is unknown until rechecked, not a pass.

A checkpoint with only skipped or not-run test evidence stays open; a failed required check stays open until a new passing result resolves it. An expressly permitted optional/later checkpoint may be marked skipped with its decision reference under the existing checkpoint rules; skipped is not done. Preserve failed or omitted attempts and append a new row for a rerun. Spec Kit task ticks and checklist marks are pointers, not test evidence.

<!-- ESC guide template 0.3.0. Basis: the source-pattern review keep: guide tracking TEST-LOG template. -->
