---
name: reverse-engineering
description: Reverse-engineering playbook for crackmes, validation logic, and binaries whose behavior must be explained. Covers static analysis with radare2/rizin and Ghidra, dynamic tracing with gdb (pwndbg) and ltrace/strace in the lab container, the crackme solve method, and when to use the REA tool for shipped apps. Use for "reverse this", "crackme", "how does the check work", or finding the input that passes.
---

# Reverse engineering

Goal: explain how the program decides, then produce the input or the solver. A crackme is solved by understanding the check, not by patching it (unless the challenge says patching is allowed).

## Static first (on the Mac)

1. Identify the target: `file`, `checksec`, `strings -n 6`, `llvm-readelf -h`.
2. List functions and imports: `r2 -A -qc 'afl; iI' ./bin`. Use `rizin` if it is installed; it's the radare2 fork.
3. Find the entry path: `main` (or the `_start` → `__libc_start_main` argument). Read the functions main calls.
4. Look for the check: `strcmp`, `strncmp`, `memcmp`, `scanf`/`fgets` followed by comparisons, loops over input with `xor`, `add`, or a lookup table, and branches on success or failure strings.
5. Open it in Ghidra for decompiled pseudocode when the disassembly is long. The Ghidra launcher is `~/.local/bin/ghidra`. For batch analysis, use `analyzeHeadless` with JDK 21 (`/Library/Java/JavaVirtualMachines/jdk-21-macports.jdk`).

## Dynamic second (in the container)

- Run the binary under `ltrace -i ./bin` and `strace -f ./bin` to see the calls and their arguments.
- In gdb with pwndbg: `break` at the compare function, `x/s $rdi` (or `$esi`) to read both operands, `finish` to see the return value.
- Watch for anti-debugging: `ptrace(PTRACE_TRACEME)`, timing checks, and a check on `/proc/self/status`. Bypass by reading the code path, not by blindly patching.

## Crackme method

1. Write the success and failure paths down from the program's output strings.
2. Describe the transform in one line (for example "each character is XORed with its index, then compared with a table").
3. Reproduce the transform in Python. Run it on a known input and compare with the program's internal values. Confirm with gdb at the compare site.
4. Invert the transform, or brute-force a small keyspace, to produce the accepted input.
5. Check the answer by running the original binary in the container.

## Output expected for notes

- The validation logic in plain language, with function names or addresses.
- Each step of the solver as code, with comments.
- Whether the input was derived or brute-forced, and why.

## REA for shipped software

For native binaries, Electron or JavaScript apps, Android apps, and browser behavior, the REA tool is available (npm `rea-agents` 7.0.0, MCP server `rea`, set up with `npx rea-agents@latest setup`). It records observed behavior with evidence IDs. Use it when the question is "how does this shipped app behave", not for ordinary CTF crackmes. The global `reverse-engineer-anything` skill covers it.

## Patching

Only patch a copy in the challenge folder, never the course original. Record the byte offsets changed. Keep `solve.py` as the reproducible path, not the patched binary.

## Foreign architectures

If a binary is ARM, MIPS, or another non-x86 architecture, qemu is not installed on the Mac. Run it in the container (install qemu-user there if needed) or use radare2 for static work.
