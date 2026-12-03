---
name: ctf-workflow
description: Start here for any CTF challenge, reverse-engineering, or pwn task in this workspace. Covers category triage, where each step runs (Mac vs dockerhost), the solve loop, notes and solve.py layout, progress tracking, and the commit rules. Use when the user says "solve challenge", "new challenge", "analyze binary", "extract flag", "pwn", "reverse this", or "weekend CTF".
---

# CTF workflow

This workspace is for learning CTF, reverse engineering, and pwn, with weekend CTF play. The user solves first and asks for help when stuck. Your job: move them forward with evidence, not give away solutions.

## 1. Triage (on the Mac)

Start with facts, not guesses:

```
file <bin>
checksec --file=<bin>            # or the checksec in /opt/local/bin
strings -n 6 <bin> | head -100
r2 -A -qc 'afl' <bin>            # function list (radare2)
nm -C <bin> 2>/dev/null | head   # only if not stripped
```

Record what you saw in `notes.md`: arch (i386, x86-64), mitigations (canary, NX, PIE, RELRO), libc, and interesting strings or imports. Separate facts from assumptions.

Category routing:
- **pwn** (memory corruption, ROP, GOT, format string): the `pwn-exploitation` skill.
- **rev** (crackmes, validation logic, obfuscation): the `reverse-engineering` skill.
- **malware** (any sample): the `malware-analysis` skill. Static only on the Mac.
- **web, crypto, forensics, misc, stego, osint**: no dedicated skill yet. Use the same loop, and add a skill when a category gets real use.
- **Attack-defense** competitions: the `attack-defense` skill.

## 2. Where to run

- Static work (file, strings, Ghidra, r2, pwntools scripting) runs on the Mac.
- Anything that executes a Linux ELF runs in the `ctf-lab` container on dockerhost. Use the `ctf-lab` MCP tools (`run_in_lab`) or the `dockerhost-lab` skill.
- Malware is never executed on the Mac or the Windows host. Detonate only in the no-network `ctf-sandbox` container on dockerhost (see `malware-analysis`).

## 3. Solve loop

1. Triage (above).
2. Map the input path: where user data enters, and where it's copied, compared, or used as an address.
3. Form a hypothesis and test it locally. Change one thing at a time.
4. Write `solve.py` as a self-contained pwntools or Python script. Run it locally first.
5. If a run fails, don't retry the same input. Change the hypothesis, and write down what you tried.
6. When it works, write the final `notes.md` and update `progress.md`.

## 4. Challenge folder layout

```
pwn/<name>/ or rev/<name>/ or <category>/<name>/
    notes.md     what it does, the bug or logic, the primitive, the solve, status checklist
    solve.py     runnable with ~/.venvs/re-pwn/bin/python solve.py
```

Create one with `scripts/new-challenge.sh <category> <name>`. The notes template has these sections: Source, Type, Recon, Thought process, Attempts (table), Solution, Status checklist.

Keep the course binary out of the folder. Note its source path instead (for example `courses/pwntools-tutorial/walkthrough/<name>`). If a run needs the binary, the `ctf-lab` `run_in_lab` tool copies the folder to dockerhost for the run. The binary itself is gitignored.

## 5. Flags

Look for the competition's format first. Common ones: `flag{...}`, `CTF{...}`, `picoCTF{...}`. Search output with a regex for that format before reading the whole dump.

## 6. Commit rules

- Commit `notes.md`, `solve.py`, `progress.md`, and scripts. These are ours.
- Never commit `courses/`, `library/`, binaries, samples, or `.venv/`. The `.gitignore` covers them, but check `git status` before each commit.
- Never push to GitHub without an explicit ask. Public repos get solves and setup only.

## 7. Asking for help

Ask when you've tried at least two different hypotheses and recorded them. Give the user the minimum: the binary, the observed behavior, and the question. Don't ask for a sudo password, and don't ask them to paste credentials.
