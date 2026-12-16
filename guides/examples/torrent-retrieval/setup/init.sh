#!/bin/sh
# Runs once before the apps: folder owners and first settings. No network.
set -eu
mkdir -p /q/done /q/incomplete /qb/qBittorrent
[ -f /qb/qBittorrent/qBittorrent.conf ] || cp /qBittorrent.conf /qb/qBittorrent/qBittorrent.conf
# The run-a-program feature must stay off.
if grep -A3 '^\[AutoRun\]' /qb/qBittorrent/qBittorrent.conf | grep -qi 'enabled=true'; then echo "Run external program is ON; refusing to start"; exit 1; fi
chown -R 1000:1000 /qb /pr
chown 1000:1000 /q /q/done /q/incomplete /staging
