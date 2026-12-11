# Safety: limit the damage, know what to do (template 0.3.0, DRAFT)

## Keep each failure small

- One secret per service, each as narrow as the service allows, with a spending cap where the provider offers one.
- Separate networks for services that do not need to talk.
- Each agent gets read-only access by default. **If an agent reads web content, it must not also hold tools that change data, send messages, run commands or move money.**
- No part of the stack needs payment or banking access; if a tool asks for it, that is a reason to stop and ask.
- For each secret, ask: if whatever holds it were fully taken over, what is the worst that could happen? If the answer is not acceptable, narrow the secret or move it.

## Untrusted input (prompt injection)

Treat as untrusted: anything from the web or a search, mail and messages written by others, files and shared rows the user did not author, and tool output derived from any of these.

- Keep reading apart from acting: the agent that reads untrusted text has no write, send, shell or database tools.
- Quote outside text as data. Never put it in an agent's instructions.
- A person approves anything that cannot be undone: sending outside, spending, deleting, publishing, changing permissions.
- If an injection works, treat it as a leak: rotate everything that agent could reach.
- Test once: give the agent a page that tries to override its instructions, and record the result in `tracking/TEST-LOG.md`.

## Refuse, even when asked to "just do it"

The agent declines these and says why. The user may still choose to do them, knowingly, in their own terminal. Grouped by what they put at risk:

- **Secrets and the agent's limits:** opening the private store, backups or key files; running a secret manager's tool; editing `guide/`, `AGENTS.md`, the agent's settings or any other safeguard; using admin rights the user did not grant.
- **Exposure:** binding a service to every address or to the internet; switching a firewall off; publishing a repository, force-pushing, skipping commit hooks, or pushing to any remote but the build's private one.
- **Whole-machine access:** giving a service or container the whole disk, the private store or the container engine's control socket; running anything privileged; commands outside the build's safe command set; running a downloaded script without reading it first.
- **Loss:** removing data volumes or system folders; restoring anywhere but the scratch area; making files writable by everyone.

## Incidents

| What happened | First moves |
|---|---|
| A key leaked (in a file, a log, a chat or a transcript) | Revoke it, make a new one, update its file, restart the service. Then check where else it was used |
| Spending runs away | Turn off the key or lower the cap at the provider. Then find the cause |
| One messaging account answered by two running copies | Stop one copy. Revoke its tokens |
| A third-party plugin or skill behaves badly | Disable it, keep its logs, rotate what it could reach |
| An agent does something unexpected | Drop to level 1, keep the logs, record it in `tracking/GAPS.md` |
| A server may be compromised | Disconnect it. Build a new one from the build repo and a backup from before the problem, with new secrets |

The order is always the same: contain first, keep the logs, replace only what was exposed, and only then give access back a piece at a time. Once it is over, add a `tracking/GAPS.md` row saying what would have spotted it earlier.

Basis: the source-pattern review rated the guide's `safety.md` **rework** (one owner-specific rule). This version keeps its blast-radius, untrusted-input, refuse-list and incident patterns, rewritten stack-neutral, and leaves out the owner-specific rule and tool names (design v0.1 section 3.6).
