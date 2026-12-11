# Guide proposals

When a guide step is wrong or missing something, the agent does not edit `guide/` (rule R-ESC-03). It writes a proposal file here instead.

**File name:** `<YYYY-MM-DD>-<short-name>.md`.

**Contents:**
1. Target: **this build** (the generated `guide/`) or **ESC** (the template, a library step, or a catalog fact).
2. The step number and the template version (from `.esc/build.json`).
3. Evidence: what happened, with pointers to `TEST-LOG.md` rows or official docs.
4. The exact change, as a diff.
5. A matching row in `GAPS.md` with status **Fix proposed**.

**Target this build:** the user reads the diff and applies it to `guide/` themselves. `guide/plan.yaml` records it under `local_edits`, so the generated guide can still be traced to the spec and the template.

**Target ESC:** the user (or an assistant, after a yes) opens an issue or pull request on ESC from the proposal, **after removing everything personal**: names, paths, addresses, account details, machine figures. ESC's scrub check runs on it. A build never pushes to ESC directly, and ESC never links to a private build.

Never put a secret in a proposal, not even one that was already rotated.

<!-- ESC guide template 0.3.0. Basis: the source-pattern review keep: guide-proposals README and the guide-fix method; two targets per design v0.1 section 4.4. -->
