#!/usr/bin/env bash
# Create a challenge folder from the template in the category folder.
# Usage: scripts/new-challenge.sh <category> <challenge-name>
#   category: pwn | rev | web | crypto | forensics | misc | stego | osint
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CATEGORIES="pwn rev web crypto forensics misc stego osint"

if [ "$#" -ne 2 ]; then
  echo "usage: $0 <category> <challenge-name>" >&2
  echo "categories: $CATEGORIES" >&2
  exit 1
fi

CATEGORY="$1"
NAME="$2"

case " $CATEGORIES " in
  *" $CATEGORY "*) ;;
  *) echo "unknown category: $CATEGORY (use one of: $CATEGORIES)" >&2; exit 1 ;;
esac

if ! printf '%s' "$NAME" | grep -Eq '^[A-Za-z0-9][A-Za-z0-9._-]*$'; then
  echo "challenge name must use letters, digits, dot, dash or underscore: $NAME" >&2
  exit 1
fi

DIR="$ROOT/$CATEGORY/$NAME"
if [ -e "$DIR" ]; then
  echo "already exists: $DIR" >&2
  exit 1
fi

mkdir -p "$DIR"

cat > "$DIR/notes.md" <<EOF
# $NAME

Source: <where it came from, e.g. courses/<course>/<path>, or the CTF event and challenge name>
Type: $CATEGORY   Arch: <x86 / x86-64 / other>   Lab: <Mac static, or ctf-lab container>

## Recon

- \`file\`:
- \`checksec\`:
- Key functions / strings:

## Thought process

What I think the program does, what I'm unsure of, and what I'll test next.

## Attempts

| Try | What I changed | What happened |
|-----|----------------|---------------|

## Solution

The primitive, the key insight, and why it works.

## Status

- [ ] Recon
- [ ] Root cause identified
- [ ] Exploit runs in the lab
- [ ] Notes reviewed
EOF

cat > "$DIR/solve.py" <<'EOF'
#!/usr/bin/env python3
# Solve for this challenge. Run locally first:
#   ~/.venvs/re-pwn/bin/python solve.py
from pwn import *

context.binary = elf = ELF('./challenge', checksec=False)
context.log_level = 'info'


def start():
    if args.REMOTE:
        return remote(args.HOST, int(args.PORT))
    return process(elf.path)


io = start()
# io.sendlineafter(b'> ', payload)
io.interactive()
EOF
chmod +x "$DIR/solve.py"

echo "created $DIR"
echo "  notes.md  solve.py"
