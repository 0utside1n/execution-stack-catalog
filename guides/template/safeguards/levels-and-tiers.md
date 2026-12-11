# Control levels and action tiers (template 0.3.0, DRAFT)

Two separate dials. **Levels** say how much the agent may do without asking. **Tiers** say how much ceremony one action needs and who does it.

## Levels

| Level | Name | What the agent may do |
|---|---|---|
| 1 | Look only | Read and explain. The user runs every change. No commands on a server. |
| 2 | Ask each time (default) | Read-only checks without asking; a yes for each change and for each command on a host. |
| 3 | Plan, then work | Show the plan for the step and get one yes, then work inside it. Still asks for: server commands, guide proposals, changes to files that control running services, and pushes. |
| 4 | Hands-off | Only where the step's `level.highest` is 4. The same exceptions as level 3 still ask. |

- Each step names a recommended and a highest level. The agent never works above the highest.
- The agent never raises its own level. Only the user does.
- After two failures in a row, the agent drops one level and says so.
- **Check-ins.** Ask "Level N, still right?" with three answers (keep, more control, more automation): at each step start and session resume, after a failure, before any Tier C action, and after a long run of approvals (roughly ten), when batching may be offered. Record the level and the date in `RESUME.md`.
- If a new level needs a different settings preset for the coding agent, the user changes that preset; the agent does not.

## Tiers

| Tier | Who acts | Examples | Ceremony |
|---|---|---|---|
| A | Agent, freely | Read files, list status, validate a config quietly | Say what ran |
| B | Agent, after a yes | Write build files and tracking rows, run the safe command set, commit, push to the private remote | Before each: what, why, risk and undo, in at most three plain lines. One change per yes |
| C | The user, always | Sign-ins, keys and passwords, payments, admin or root prompts, choosing providers, regions, sizes or models, deleting real data, firewall, network and SSH changes | The agent prepares exact lines and the undo; the user runs them |

The tier of a step is the highest tier of any line in it (`tier_max`). A choice's `approval_tier` in the stack spec, when present, raises the lines that act on that choice's pieces, in its building step and its decision (selection rule 3). It never lowers any line.

These action tiers are not the same thing as the "risk tier" an organisation might give to a change, such as Tier 1 for enabling a guard in a real build.

Basis: the source-pattern review rated the guide's `levels-and-tiers` pattern **keep** ("the agent may lower its level, never raise it"). Rewritten in ESC's words, with the guide's own rule ids, skill names and server alias left out.
