# Changelog

## Catalog: desktop and browser control

- New optional layer `computer-control` for tools that let an assistant see and operate apps on a computer or pages in a browser, with its guide step.
- 44 new fact-only entries: desktop control tools, browser tools, desktop assistants, local speech recognition, containers for agents and one sign-in service. Sources were read as excerpts on 2026-12-18. None is installed, tested or recommended.
- `openclaw`, `hermes-agent`, `goose` and `e2b` also get the new layer, each with an official page. No other fact in them was changed.

## New home and project page

- The project now lives at `esc-builder/execution-stack-catalog`. Old repository links redirect; the old site address does not.
- New README, contributing guide, security policy, and issue and pull request forms.

## Templates: self-run trading research

- `guides/examples/self-run-trading-research/` appears in the Templates tab: a planning-only stack for running your own data, rules, backtests and screen. Most layers are left open, and its guide compares it with the TradingView-only `manual-trading-research`. It has never been built.

## Torrent template: skipped file endings

- The torrent setup files (v0.3) tell qBittorrent not to download shortcuts, scripts and screensavers. The guide lists the endings, how to change them, and why installers, `.js` and `.com` are left out. Tested with client 4.6.3 in a sandbox; 5.3.1 was not run.

## Catalog: Cleanuparr

- New fact-only entry `cleanuparr`: a queue cleaner for Sonarr, Radarr and similar apps, with its version floor and 2026 security history. It is not part of the torrent template, which does not use those apps.

## Torrent template: built-in search

- The torrent guide explains qBittorrent's own search: which search to use, how to turn it on, common fixes, and why each plugin script should be read first. The `qbittorrent` entry records the same facts and sources. The setup files are unchanged.

## Catalog: messaging apps and agent triggers

- Nine new fact-only entries: `slack`, `discord`, `telegram-bot-api`, `mattermost`, `zulip`, `matrix-messaging`, `paperclip`, `chatgpt-mcp-events` and `chatgpt-workspace-agent-trigger`. Sources were read as excerpts on 2026-12-15. None is installed, tested or recommended; a delivered message is not proof that an agent started or finished work.

## Templates: two planning-only stacks

- `guides/examples/openclaw-self-hosted/` and `guides/examples/research-evidence-store/` appear in the Templates tab. Both are lists of choices that have never been built; each card says so.

## Viewer: data, rights and area facts

- Cards, the Builder and Readiness now say which pieces hold your data and need a backup; "not recorded" is shown as such.
- Cards also show whether a trial needs a payment card, what you may do with a source, the replacement for a renamed entry, Python versions and cross-checks. Sources marked blocked carry a warning.
- Layers are grouped into areas, with what each area needs and the order data moves through it. Exports and drafts are unchanged.

## Viewer: Templates tab

- New **Templates** tab lists the ready-made stacks in `guides/examples/` and loads one into the Builder. `guides/examples/index.json` is the list, including what was and was not tested.
- The stack-spec inspector now opens format 0.4, and entry cards show `runs_inside`, `depends_on`, `part_of` and lifecycle.

## Example: torrent setup files

- `guides/examples/torrent-retrieval/setup/`: container files, a home-network guard, a check-and-release script and an optional VPN overlay. Never started on a real computer; sandbox test results and unrun tests are listed. `quarantine-check-release` and `block-home-network-from-app` are now `prototyped` on that evidence.

## Example: torrent retrieval build template

- New illustrative example `guides/examples/torrent-retrieval/` (stack spec and plain-language guide): isolated downloads, an offline file check, an optional VPN and the choices a user can change. It is not a tested installation; its known gaps and unrun acceptance tests are listed. The guide tests accept it as the second approved example.

## Torrent and VPN layers, entries

- Seven new layers: `vpn-service`, `vpn-gateway`, `file-check` and `torrent` with `torrent-client`, `torrent-search` and `torrent-seedbox`. Each has a library guide step. A `torrent` domain links search, client and file check.
- 37 new fact-only entries: torrent clients and their engine, search tools, VPN gateways, commercial VPN services, seedbox providers, ready-made stacks, the ClamAV scanner and four design patterns. Prices and plan rules carry a 30-day recheck window.
- `docker-engine`: version floor for Docker Desktop on Windows (4.98.0, with WSL 3.0.3).
- The default layer order in the selection rules now places the new layers. Nothing here is installed or recommended.

## Catalog: Sysmon version update

- `windows-sysmon`: latest standalone release is now v15.31 (2026-12-15); dated recheck of the vendor page added. Earlier v15.3 source kept.

## Catalog: Windows endpoint and agent monitoring entries

- New fact-only `monitoring` entries for watching a Windows workstation and the AI agents that run on it: `windows-sysmon`, `opentelemetry-collector-contrib`, `grafana-alloy`, `telegraf`, `fluent-bit`, `windows-exporter`, `osquery`, `wazuh`, `velociraptor`, `meshcentral` and `codex-opentelemetry`. Each carries licence, latest release as of 2026-12-14, official sources with access times and markers, privacy notes and falsifiers. No grade or selection; the four collectors are recorded as overlapping alternatives, not layers to stack. `meshcentral` is remote management and is marked as a separate authority path, not read-only monitoring.
- `claude-code-opentelemetry`: dated recheck of the tool-content and raw API body flags (both off by default) and an overlap with `codex-opentelemetry`.
- Nothing here is installed, tested or recommended; Windows-native sources (security auditing, performance counters, Defender status, ETW, event forwarding, application control) stay as research leads until their edition and policy facts are sourced.

## Viewer: Architecture and Readiness views

- The stack builder gains two read-only tabs over the last prepared snapshot: Architecture (layers, entries, pieces and modes, shared copies, recorded relations and build order) and Readiness (failing, warning and unknown checks, open decisions, gaps, entries that can act on accounts). Builder stays the default and the only place that changes choices or downloads; exported files are unchanged.

## Viewer: approval tier for entries that can act on accounts

- The stack builder now blocks preparation when an entry that can act on accounts has approval tier A or B, the same rule `checks/esc_check.py` applies. C or blank is accepted; the page never sets a tier itself.

## Guide template and catalog formats 0.4

- Source capture and operation-specific rights, component hosts, runtime range checks, trading flow and admission gates, M0 move readiness, evidence-linked tracking and contract examples. The template is 0.4.0; no real build or runtime guard activation is claimed.

## Assets: family security pack (metadata only)

- `claude-code-control-level-profiles`: known gaps now reflect the source's subagent deny at levels 1 to 3 and its second-layer deny rules for secret-file variants and protected paths.
- `claude-code-family-core-guard` re-checked after its source closed the cheap bypasses: known gaps now list what is still allowed and what was closed; verification stays failed because forms a word-level parser cannot see still pass.
- New records `claude-code-family-core-guard` (verification failed: a synthetic bypass table run against a copy of the hook allowed many plain bypass forms, listed in known_gaps; kept separate from `claude-code-bash-guard`, whose launcher and variable handling differ), `claude-code-core-skills` (five skills as parts) and `claude-code-reviewer-agent`. All three: source null, gate user-yes-after-outside-review. The pack declares delegated reviewers unsupported and names an owner-held pin outside the guarded checkout as its trust root.
- `claude-code-control-level-profiles`: level 3 and up auto-allow sandboxed commands; known gaps now name the rules the shared deny list does not carry; a test for the subagent deny is added.
- `checks/test_asset_checks.py` lists the new records.

## Acceptance examples

- `checks/acceptance/`: two stack specs drawn from real stacks (options-focused trading research, evidence-first research), checked in the guide tests. Their README lists what the formats could not say and what is now closed (feed facts, acting on accounts, asset classes) or still open, with reasons.

## Guide template 0.3.0

- Safeguards: `AGENTS.md.jinja` now opens its rules with the shared seed block (R-SEED-01 to R-SEED-10, seed v0.1), copied word for word, followed by the build rules. R-ESC-11 is retired because it was the same rule as R-SEED-04; its ID is not reused. New `safeguards/rule-map.md` maps every build rule to the seed and is copied to `guide/safeguards/`. Builds gain four rules: read back every write (R-SEED-03), archive instead of delete (R-SEED-06), say which rules are enforced (R-SEED-09) and roles instead of names (R-SEED-10).
- `checks/guide_checks.py` stops when the rules file and the rule map disagree.
- Steps: optional `Example:`, `Expect:` and `Gate:` sub-lines under a numbered line, and a tier A **Floor check** line that reads entry version floors (`step-format.md` section 2a); `checks/guide_checks.py` checks where they sit and how they are marked. `L-credentials` opens with a floor check. `S-backup-restore-drill` notes each snapshot's ID and restores by that ID, never by "latest", with gate lines on the first backup and on the restore.
- Trading steps: every `L-trading*` step's Stop and ask names trading Tier C (orders on any account including paper, going live without a dated decision, publishing strategy files or results). Selection rule 3 makes lines that act on an entry that can act on accounts Tier C; decision points show the trading safety facts.

## Asset format 0.2

- Optional `parts` (core, add-on or variant), `module` block (applies_when, undo, must_refuse, conflicts), `source.version`, and kinds `module` and `generator`. `checks/asset_checks.py` checks the version, part ids, part roles, paths and module rules. New metadata-only record `claude-code-control-level-profiles` (levels 1 to 4 as variants of one settings asset; verdict rework: the presets do not yet say which rules they enforce). Its source has since fixed level 4, which now leaves the mode to user settings or `--permission-mode auto` because project settings ignore auto.

## Stack spec format 0.3

- Optional `asset_classes` and the `asset-classes-covered` check, which `checks/esc_check.py` recomputes from the chosen trading entries. The viewer's spec inspector reads 0.3 files; the stack builder still writes 0.2.

## Entry format 0.3

- Optional `asset_classes` and market-data `feed` facts (granularity, history, live, delivery, stated cost and terms, adjusted, point-in-time, delisted, option history). Harvested from the Trading Stack registry (checked 26 Oct 2026; not re-verified): asset classes for 78 entries, feed facts for 47. The viewer shows them. The schema-subset checker now enforces `uniqueItems`.
- Optional trading safety facts `acts_on_accounts`, `deterministic` and `llm_role`. `checks/esc_check.py` stops a stack spec that gives a choice that can act on accounts an `approval_tier` lower than C. Harvested for 123 entries from the Trading Stack registry (checked 26 Oct 2026; not re-verified): 20 can act on accounts, 76 cannot, 27 unknown. The viewer shows them on entry cards.
- Optional `floors`: minimum version, reason, how to check it and one official source. Needs `format_version: "0.3"`; 0.1 and 0.2 files stay valid. `checks/esc_check.py` checks the piece, duplicates and that the source is official. The viewer shows floors on entry cards. First use: `gitleaks` (8.19.0).

## Guide template 0.2.5

- Distinguish dated catalog versions, evidence-backed asset minimums, actual artifact pins and supported host releases.
- Clarify supported-LTS selection and equivalent rehearsal without changing installation approval, safeguards, schemas or checker code.
- Update template release stamps; unchanged safeguard files retain their previous stamps. No end-to-end build is claimed.
