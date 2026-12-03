---
description: Scaffold a new challenge folder (notes.md and solve.py) under the category folder
argument-hint: <category> <challenge-name>
---

Create a new challenge folder for this workspace.

1. Parse the arguments: category and challenge name. The category must be one of `pwn rev web crypto forensics misc stego osint`. The name must use letters, digits, dot, dash, or underscore.
2. If either is missing or invalid, ask for it. Don't guess.
3. Run `scripts/new-challenge.sh <category> <name>` from the workspace root.
4. Show the user the folder path and the two files created. Then remind them: fill in the Source line in `notes.md`, and do recon on the Mac first (`file`, `checksec`, `strings`, `r2 -A`).
5. Don't add the challenge to `progress.md` yet. That happens after the first attempt.

Arguments: $ARGUMENTS
