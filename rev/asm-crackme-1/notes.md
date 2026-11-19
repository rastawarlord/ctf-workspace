# asm-crackme-1

Source: written by us for practice. Source code is intentionally not included. The binary is `bin/asm1`.
Type: rev, x86-64 Linux ELF (static, not stripped, no libc). Lab: ctf-lab container for runs; Mac for static.

## Goal

Find the password that makes `asm1` print `access granted`.

## What you have

- `bin/asm1`: the binary.
- Nothing else. No source, no answer.

## Reference (look here first)

Reference PDFs: `CTF/library/` (not in git). Our summary: `notes/intel-asm-crib.md`.
- `notes/intel-asm-crib.md`: our crib with the instructions used here and PDF page references.
- `tiny-guide-to-x86-assembly.pdf`: basics, control flow.
- `325462-sdm-vol-1-2abcd-3abcd.pdf`: Intel SDM. Instruction entries in Volume 2, for example `movzx` (PDF p. 480), `cmp` (p. 751), `xor` (p. 1712), `syscall` (p. 1873).

## Tasks

1. Recon on the Mac: `file bin/asm1`, `objdump -d -M intel bin/asm1 | less`. Find `_start`.
2. Identify each `syscall` and what it does (`rax` value and arguments). Which one reads input, which one prints?
3. Trace the input: how many bytes are read, and how are they compared? Write each step as one sentence.
4. Describe the transform on one character in plain words.
5. Write `solve.py` that computes the password from the target bytes in the binary (read them with `objdump -s -j .rodata` or Python `ELF`).
6. Confirm in the lab: run `./bin/asm1` with your password through `run_in_lab`.

## Attempts

| Try | What I changed | What happened |
|-----|----------------|---------------|

## Status

- [ ] Recon (`_start`, syscalls)
- [ ] Input path traced
- [ ] Transform described
- [ ] solve.py computes the password
- [ ] Verified in the lab
