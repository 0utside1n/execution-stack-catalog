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
| Search | `publisher-direct-torrents`; `prowlarr` optional | `jackett`, `bitmagnet`, or the client's own [built-in search](#built-in-search) |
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

## Built-in search

qBittorrent can search torrent sites from its own Search tab. It is off until you turn it on, and this example does not need it.

**Read this first.** Each search plugin is a Python script written by someone else. The project's [install page](https://github.com/qbittorrent/search-plugins/wiki/Install-search-plugins) says plugins are not guaranteed to be safe and tells you to read the script before installing it. A plugin runs with the client's own rights. In a sandbox test, a harmless test plugin could read the client's settings, read and write the download folder, and start another program.

### Which search to use

| | Publisher's own page | Prowlarr (optional here) | Built-in search |
|---|---|---|---|
| Good for | One known file, such as a Linux installer | Searching many sites often | A quick search with nothing extra to run |
| Runs as | Your browser | Its own container, without access to the download folder | Scripts inside the client, with access to its settings and downloads |
| Upkeep | None | One app to update | Plugins break when sites or Python change |

### Turn it on

1. Python 3 must be present. The container image used here already includes it. On a desktop install, get it from python.org.
2. Choose View > Search Engine, then open the Search tab.
3. Choose Search plugins > Check for updates. That installs the project's default set.
4. Turn off any site you do not want. Every search contacts the sites behind the plugins that are on.

To add another site, open its script from the [community list](https://github.com/qbittorrent/search-plugins/wiki/Unofficial-search-plugins) and read it. Stop if it reads files, starts programs, hides its code or contacts an address that is not the site. Then choose Install a new one, and use the link to the raw `.py` file. Avoid bundles that install many scripts at once, because nobody reads them all.

### If search does not work

| Problem | Try | Where this comes from |
|---|---|---|
| The plugin list is empty, or every search fails | Update Python, then restart the client | User reports |
| Still empty | Close the client, rename the `nova3` folder, restart, then Check for updates. This removes every plugin, including ones you added | User reports; removal seen in the sandbox test |
| Still empty in a container | Copy the project's [default plugin files](https://github.com/qbittorrent/search-plugins/tree/master/nova3/engines) into `nova3/engines`, then restart | One user report on 5.3 in Docker; also worked in the sandbox test |
| "Not supported", or nothing is added | The saved file may be a web page, not the script. Use the raw link | User reports; a saved web page was refused in the sandbox test |
| Search stops when a SOCKS proxy is on | Use a current client version. Older ones had proxy faults, and a `#` in the proxy password broke plugins in 5.2.2 | [Issue 24208](https://github.com/qbittorrent/qBittorrent/issues/24208), [issue 24887](https://github.com/qbittorrent/qBittorrent/issues/24887) |
| A result opens but nothing downloads | The plugin may return a page address instead of a magnet link. Get the link from the site | One user report |

The `nova3` folder is in `%localappdata%\qBittorrent` on Windows, `~/.local/share/qBittorrent` on Linux, and `/config/qBittorrent` in the container image used here.

Files found through search are unknown files. They go through the same check as any other download.

What was tested on 2026-12-16: client version 4.6.3 in a sandbox, without Docker. Not tested: version 5.3.1, the container, the Check for updates button (the sandbox had no route to it) and a real search.

User reports: r/qBittorrent threads [1ar12wh](https://www.reddit.com/r/qBittorrent/comments/1ar12wh/), [1fyidm8](https://www.reddit.com/r/qBittorrent/comments/1fyidm8/) and [1xebicp](https://www.reddit.com/r/qBittorrent/comments/1xebicp/), and r/torrents thread [1n3kfuv](https://www.reddit.com/r/torrents/comments/1n3kfuv/), read 2026-12-16.

## Files the client skips

The setup files tell qBittorrent not to download files with these endings:

| Kind | Endings |
|---|---|
| Shortcuts | `.lnk`, `.url`, `.pif` |
| Scripts | `.bat`, `.cmd`, `.ps1`, `.vbs`, `.vbe`, `.jse`, `.wsf`, `.wsh`, `.hta` |
| Screensavers | `.scr` |

This is an early filter, not a safety check. It looks only at names. A renamed file, or one inside an archive, still gets through, so every download still goes through the file check.

**Not skipped, on purpose**

- Installers, disc images, archives and documents (`.exe`, `.msi`, `.iso`, `.zip`, `.pdf`), because many downloads you want are these.
- `.js`, because ordinary software and web page downloads contain it.
- `.com`. In version 5.3.1 a pattern also matches folder names, so `*.com` would skip everything in a folder named after a website.

The file check warns about most of these types when it finds them outside an archive. It does not warn about `.zip` or `.pdf`.

**Change the list:** Options > Downloads > Excluded file names, one pattern per line. Changes apply to torrents you add afterwards. To get one skipped file, open the torrent's Content tab and set its priority to Normal. The setup file is copied only on the first start, so editing it later changes nothing.

**What you will notice**

- Skipping is silent. The torrent still shows as complete.
- A torrent that holds only a skipped file stays at 0%.
- A hidden `.parts` file may appear in the incoming folder. It holds leftover pieces shared with skipped files. Leave it while the torrent is active.

What was tested on 2026-12-16: version 4.6.3 in a sandbox, without Docker, with a transfer between two local clients. Skipped files never appeared in the folder, the others arrived, and the file check released them. The setting names and the folder rule for 5.3.1 were read in [its source](https://github.com/qbittorrent/qBittorrent/blob/release-5.3.1/src/base/bittorrent/sessionimpl.cpp); version 5.3.1 was not run.

## Settings the builder fills in

- Folders: incoming (isolated) and cleared.
- Web page address: this computer only. Web password: set by the user.
- Limits: upload, download, disk space, seeding rule.
- Skipped file endings: start with the [list above](#files-the-client-skips) and edit it.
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
| Shortcuts, scripts and screensavers | [Skipped by name](#files-the-client-skips) before download | Passed in a sandbox on client 4.6.3; 5.3.1 not run |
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
| Skipped files | A torrent with a harmless `.url` file finishes without it, and the list shows in Options |
| Built-in search, if used | Check for updates fills the plugin list, a search returns results, and the plugins are still there after a restart |

The spec is intentionally incomplete. Catalog checks can validate references and flag missing layers; they cannot show that a block, a VPN or a scan works.
