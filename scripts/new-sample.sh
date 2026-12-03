#!/usr/bin/env bash
# Usage: scripts/new-sample.sh <name> <path-to-sample>
# Creates malware/<name>/ with a defanged copy of the sample, hashes, static triage output, and notes.
# Static triage only: nothing here executes the sample.
set -euo pipefail
[ $# -eq 2 ] || { echo "usage: $0 <name> <sample>"; exit 1; }
root="$(cd "$(dirname "$0")/.." && pwd)"
dir="$root/malware/$1"; src="$2"
[ -f "$src" ] || { echo "no such file: $src"; exit 1; }
[ -e "$dir" ] && { echo "$dir exists"; exit 1; }
mkdir -p "$dir/samples" "$dir/triage" "$dir/evidence"
cp "$src" "$dir/samples/sample.bin"
chmod 0444 "$dir/samples/sample.bin"          # read-only, not executable
xattr -w com.apple.quarantine "0081;00000000;analysis;" "$dir/samples/sample.bin" 2>/dev/null || true
cd "$dir/triage"
S="../samples/sample.bin"
{ shasum -a 256 "$S"; shasum -a 1 "$S"; md5 "$S"; command -v ssdeep >/dev/null && ssdeep "$S"; } > hashes.txt 2>&1 || true
file "$S" > file.txt
strings -a -n 6 "$S" > strings.txt
command -v exiftool >/dev/null && exiftool "$S" > exif.txt 2>&1 || true
command -v checksec >/dev/null && checksec --file="$S" > checksec.txt 2>&1 || true
command -v binwalk >/dev/null && binwalk "$S" > binwalk.txt 2>&1 || true
command -v rabin2 >/dev/null && rabin2 -I -i -z "$S" > rabin2.txt 2>&1 || true
[ -d "$root/yara-rules" ] && command -v yara >/dev/null && yara -r "$root/yara-rules" "$S" > yara.txt 2>&1 || true
cat > "$dir/notes.md" <<N
# $1
- Source: 
- SHA-256: $(shasum -a 256 "$S" | cut -d' ' -f1)
- Type: $(cut -d: -f2- file.txt)
## Triage
## Dynamic (ctf-sandbox container only: image, network mode)
## IOCs
## Conclusion
N
echo "Created $dir (sample is read-only and non-executable; do NOT run it on this Mac)"
