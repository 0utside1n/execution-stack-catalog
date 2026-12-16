# Torrent setup files v0.3

Status: never started on a real computer. The check script and the firewall rules passed tests in a throwaway sandbox on 2026-12-15. Containers, a VPN and a real torrent have not been run.

## What each file does

| File | Job |
|---|---|
| `compose.yaml` | The containers: network guard, client, optional search, signature updater, file check |
| `firewall.sh` | Blocks the home network for the client and the search page. If it fails, they do not start |
| `init.sh`, `qBittorrent.conf` | First settings: finished and unfinished folders, limits, run-a-program feature off, [skipped file endings](../stack-spec.md#files-the-client-skips) |
| `check.sh` | Copies a finished download, checks the copy, releases that copy to `cleared` |
| `check.ps1` | Run this on Windows: updates signatures, runs the check, puts back the Windows download warning |
| `compose.vpn.yaml`, `vpn-rules.txt` | Optional: turns the network guard into a VPN. Needs a paid VPN and a private `vpn.env` |

## Before the first start

1. Update Docker Desktop (4.98.0 or later) and WSL (3.0.3 or later).
2. Scan the four pinned images for known flaws, for example with Trivy, and read the results. Decide about any serious finding first.
3. Check that newer image versions have not fixed a security problem since 2026-12-15. If they have, change the version and the fingerprint together.
4. With a VPN: prefer Gluetun 3.41.4 final when it is out. The pinned 3.41.4-rc2 is a test release, chosen because 3.41.3 can leak briefly when a WireGuard tunnel goes down.

## Start and use

1. `docker compose up -d`, then open `http://127.0.0.1:8080`. The first password is in the client's log; change it.
2. Optional search page: `docker compose --profile search up -d`, then `http://127.0.0.1:9696`. Set a login. The client also has its own search; read [Built-in search](../stack-spec.md#built-in-search) before turning it on.
3. After a download finishes: `./check.ps1 "file name"`, with the publisher's SHA-256 as a second value when there is one.
4. Use only what is in `cleared`.

The containers do not start by themselves after a reboot. That keeps the block in place before anything connects.

## Tests still to run on the real computer

| Test | Pass when |
|---|---|
| Containers start as an ordinary user with a read-only system | All healthy, settings survive a restart |
| Home-network block | A home address fails from the client; the internet works |
| IPv6 | Off inside the containers |
| Web pages | Open on this computer only and need a password |
| VPN on, off and restarting | VPN address when on; no internet when off |
| Download warning | Windows shows the file as downloaded from the internet |
| First download | An official Linux installer matches its checksum and reaches `cleared` |

## Limits

- A clean scan lowers risk; it does not prove a file is safe.
- Skipped file endings are matched by name only. They do not replace the file check.
- Files over 2 GB are not scanned. They pass only with the publisher's checksum.
- Name lookups go to Quad9 (9.9.9.9) when no VPN is used.
- Without a VPN, other peers see the home address.
- Starting the client accepts qBittorrent's notice that you are responsible for what you share.
