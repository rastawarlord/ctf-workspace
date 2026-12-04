# Decisions

A log of why choices were made. Add an entry when a rule, layout, or tool choice changes. Don't rewrite old entries; add a new one that supersedes them.

Format: date, decision, reason, and what it replaces (if anything). Entries below without a known date were recorded from the existing CLAUDE.md on 2026-12-03; the original decision dates were not kept.

## Earlier decisions (recorded 2026-12-03)

## Single CTF workspace for CTF, RE, pwn, and malware

- **Decision:** one git repo at `~/Documents/CTF` covers CTF, reverse engineering, pwn, and malware triage.
- **Why:** one tracker (`progress.md`), one set of rules, and one set of skills. The user practises daily and plays weekend CTFs.

## Challenge folders grouped by category (`pwn/`, `rev/`, ...)

- **Decision:** `pwn/<name>/` and `rev/<name>/`, each with `notes.md` and `solve.py`. Created with `scripts/new-challenge.sh`.
- **Why:** matches how the tracker lists challenges. The briefing's `challenges/<category>/` layout was considered and not adopted, so existing folders are not moved.

## Malware samples gitignored, triage static only

- **Decision:** samples live in `malware/<name>/samples/` (read-only, gitignored). `scripts/new-sample.sh` hashes and triages them without executing them.
- **Why:** samples must never be run on the Mac or the Windows host.

## Linux challenge binaries run in the `ctf-lab` container on dockerhost

- **Decision:** ELF challenges run in the `ctf-lab` container on dockerhost. Docker never runs on the Mac.
- **Why:** macOS can't run ELF binaries, and no qemu is available on the Mac. Docker is kept on the Windows host by policy.

## MacPorts, not Homebrew

- **Decision:** system packages come from MacPorts (`/opt/local/bin/port`). Homebrew is not used.
- **Why:** the user's global rule.

## 2026-12-03: Briefing reviewed; skeleton items added

- **Decision:** added `docs/decisions.md`, `prompts/`, `inputs/`, `outputs/`, the `writeup` and `deobfuscate-script` skills, the `writeup-reviewer` agent, and the `new-challenge` command. Existing layout is kept.
- **Why:** the briefing asks for the shared skeleton. Missing pieces were added and nothing was moved or deleted.
- **Decision:** everything dynamic runs in a container on dockerhost. Malware detonation uses `ctf-sandbox` with `--network none`. Challenge binaries stay in `ctf-lab`.
- **Why:** the user wants everything in containers.
- **Kept:** the HackerOneCreds path in `CLAUDE.md`. The user said the credential reference is fine.
- **Kept:** the briefing PDF is local and gitignored.
- **Decision 2026-12-03:** Metasploitable2 is the only VM. It stays as a lab target on dockerhost. No analysis VM exists or will be added.
- **Done 2026-12-03:** `ctf-sandbox:local` built on dockerhost from `binexp-lab:latest` (Ubuntu 22.04). The Debian base was blocked by the credential helper over SSH. Harmless isolation test passed (uid 10001, no network, read-only root). Dockerhost moved to 192.168.86.50.

## 2026-12-03: SI Notify app and server

The app is `~/Documents/SI Notify` and the server is `~/Documents/si-notify-server`. The name is final. The names are tool-neutral so any AI assistant, agent or script can send notifications. The done-task push rule uses `~/Documents/si-notify-server/scripts/notify.sh`.

## 2026-12-03: REA moved from the local clone to the npm release

- **Decision:** the user-wide `rea` MCP server is now managed by `rea setup` and runs `rea-agents` 7.0.0 from the npm cache, with Ghidra 12.2 (`~/tools/ghidra_12.2_PUBLIC`) and JDK 25. It replaces the 6.9.0 registration that ran from `courses/rea`.
- **Why:** the user asked for `npx rea-agents@latest setup`. MacPorts Ghidra 12.1.4 is below REA's 12.2 minimum.
- **Note:** deleting `~/.npm/_npx` or force-cleaning the npm cache breaks the server until setup is rerun. The previous config and skill are in `~/tools/rea-backup-20261203/`.
