# Torrent retrieval with file checks — illustrative build template

Status: example only. Not a tested installation, a recommendation, a person's configuration, or permission to act. See [stack-spec.json](stack-spec.json), format 0.4. Catalog revision: `ef1760fed18d5c0218ee944321f7dbb382149e0e`. The [guide template](../../template/README.md) explains how a spec becomes a private build guide.

## How it works

A torrent or magnet link names the pieces of a file. The client finds other people who have the pieces, downloads them, and checks each piece against the torrent's own hash. That proves the file matches the listing. It does not prove the file is safe, so this design treats every download as unknown until it passes a separate check.

```
publisher page or search → client → incoming folder → offline check → cleared folder
                             │
                             └─ optional: only through the VPN container
```

## Choices you can change

| Part | In this example | Other entries |
|---|---|---|
| Containers | `docker-engine` (Docker Desktop) | see layer `container-runtime` |
| File check | `clamav` with `quarantine-check-release` | — |
| Client | `qbittorrent` | `transmission`, `deluge`, `rtorrent` with `rutorrent`, `biglybt`, `rqbit` |
| Search | `publisher-direct-torrents`; `prowlarr` optional | `jackett`, `bitmagnet` |
| VPN container | `gluetun` with `app-through-vpn-network`, optional | `hotio-qbittorrent`, `docker-transmission-openvpn` |
| VPN service | undecided | `proton-vpn`, `private-internet-access`, `airvpn`, `mullvad-vpn`, `nordvpn`, `windscribe` |
| Rented server | skipped | `ultra-cc`, `whatbox`, `rapidseedbox`, `dediseedbox`, `seedboxes-cc` |

Ready-made stacks to compare with: `prowlarr-stack`, `maax6-media-stack`, `yams-media-server`, `abarbarich-arrstack`, `erkcet-plex-arr-stack`, `churn-media-stack`.

## Choosing a VPN

Read these four facts in the entry, then check them on the provider's page:

1. Torrent traffic is allowed on the plan you would buy. Free plans often block it.
2. Price for one month, price after renewal, and the refund window.
3. Port forwarding. It helps other peers connect; downloads work without it.
4. Support in the VPN container you chose.

A VPN hides the home address from other peers. The VPN company can still see the connection, and a VPN does not check files.

## Settings the builder fills in

- Folders: incoming (isolated) and cleared.
- Web page address: this computer only. Web password: set by the user.
- Limits: upload, download, disk space, seeding rule.
- File check: size limit, alerts for oversized and password-protected files.
- VPN: provider, protocol, country, port forwarding on or off. The key stays in a private file.

## Setup files

The [setup](setup/README.md) folder holds files that build this example. They have never been started on a real computer.

| Concern | How the files handle it | Evidence |
|---|---|---|
| Home network | A guard container blocks private addresses; the client and search page have no network of their own | 8 reach tests passed in a sandbox; not run with Docker |
| Privileges | All dropped; ordinary user; read-only system | File syntax only |
| Image versions | Pinned by fingerprint | Read from the registry's public listing 2026-12-15 |
| Run-external-program feature | Off; start-up refuses if it was turned on | Passed in a sandbox |
| Known flaws in images | A step before the first start | Not run |
| Password-protected archives | Blocked | Passed in a sandbox |
| File changed during the scan | The checked copy is what gets released | Passed in a sandbox |
| Windows download warning | Put back after release | Not run |

## Acceptance tests

The check with harmless samples passed in a sandbox on 2026-12-15 (21 cases, dummy signature). All others: not run.

| Test | Pass when |
|---|---|
| Check with harmless samples | Only the clean file is released; detection, oversized, password-protected, link, unfinished and wrong-checksum samples are stopped |
| Web pages | Need a password; do not open from another device |
| Home-network block | A home address fails; the internet works |
| VPN on | The client's public address is the VPN's |
| VPN off or restarting | The client has no internet |
| First download | An official Linux installer matches the publisher's checksum and reaches the cleared folder |

The spec is intentionally incomplete. Catalog checks can validate references and flag missing layers; they cannot show that a block, a VPN or a scan works.
