# CTF workspace (rasta)

This is the single project for CTF, reverse engineering (RE), pwn, and malware-analysis learning. The user practises daily during the week and plays weekend CTFs (Friday to Sunday). They want to solve challenges themselves first and ask for help only when stuck. Showcasing RE and pwn skill matters to them.

## Layout

Committed to git (this repo, created by us):
- `CLAUDE.md`, `README.md`, `progress.md`, `.gitignore`
- `.claude/skills/`: eight skills. Start with `ctf-workflow`.
- `.claude/agents/ctf-analyst.md`: the analysis agent. `.claude/agents/writeup-reviewer.md`: checks `solve.md` against `notes.md`, does not rewrite.
- `pwn/`, `rev/` (and other category folders as they're needed): one folder per challenge, with `notes.md` and `solve.py`. Use `scripts/new-challenge.sh <category> <name>`.
- `malware/<name>/`: static triage notes per sample. Samples are gitignored.
- `lab/`: `targets.json` (lab targets), `docker/Dockerfile` (the `ctf-lab` image), `zoo/Dockerfile` (theZoo container), `sandbox/Dockerfile` (the `ctf-sandbox` container for malware detonation).
- `docs/decisions.md`: why choices were made. Add an entry when a rule or layout changes.
- `prompts/`: reusable prompts.
- `inputs/` (never edited) and `outputs/` (regenerable, gitignored). See their README files.
- `.claude/commands/new-challenge.md`: scaffolds a challenge folder.
- `scripts/`: `lab.py`, `new-challenge.sh`, `new-sample.sh`, `install-tools.sh`.
- `mcp/ctf-lab/server.py`: MCP server for lab operations on dockerhost.

Not committed (gitignored, third-party):
- `courses/`: course and tool sources (pwntools-tutorial, dc540, hackaday-u, learning-reverse-engineering, Mastering-Assembly-Programming, Ghidra book repo, dont_hate_the_hacker, dbg-demo, rop_emporium, exploit_education, binary_exploitation_101, rea, rea-learning). Reference them by path. Never copy course binaries or solutions into challenge folders or onto GitHub.
- `library/`: 40 reference PDFs (gdb, pwndbg, x86 and x64 references, PE format, Radare2, Ghidra slides, OWASP, and HTB writeups) plus a CmapTools theme.

## Where things run

- **Mac (this machine):** static analysis, notes, pwntools scripting, Ghidra GUI, rizin and radare2, MacPorts tools. ELF challenge binaries do not run on macOS, and no qemu is available here.
- **dockerhost** (`192.168.86.50`, Windows 11, SSH alias `dockerhost`, user `rasta`): runs every Docker container, including the `ctf-lab` image that executes challenge binaries, theZoo, and the LLM endpoints. Docker never runs on the Mac. See the `dockerhost-lab` skill.
- **Malware detonation:** only in the `ctf-sandbox` container on dockerhost, with `--network none`. See the `malware-analysis` skill. Docker never runs on the Mac, and samples never run on the Mac or the Windows host.
- **Challenge binaries** run in the `ctf-lab` container on dockerhost.

## Rules

- Never store, print, or copy passwords, PINs, tokens, or private keys. Locations: `~/.ssh/keyPWNcollege`, `~/.config/secrets/`, `resources/HackerOneCreds` (Documents level). Don't read them into a session.
- Installs that need root (`sudo port install ...`) are run by the user in a plain terminal. Claude never asks for or stores the sudo password. Use `scripts/install-tools.sh`.
- Use MacPorts (`/opt/local/bin/port`) for system packages. Never Homebrew.
- Authorized use only: CTF events, practice platforms, the user's own lab, and the designated targets in `lab/targets.json`. Attack-defense work is limited to the competition's designated targets.
- Commit only files we created. Don't commit `courses/`, `library/`, `malware/*/samples/`, binaries, or `.venv`. Commit messages end with the Co-Authored-By line from the system reminder.
- Keep the `thezoo` container and the `claude-memory` Docker volume on dockerhost. Never prune them.
- Do not change a challenge's binary. Exploit offsets depend on the exact build.
- Everything dynamic runs in a container on dockerhost. Metasploitable2 is the only VM: a lab target on dockerhost. No analysis VM exists or will be added.
- Keep the `CTF-Lab-briefing.pdf` file local and out of git (gitignored).
- Log each rule or layout decision in `docs/decisions.md`.

## Done means

A task is done when all of these are true:
- The work is complete, and each claim is backed by output you actually saw (a build log, a test run, a `git status`), not an assumption.
- Any files changed are listed, and the state is clear: committed, staged, or left uncommitted on purpose.
- Anything not verified is named as such, with the reason.
- Nothing is left that Claude can do without the user. Open questions go in the final message.

If a task is blocked, it's done only when the blocker and the next action are stated clearly.

When a task has concluded, send one push to the user's iPhone as the last step, with `~/Documents/super-intelligent-push-server/scripts/notify.sh "<title>" "<one-line body>"`. Send it only when the task has concluded: never at the start, during the work, or while waiting for an answer. Lead the body with the result, for example "ctf-sandbox built and tested". The push reaches the iPhone only while the super-intelligent-push server and its tunnel are running and the phone is paired.

## Tools verified on the Mac

- `checksec`, `file`, `strings`, `objdump`, `llvm-readelf` (MacPorts name: `llvm-readelf-mp-22`), `nm`
- `radare2` (`r2`), `ghidra` (`~/.local/bin/ghidra`, MacPorts ghidra 12.1.4)
- REA: MCP server `rea` (npm `rea-agents` 7.0.0, set up with `npx rea-agents@latest setup`). It uses Ghidra 12.2 at `~/tools/ghidra_12.2_PUBLIC` with JDK 25, because 12.1.4 is below its minimum.
- `gdb` is installed as `ggdb`. `pwndbg` is at `~/.local/bin/pwndbg`.
- `~/.venvs/re-pwn/bin/python`: pwntools 4.15.1, ropper, ROPgadget
- `nmap`, `sqlmap`, `ffuf`, `gobuster`, `hydra`, `john`, `hashcat`, `binwalk`, `exiftool`, `socat`, `pwninit` (`~/.cargo/bin`), `patchelf` and `nasm` (MacPorts)
- Checked on 2026-12-03. Missing: `7z`, `yara`, `upx`, `wget`, `nikto`, `ssdeep`. `7z` is available inside the `ctf-sandbox` image. Run `scripts/install-tools.sh` as the user.

## Progress

`progress.md` is the one tracker. Update it after each solve, and log weekend events there too.
