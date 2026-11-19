#!/usr/bin/env bash
# Install the root-requiring CTF/RE/malware tools with MacPorts, then user-level extras.
# Run this in a plain Terminal tab (not the Claude prompt): sudo needs a TTY for your password.
#
#   bash /Users/rasta/Documents/CTF/scripts/install-tools.sh
#
# Nothing here deletes files. It only installs. Never store the sudo password anywhere.
set -euo pipefail

PORT=/opt/local/bin/port
export PATH="/opt/local/bin:/opt/local/sbin:$HOME/.cargo/bin:$HOME/.local/bin:$PATH"

if [ ! -x "$PORT" ]; then
  echo "MacPorts not found at $PORT. Install MacPorts first." >&2
  exit 1
fi

echo "==> Refreshing the MacPorts index (needs sudo)"
sudo "$PORT" selfupdate

# Verified missing on 2026-11-19: 7z, yara, upx, wget, nikto, ssdeep, volatility3.
# Not installed here on purpose: qemu (MacPorts builds qemu only for system emulation on
# macOS; foreign-arch runs go to the ctf-lab container on dockerhost).
PORTS=(
  p7zip      # 7z: extract password-protected sample zips for static work
  yara       # pattern rules for malware triage (rules go in malware/rules/)
  upx        # packer detection and unpacking of practice samples
  wget       # downloads
  nikto      # web scanner for lab targets only
  ssdeep     # fuzzy hashing for sample comparison
  patchelf   # ELF patching for libc swaps
  nasm       # assembler for shellcode work
  socat      # relays and network practice
  rizin      # radare2 fork, second opinion on static analysis
)

echo "==> Installing MacPorts packages: ${PORTS[*]}"
for p in "${PORTS[@]}"; do
  if "$PORT" installed "$p" 2>/dev/null | grep -q "(active)"; then
    echo "    $p already installed, skipping"
  else
    sudo "$PORT" install "$p"
  fi
done

# pwninit is not a MacPorts port. Build it from crates.io into ~/.cargo/bin (no sudo).
if command -v cargo >/dev/null 2>&1; then
  if command -v pwninit >/dev/null 2>&1; then
    echo "==> pwninit already installed, skipping"
  else
    echo "==> Installing pwninit from crates.io (user-level, no sudo)"
    cargo install --locked pwninit
  fi
else
  echo "==> cargo not found; skipping pwninit"
fi

echo "==> Verifying"
for t in 7z yara upx wget nikto ssdeep patchelf nasm socat rizin pwninit checksec r2 ggdb; do
  printf "    %-10s " "$t"
  command -v "$t" || echo "MISSING"
done
echo "Done."
