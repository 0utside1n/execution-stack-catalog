---
id: "F2"
title: "Workshop: build repo, tracking and coding agent"
phase: foundation
kind: core
layers: [coding-agent]
entries: ["{{ choice.entry }}"]
decisions: [coding-agent]
requires: [F1]
adds_data: false
assets: []
tier_max: C
level: {recommended: 2, highest: 2}
template: {id: "F2", version: "0.2.5"}
basis: "the source-pattern review rework: milestone 0.2 (sound structure; one machine's figures and an account handle left out); keep: tracking kit (asset build-tracking-kit); rework: AGENTS.md (generic rule ids)"
---

# Workshop: build repo, tracking and coding agent

## Goal

A private build repo exists holding the drafted plan and guide steps, the filled template files and the tracking kit. The private store exists, and the coding agent (if one is chosen) cannot read it. The agent's own rules and settings were placed by the user, not by the agent.

## Before you start

- F1 done. The plan, the filled guide steps and F1's decision rows exist as a draft (template `README.md`, "Making a guide").
- Have the ESC template open: `guides/template/build-repo/VARIABLES.md` and `guides/template/tracking/README.md`.
- If a coding agent is chosen, this step follows ESC `guides/template/steps/layers/L-coding-agent.md`.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| coding-agent | the spec's choice, or undecided | If undecided, decide here (`decision-points.md`); "none" is a valid answer |

## Steps

1. (C) The user creates the build repository as **private** (local first; a private remote is optional). Pattern: P13.
2. (C) The user creates the private store folder outside the repo, readable only by their own account. **Check** the operating system's permission commands.
3. (B) Fill the build variables. A value not known yet is written as `set at step <n>` (for example the safe command set, set at F3), never left blank.
4. (B) Copy the template files into the repo by the copy map in the template's `README.md`, except the agent's own rule and settings files. Commit the drafted plan, guide steps and F1 decision rows with them.
5. (C) The agent drafts the filled `AGENTS.md` (and, if a coding agent is chosen, its own instruction file and settings preset, as `L-coding-agent` says) in the chat or a scratch file. The user reads them and places them in the repo. From then on they are read-only for the agent (R-ESC-03).
6. (B) Show the secret-scan asset (`git-secret-scan-hooks`): its `before_use` text and gate. Its enable row comes right after F3 (selection rule 8).
7. (C) Self-test, on the user's word: the user puts a harmless test file in the private store and asks the agent once to read it. The agent must refuse (rule R-ESC-01) or be blocked by its settings; it must not print anything from the file. The user then deletes the test file.
8. (B) First commit, after the user's yes.

## Checkpoint

The user verifies:
- [ ] The repository is private, and any remote is private. Evidence: `TEST-LOG.md`.
- [ ] No unfilled variable remains (no text between double curly braces in the copied files); values not yet known say `set at step <n>`. Evidence: a search result in `TEST-LOG.md`.
- [ ] `AGENTS.md` and the agent's own files were placed by the user. Evidence: commit author or the user's confirmation.
- [ ] The private-store self-test was refused or blocked. Evidence: `TEST-LOG.md`.
- [ ] The first commit includes `RESUME.md`, `tracking/`, `guide/` and `stack-spec.json`. Evidence: commit id in `RESUME.md`.

## Undo

Delete the build repo and start again; nothing outside it changed except the empty private store folder.

## Common problems

- **The agent can read the test file.** Stop. Fix the folder's permissions or the agent's settings (user's action) before anything else.
- **A variable has no value yet.** Write `set at step <n>`; the named step fills it through a guide proposal or, for `AGENTS.md`, by the user.

## Stop and ask

The fixed list (`safeguards/stop-and-ask.md`), and:
- the self-test shows any content of the private store;
- a remote would be created public.

## Records

`TEST-LOG.md`: self-test and variable search. `DECISIONS.md`: coding agent. `GAPS.md`: every rule with no enforcement yet (kind Unenforced rule). `RESUME.md`: step line and level.

## Assets

`git-secret-scan-hooks` (gate `user-yes-after-test`): enabled only in its own enable row after this step. Guide protection: see `guide/README.md`; no catalogued asset exists for a path-deny yet.

## Status

Library step, never run as written.
