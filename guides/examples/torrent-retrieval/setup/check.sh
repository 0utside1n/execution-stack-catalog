#!/bin/sh
# Usage: check.sh NAME [SHA256]
# Copies NAME out of quarantine first, checks the copy, and releases that same copy only if every check passes.
Q=${Q:-/quarantine/done}; S=${S:-/staging}; C=${C:-/cleared}; DB=${DB:-/var/lib/clamav}; N=$1; WANT=$2
W="$S/work"
stop() { echo "BLOCKED: $1"; rm -rf "$W"; exit 1; }
trap 'rm -rf "$W"' EXIT
case "$N" in ""|.|..|*/*) stop "give one file or folder name, without slashes";; esac
[ -e "$Q/$N" ] || stop "not found in finished downloads: $N"
[ ! -e "$C/$N" ] || stop "already in the cleared folder: $N"
find "$DB" -name 'daily.*' -mtime -7 2>/dev/null | grep -q . || stop "virus signatures are missing or older than 7 days"
[ -z "$(find "$Q/$N" ! -type f ! -type d)" ] || stop "contains links or special files"
rm -rf "$W"; mkdir -p "$W" || stop "no staging space"
cp -RP "$Q/$N" "$W/" || stop "copy failed"
F="$W/$N"
[ -z "$(find "$F" ! -type f ! -type d)" ] || stop "contains links or special files"
[ -z "$(find "$F" -name '*.!qB')" ] || stop "download is not finished"
[ -n "$(find "$F" -type f)" ] || stop "nothing to check"
VERIFIED=no
if [ -n "$WANT" ]; then
  [ -f "$F" ] || stop "a checksum works on one file, not a folder"
  [ "$(sha256sum < "$F" | cut -d' ' -f1)" = "$(echo "$WANT" | tr A-F a-f)" ] || stop "checksum does not match"
  VERIFIED=yes; echo "checksum matches"
fi
BIG=$(find "$F" -type f -size +2000000000c)
if [ -n "$BIG" ]; then
  [ $VERIFIED = yes ] || stop "too big for the scanner; give the publisher's SHA-256"
  echo "over 2 GB: not scanned, accepted on the publisher's checksum"
else
  clamscan -d "$DB" -r --infected --alert-encrypted=yes --alert-exceeds-max=yes \
    --max-filesize=2000M --max-scansize=2000M "$F" || stop "scanner found something, could not open it, or could not finish"
fi
RISKY=$(find "$F" -type f | grep -iE '\.(exe|msi|msix|appx|scr|bat|cmd|com|pif|ps1|vbs|vbe|js|jse|wsf|hta|lnk|url|jar|reg|dll|cpl|docm|xlsm|pptm|iso|img|vhd|vhdx)$')
[ -z "$RISKY" ] || { echo "WARNING, these can run code or hide files that do:"; echo "$RISKY" | sed "s|^$W/|  |"; }
cp -RP "$F" "$C/$N" || { rm -rf "${C:?}/$N"; stop "release copy failed"; }
diff -r "$F" "$C/$N" >/dev/null || { rm -rf "${C:?}/$N"; stop "released copy differs from the checked copy"; }
echo "RELEASED: $N"
