---
id: "M1"
title: "Choose, provision and harden the live host"
phase: move
kind: core
layers: [hosting-provider]
entries: ["{{ choice.entry }}"]
decisions: [hosting-provider]
requires: [M0, S-rehearse-change]
adds_data: false
assets: []
tier_max: C
level: {recommended: 2, highest: 2}
template: {id: "M1", version: "0.4.0"}
basis: "the source-pattern review keep: patterns agent-server-limits, tailnet-only-access, networking; milestone 2.1 structure (rework: region hints removed)"
---

# Choose, provision and harden the live host

## Goal

A live host exists, reachable only over the private network (or the platform's own authenticated access), with a firewall, automatic security updates, the runtime installed, and limited, tested rights for the coding agent.

## Before you start

- Every build-phase step is done in `tracking/checkpoints.yaml`.
- If the live environment is `free-serverless`, not a rented host, this step shrinks: (C) the user creates the platform account and project, turns on account protections and spending limits, and (B) the agent lists the platform's access rules and the **names** of the secrets it expects. Deploying is done by the user or by the repository's CI; the agent never holds a deploy token or a token that can read the platform's secret store (R-ESC-02). Steps 2 to 6 below are replaced by that, and the checkpoint keeps only "nothing public that should not be" and "secrets only in the platform's store".
- Size the host from measurements taken in the build phase, plus the live-only services, plus headroom. The agent proposes a size class; the user chooses and pays.

## Decisions

| Layer | ESC entry | Notes |
|---|---|---|
| hosting-provider | {{ choice.entry }} or undecided | The user picks the provider, region and size (Tier C) |

## Steps

1. (C) The user creates the host and its first admin access, and turns on any account-level protections the provider offers. For a host distribution with LTS releases, choose a supported LTS of the chosen distro; check official support and tool compatibility as specified in the step format.
2. (C) The user (with lines the agent prepared) turns on the firewall, allowing inbound only from the private network, and turns on automatic security updates. Keep a second session or the provider's console open. **Check** each command against the operating system's docs.
3. (C) The host joins the private network; the access rules allow only the user's devices to reach it.
4. (B) The agent drafts its own limits on the host: its own account, key-only sign-in, writing only in the stack folder, and a short exact list of admin commands it may run without a password. (C) The user reads the draft, removes anything unclear, checks the syntax with the system's own checker, and installs it.
5. (C) The user installs the runtime chosen at F3, pinned, from lines the agent prepared. **Check** its install docs.
6. (C) The user takes a snapshot of the hardened host at the provider.

## Checkpoint

The user verifies:
- [ ] From outside the private network, nothing answers on the public address. Evidence: `TEST-LOG.md`.
- [ ] Sign-in works over the private network. Evidence: `TEST-LOG.md`.
- [ ] An admin command on the agent's list works with no password prompt, and one off the list is blocked. Evidence: `TEST-LOG.md`.
- [ ] Automatic security updates are on. Evidence: `TEST-LOG.md`.
- [ ] A snapshot of the hardened host exists. Evidence: user confirmed.

## Undo

Destroy the host at the provider (Tier C). Nothing has moved yet.

## Common problems

- **Locked out after a firewall change.** Use the provider's console; this is why it stays open during the step.
- **Membership in the runtime's admin group.** It is close to full admin rights. Limits stop mistakes and keep admin actions visible; they do not stop a determined attacker. Keep the agent to the safe command set.

## Stop and ask

The fixed list, and:
- any step would open an internet port or remove the last way back in;
- the agent's draft would let it open a shell or an editor, install packages, or change the firewall, networking, SSH or user accounts.

## Records

`DECISIONS.md`: provider, size class. `TEST-LOG.md`: every check. Stack README: host access.

## Assets

None. A host-side guard, if wanted, is an enable step with its own gate.

## Status

Library step, never run as written.
