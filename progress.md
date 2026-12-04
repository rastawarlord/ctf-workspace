# Progress

Track: pwntools-tutorial walkthroughs first, then local crackmes, then pwn.college and ROP Emporium. Update the status after each solve or attempt.

| # | Challenge | Category | Source | Type | Status | Notes |
|---|-----------|----------|--------|------|--------|-------|
| 1 | buffer-overflow-basic | pwn | courses/pwntools-tutorial | i386 ELF, no canary, NX off, PIE off | solved | offset 44, jmp esp at 0x8048420, shellcode. `pwn/buffer-overflow-basic/` |
| 2 | elf-symbols-got-overwrite | pwn | courses/pwntools-tutorial | i386 ELF, canary, NX on, PIE on | in progress | recon done. Next: parse leak, compute base, pick GOT entry. `pwn/elf-symbols-got-overwrite/` |
| 3 | crackme | rev | courses/dont_hate_the_hacker_hate_the_code | RE | not started | |
| 4 | crackme2 | rev | courses/dont_hate_the_hacker_hate_the_code | RE | not started | |
| 5 | crackme3 | rev | courses/dont_hate_the_hacker_hate_the_code | RE | not started | |
| 6 | asm-crackme-1 | rev | ours (raw x86-64, syscalls only) | static ELF, no libc | in progress | binary in `rev/asm-crackme-1/bin/`. Runs in `ctf-lab` on dockerhost at `C:\Users\rasta\ctf-work\asm-crackme-1\asm1` (piped in over stdin, Docker Desktop refuses that bind mount). Prompts `password:`, wrong input gets `access denied`. Reference: `library/intel-asm-crib.md` |

## Daily loop (weekdays)

1. Pick the next challenge from the table.
2. Recon on the Mac: `file`, `checksec`, `strings`, `r2 -A`.
3. Run it in the `ctf-lab` container on dockerhost (ELF doesn't run on macOS).
4. Debug with pwndbg in the container. Try the solve yourself before asking for help.
5. Write `notes.md` (what it does, the bug, the primitive, the solve) and `solve.py`.
6. Update this table.

## Weekend CTF log

| Date | Event | Solved | Attempted | Review |
|------|-------|--------|-----------|--------|
