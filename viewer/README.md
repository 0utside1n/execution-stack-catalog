# ESC stack builder (viewer v0.4)

A local page that reads the current repo files, lets you pick a set of entries per layer and the pieces and hosting modes you want, and writes a stack spec (`stack-spec.json` plus `stack-spec.md`) in format 0.2 for an implementing assistant.

## Run it

```bash
python3 viewer/serve.py
```

Then open http://127.0.0.1:8765/ . The server binds to 127.0.0.1 only, answers only to the host names `127.0.0.1:8765` and `localhost:8765` (other `Host` headers get 403), and builds `/data.json` from the repo files on every request: layers, hosting modes, every catalog entry, every lens, the templates listed in `guides/examples/index.json`, a display-only projection of `assets/*.json` (id, name, verification status, quality verdict, personal-material flag, safety role, risk, enable gate; if any asset file is invalid or a symlink, the page says the asset catalog is unavailable and offers none), and the checked-out commit read from `.git` (no git binary needed; uncommitted edits are not detected). Opening the source `index.html` alone needs the server. A matching static build (index.html and data.js) can instead open directly in the browser.

Keep downloaded specs and editable drafts outside the public repository. To validate one, use a private copy with the JSON under `stacks/` and run the format checker and scrub checker locally. Titles, reasons and environment notes may contain private information. Do not commit personal exports.

## What the page does and does not do

- Every layer can use every non-retired entry. The entry list is grouped: tagged for this layer, tagged for a layer under this one, and other entries. Picking an "other" entry adds a gap and an `UNTAGGED:` line; it never blocks.
- Nothing is ranked or hidden by a lens. Entries keep their file order. A lens adds its grades and context labels with the assumptions they rest on, and a panel shows the lens's purpose, origin and full assumption list. "Not assessed" is said in words.
- Only your own filters (layer, hosting mode, search) narrow the catalog list. A parent layer filter also shows entries tagged for the layers under it. Search covers every field of an entry (including source markers, earlier-research locators, sign-up and trial facts) and the entries that point at it.
- Each card says which pieces hold your data and so need a backup. "Not recorded" is not a no. A source the catalog marks as blocked carries a warning, here and in the Builder.
- Layers that belong together (hosting, trading, torrent) are shown as one area, with the layers the area needs and the order data moves through it, from `domains` and `flow` in `formats/layers.json`. Areas are display only: they add nothing to exports or drafts.
- Each card shows all entry facts, sources (type, read level, access time, marker), relations the entry records, entries that point at it ("also referenced by"; relations are one-way), and falsifiers. Entry format 0.2 adds the surveyed plan requirement, scoped published quota rows (including unit, amount, reset and at-limit behavior), data-use facts, retirement date and evidence recheck window. Entry format 0.3 adds version floors (minimum version, reason, how to check, official source) trading safety facts (can act on accounts, deterministic, language model role), asset classes and market-data feed facts. Missing facts are unknown, not zero, free, current entitlement or permission. The recheck window and last checked date are not a live freshness test.
- Retired entries remain visible in catalog cards, filters and historical references, but cannot be newly selected or exported as active choices or instances. The historical-spec inspector reads a user-selected 0.1/0.2/0.3/0.4 JSON file (up to 2 MiB) locally, shows its original text and warns about retired or missing references against the current catalog. It does not hydrate the editable builder, replace choices, modify the file, upload it, or validate the entire spec. To build a new stack, make explicit new choices in the builder.
- Chosen entries within one layer form a set: all are selected. Use Add another entry to this layer for a different entry. An open choice between alternatives stays one Undecided row; record alternatives in its reason. An incomplete chosen row blocks preparation.
- Each chosen row has its own reason, piece decisions and optional metadata. Switching its entry and switching back restores the exact earlier draft. Switching a whole layer to Undecided or Skipped hides its chosen drafts; explicitly return to Chosen to restore the set. Removing a row discards that row. A catalog card adds or focuses an entry; on an Undecided or Skipped layer that remembers a different entry, it asks you to set Decision to Chosen first and never replaces the remembered entry.

## Views

Four tabs at the top:

- **Builder** (default) is the page described above. It is the only place where choices change and the only place with downloads.
- **Templates** lists the ready-made stacks in `guides/examples/`, what each includes, what you still decide, what was and was not tested, its known gaps, and links to its guide and setup files on GitHub. **Use this template** fills the Builder. If you already have choices it asks first; a cancelled or failed load changes nothing. Templates marked "planning only" are lists of choices that nobody has built. It also links the blank build guide and lists starter kits by other people, which cannot be loaded.
- **Architecture** shows the last prepared snapshot layer by layer: chosen entries, the pieces and hosting modes they use, which running copies are shared between layers, environments, the relations the catalog records between chosen entries, and the build order you recorded. Entries used in a layer they are not tagged for, entries that can act on accounts and retired entries are flagged.
- **Readiness** shows what the prepared snapshot still has open: failing, warning and unknown checks, pieces that need a decision or a hosting mode, required layers with no entry, gaps, pieces that hold your data, entries that can act on accounts, notes for the implementer and custom work.

Architecture and Readiness are read-only. They read only the prepared snapshot, and only while it is current: after any change in Builder they say so and show nothing until you press Prepare matching downloads again. They never change choices, metadata or the downloads, and they add nothing to the exported files. Edit in builder switches to Builder and focuses the row it came from. The tab you are on is kept in the page address (`#view=templates`, `#view=architecture`, `#view=readiness`) and nowhere else. Arrow keys, Home and End move between tabs.

### Adding a template

Add a folder with `stack-spec.json` and its guide under `guides/examples/`, then one row in `guides/examples/index.json`. `tested` and `not_tested` are required: say plainly what was never run. If a listed file is missing, or a folder has no row, the page shows no templates and the static build stops.

A template is loaded through the same checks as an editable draft. An entry, piece or mode that the catalog no longer has is named and left open, never guessed. The Builder has no field for a template's never-store list, outbound addresses, gaps or notes, so they are added to `for_implementer` in the files you download. A saved editable draft does not keep them; reload the template to get them back.

## What the exported spec holds (format 0.2)

Every piece of each chosen entry ends up in exactly one typed place. The text lines repeat it for human readers.

| Your choice for a piece | Typed field | Text line and gap |
|---|---|---|
| Use this piece, with one or more modes | `choices[].piece_modes`, one row per piece and mode, with an `instance` id | none |
| Use this piece, no mode picked | `choices[].pending_pieces` with `need: mode` | `NO MODE:` line and a `layer-unfilled` gap |
| Do not use | `choices[].excluded_pieces` | `EXCLUDED:` line |
| Needs decision | `choices[].pending_pieces` with `need: decision` | `UNDECIDED:` line and a `layer-unfilled` gap with `between: [entry]` |

Running copies: the page writes `instances` rows for each entry, piece and mode in use. When an entry is used in several layers and you say "same copy", those layers point at the same instance id; "separate copies" gives each layer its own id. While that question is open, the entry's uses get no instance id (the gap stays). Optional controls record `environments` (ID, hosting mode, role, order and optional note), `instances[].environment`, `instances[].count`, each choice’s `build_after`, `approval_tier`, `assets` and `when`, and `agent_level_default`. Blank optional values are omitted. An explicit count must be at least 2; leave it blank when you have not chosen multiplicity. An environment binding must name a valid environment with the exact same hosting mode. Build-after edges name layers, not entries, and their union must be acyclic. Asset timing now/later/no records intent only; the asset’s verification status, quality verdict and enable gate still apply, and the spec adds an `ASSET:` line for a planned asset whose verdict is rework or drop or whose source holds personal material. Build after may name a layer that is Undecided or Skipped; the spec then adds a `BUILD-AFTER:` line to resolve it. Unavailable asset records are not inferred or enabled.

Approval tier: for an entry that can act on accounts (`acts_on_accounts: true`), the tier must be C or left blank. A or B blocks preparation, as the stack checker would reject it. The page never fills in a tier for you, and a recorded tier is a choice, not an approval.

Paths in these lines are `layer/entry/"piece"`: the piece name is in double quotes because some piece names contain a slash.

Other `for_implementer` prefixes:

- `UNTAGGED:` the entry is used in a layer the catalog does not tag it for.
- `PARENT:` a required parent layer counts as filled because one of its child layers is chosen.
- `SHARING:` an entry used in several layers runs as one shared copy or account, or as separate copies (the instance ids carry the same answer). The answer and copy settings belong to the exact group of active rows; changing membership or sharing mode does not migrate metadata. An exact earlier scope can restore its own draft. Adding or removing a row asks again. `SHARING-CHECK:` the layers marked shared use different pieces or modes. When a shared entry's piece is left out in one layer but used in another, the `EXCLUDED:` line says the shared copy still provides it.
- `MULTI-MODE:` a piece has several modes and the layer has no reason saying whether they run at the same time or one after the other.

Format 0.1 specs (older, or written by hand) may leave pieces out without saying why; there, a missing piece means "not stated". In format 0.2 the checker stops on an unstated piece.

A Chosen layer with no entry blocks the download. A layer counts as covered (for the backup, approvals and credentials checks, required layers and the parent rule) only when at least one of its pieces is used with a hosting mode.

## What the check results mean

All checks come from catalog facts only; none is a test.

| Result | Meaning |
|---|---|
| ok | The catalog facts support it. |
| warn | A catalog fact needs your attention (overlap, licence terms, cost, trial end). |
| fail | A required part is missing (for example nothing chosen for backups). |
| unknown | The catalog has no fact on it (for example a licence marked inferred). |

- `trial-expiry` warns for any chosen entry whose cost model is `trial-credit`, whichever piece you picked, and for a trial on a hosted plan when you picked a hosted or trial mode.
- `cost-known` works per entry: costs are not recorded per piece and mode, so no total is given.
- `connects` lists the relations the catalog records between chosen entries; `unknown` names entries with none. No `glue-missing` gap is made from that: a relation the catalog does not record is not evidence that glue is missing.
- `backup-present`, `approvals-present` and `credentials-present` are `warn` when the covering entry is untagged for that layer, is a custom build or pattern at maturity idea, designed or prototyped, or still has undecided pieces.
- Required layers come from `formats/layers.json` (`optional: false`).

## Known limits

- A single piece/mode reference in one choice cannot describe different placements in several environments of the same mode. A count does not encode placement. Multiple environment roles or tied order values may need guide-planning clarification. The viewer preserves the user’s explicit values rather than inventing a phase order.
- Recorded `requires` lists are evaluated against chosen entries with actual used catalog-listed pieces/modes and explicit layer coverage (including child layers). The exported `prerequisites` check is `fail` for known missing requirements, `unknown` for omitted facts, and `ok` only for the recorded satisfied facts or explicit empty lists. Optional relations do not become requirements. Incomplete stacks remain exportable with their results; no products or build-after edges are selected automatically. The schema adds the `prerequisites` enum token while accepting old stack files; older schema readers reject this new token. Check all unknowns before building. Catalog facts and explicit build-after fields are not proof of a valid guide plan. Check prerequisites, conflicting asset timing and approval gates. The viewer does not run a deployment, enable assets or set a risk tier. The Markdown brief repeats the finalized JSON choices and checks; any edit invalidates both prepared downloads.
- The checked-out commit is read from `.git`; a copy without `.git` asks you to type it. Uncommitted edits to catalog files are not detected; the spec says so in a `for_implementer` line.
- Test notes: `viewer/TEST-NOTES.md`.



## Static release candidate

From an exact clean committed checkout, run the existing builder with the repository root, a new manifest outside the checkout, a new output directory outside the checkout, and the full commit as the release revision. Use Python with bytecode writes disabled. The builder verifies tracked bytes, rejects untracked inputs, and binds catalog data to the checked revision. It does not publish or grant release clearance. Keep the generated output and manifest separate from source. The earlier private-preview manifest remains supported. The release build includes both license notices. The checks-only workflow runs ordinary tests without the private word list. Ordinary CI success is not release clearance.

Separate protected clearance (requires explicit approval): use a separately reviewed, hash-pinned copy of the scrub checker outside the candidate checkout, running in an isolated trusted environment. Materialize the exact committed source as a plain read-only snapshot without Git metadata; use the generated static directory separately. Supply independent exact path/SHA-256 manifests for both, outside each scanned root. Set the independently verified destination owner/repository as the GITHUB_REPOSITORY environment value; a missing or invalid identity refuses clearance. Invoke strict-manifest mode with the approved word list supplied through a protected process environment, never a file in the repository or a command-line value. Do not run candidate-controlled code with the word list present. Require both complete scans to pass on the exact reviewed bytes and preserve a nonsecret receipt with revision, manifest hashes, counts and verdicts. No missing, unexpected, binary, unreadable or invalid text is silently accepted. A missing list, failure or incomplete scan is not clearance. Never paste private word lists into a report, source or output. No clearance or publication is implied by building this candidate.
