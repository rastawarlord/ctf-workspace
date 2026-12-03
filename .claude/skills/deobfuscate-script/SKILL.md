---
name: deobfuscate-script
description: Deobfuscate a script (JavaScript, PowerShell, Python, shell, or similar) layer by layer in this workspace. Works on copies in outputs/, records each layer in notes.md, and never runs the script. Use for obfuscated scripts, encoded payloads, or "unpack this layer" requests.
---

# Deobfuscate script

Static only. Never run the script, and never execute any decoded layer. Deobfuscation here means reading and transforming text.

## Rules

- Keep the original in `inputs/` or `malware/<name>/samples/`, unchanged and read-only.
- Work on copies in `outputs/<name>/` (for a malware sample, `malware/<name>/` is fine if the samples folder is untouched).
- Record each layer in the challenge's or sample's `notes.md`: layer number, method, the command or script that decoded it, and the SHA-256 of the output.
- Don't evaluate or `eval` a layer. Print it, read it, and decode it with a small script that only transforms data.
- Decode with a Python script run from the Mac with `-I` (isolated mode), for example `~/.venvs/re-pwn/bin/python -I decode.py`. Keep the script outside the sample folder.

## Steps

1. Hash the original first (`shasum -a 256`) and record it in `notes.md`.
2. Identify the outer layer: encoding, string building, compression, or a dropper. Check with `file`, `head`, and a printable-strings pass.
3. Peel one layer. Write the output to `outputs/<name>/layer-01.<ext>`. Hash it and record it.
4. Repeat until the output is plain code or data. Stop at any layer that calls out to a network address or runs a command. Record the address or command as an IOC. Don't follow it.
5. Summarize what the script does in `notes.md`: its behavior, IOCs, and the layers.

## Output

- `outputs/<name>/layer-NN.*` for each layer, plus a short listing of the layers in `notes.md`.
- Nothing in `outputs/` is committed. It can be rebuilt from the original.
