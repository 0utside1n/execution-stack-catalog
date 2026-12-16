# Viewer validation and limitations

Earlier private validation of the draft viewer used synthetic data and actual browser controls and downloads, including a 454-entry catalog. These were not public-site tests. The previous implementation limits migration lineage to four transitions; save a normal reviewed draft before another migration. Long mobile forms may require scrolling back to the catalog. A real-phone, screen-reader and cross-browser acceptance test is not claimed.

The source candidate has received metadata and documentation cleanup and a clearer migration-limit message. Re-run browser acceptance on the exact final static build before claiming release readiness. The viewer records choices, not installation, authorization, pricing entitlement or tested deployments.

## Architecture and Readiness views (first release)

Tested on release-candidate static builds opened from `file://` in headless Chromium, on the full 545-entry catalog, against a build of the previous viewer. Fixed clock and random seed so exports compare byte for byte; commit IDs masked. Synthetic stacks: required layers only; an entry that can act on accounts with tier B, C and blank; mixed used, excluded and undecided pieces with skipped layers, an untagged use, build-after and timing; one entry in two layers as a shared and as separate copies; one entry in each of the 39 layers.

- Exports: `stack-spec.json` and `stack-spec.md` were identical to the previous viewer for every stack, whether or not the new views were opened first. The tier B stack is now blocked before preparation; the previous viewer prepared it and `checks/esc_check.py` rejected it.
- Read-only: opening, switching and using Edit in builder changed neither the prepared snapshot nor its revision. After any change the views show no content until Prepare is pressed again; after it they show the new snapshot.
- Each view rendered in under 120 ms on the 39-layer stack. Building that stack one choice at a time took about 45 s in the existing builder; two entries per layer exhausted the test browser's memory in the previous viewer too.
- No requests left `file://`; no console errors. axe-core 4.14.1 found no issues on the two views in light or dark; the builder keeps its one existing heading-order finding. Arrow keys, Home and End move between tabs; `#view=readiness` opens that tab.
- Historical spec inspection (two acceptance specs and one 0.2 export) and the editable-draft save and reopen gave the same results as the previous viewer.

Not tested: real phones, screen readers, browsers other than Chromium, the public site, and timed use by people other than the owner.

## Templates tab (first release)

Tested in headless Chromium at 390 and 1280 px wide, from the local server and from a static build opened from `file://`, with both templates in `guides/examples/`.

- Each template appears and fills the Builder with exactly the entries its stack spec marks as chosen. The exported spec passes `checks/esc_check.py` and carries the template's untested parts, gaps and never-store list.
- Cancelling the replace question, or a load that fails part-way, leaves the Builder's saved state identical.
- A missing entry, a retired entry and a missing piece are each named and left open.
- The inspector opens both format 0.4 files. No console errors; no sideways scrolling.

Not tested: real phones, screen readers and browsers other than Chromium. Loading a template is not evidence that its stack works.

## Data, rights and area facts

Tested in headless Chromium at 390 and 1280 px wide with the full 593-entry catalog. Exports of both templates were byte-identical to the previous viewer (fixed clock and random seed), and drafts saved in the previous viewer open. Every layer appears once, in three areas plus the layers outside them. Un-choosing a layer an area needs shows a warning. Every card states whether its pieces hold your data, including "not recorded". Not tested: real phones, screen readers and browsers other than Chromium.

The two planning-only templates added later (`openclaw-self-hosted`, `research-evidence-store`) passed the same load, cancel, export and format checks in headless Chromium. That tests the viewer, not the stacks: neither has been built.

The planning-only template `self-run-trading-research` was checked the same way at 390 and 1280 px wide from the local server: it loads, its export keeps the chosen entries and passes the format check, a cancelled load changes nothing, and the other four templates still load and export. The stack itself has not been built.
