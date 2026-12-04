# REA learning notes

> **Update 2026-12-03:** Claude Code now runs REA 7.0.0 from npm (`rea setup`), not the 6.9.0 clone. The versions and results below describe the earlier 6.9.0 setup. See `docs/decisions.md`.

Owner: rasta. Repo: `~/Downloads/rea` (branch `main`, HEAD `86cf8942d`, REA 6.9.0).
This folder is untracked. Nothing here is committed.

## Contents

| Path | What it is |
|---|---|
| `README.md` | This file: status, environment, verified results, next steps |
| `LEARNING.md` | Step-by-step walkthrough of the native workflow, with the `ls` example |
| `SKILL.md` | Source of the installed skill `~/.claude/skills/rea-site-workflows/SKILL.md` (matches the installed copy) |
| `AGENT.md` | Source of the installed agent `~/.claude/agents/rea-investigator.md` (matches the installed copy) |
| `CRAWL-LOG.md` | Sources read on rea.tools and GitHub, and what each was used for |
| `examples/notes-example/` | Notes Electron sample: `zip/` (download, kept) and `app/` (unpacked, not run) |

## Status

| Item | State |
|---|---|
| Ghidra in Claude Code (MCP) | **Working.** Verified 17:00 on a thin x86_64 slice: `open_binary`, `binary_overview`, `list_procedures`, `procedure_pseudo_code`, `search_strings`, `xrefs`, `resolve_containing_procedure`, `procedure_callers`. The earlier "blocked" note is out of date. |
| Skill and agent | Installed. Not yet exercised in a new session. |
| Notes example (JavaScript route) | Verified via CLI and MCP: 1 literal IPC channel, 1 paired handler, 0 ambiguous. |
| DownUnderCTF `ms_flag_checker` (Linux) | Solved and verified in the container: `DUCTF{ezzzpzzz_07bcda7bfe81faf43caa}`. |
| Desktop clients (Claude Desktop, Copilot CLI, VS Code) | Not configured. Each needs approval. |

## Environment

### Mac (Intel x86_64)

| Item | State |
|---|---|
| REA | `rea --version` = 6.9.0 via `~/.local/bin/rea` (symlink) |
| Claude Code MCP | Registered with `GHIDRA_INSTALL_DIR=~/tools/ghidra_12.2_PUBLIC` and `JAVA_HOME` (JDK 25 Zulu) |
| Ghidra | 12.2 at `~/tools/ghidra_12.2_PUBLIC` |
| Ghidra native decompiler | Built from source: `Ghidra/Features/Decompiler/os/mac_x86_64/decompile`. To revert, delete that file. |
| Hopper, IDA, JADX, Kuna | Not configured. Not needed so far. |

Ghidra GUI: a separate instance is open. REA runs its own headless Ghidra on ephemeral copies, so the GUI does not affect REA's analysis.

### dockerhost (Linux)

Container `rea-linux-lab` (running) from the local image `remnux/remnux-distro:latest`, Ubuntu 24.04. It has Node 24.22.3, Ghidra 12.2 Linux, JDK 25, z3, and REA 6.9.0 built from the committed source. Other containers on the host were not touched.

The container holds about 1.9 GB of build artifacts. Keep it for Linux work, or remove it with `docker rm -f rea-linux-lab`. Ask before removing.

## Verified results

### Ghidra MCP check (macOS, 17:00)

Target: thin x86_64 slice of `/usr/bin/true`, made with `lipo -thin x86_64` into the scratchpad. Ghidra reported one procedure, `entry`, whose body is `return 0`. Useful only as a connectivity test.

### Native learning target (macOS, 17:01)

Target: thin x86_64 slice of `/bin/ls` (`sha256 12f7c652…231f7f`). 220 procedures, 306 strings. The walkthrough is in `LEARNING.md`.

Evidence IDs from the session:

- `ev_101cba0f…` binary overview
- `ev_993a9129…` string search (`usage:` at `0x100004dd4`)
- `ev_3c11630a…` xref to `0x1000041f9`
- `ev_58816aa3…` containing procedure `0x1000041eb` (36 bytes, `FUN_1000041eb`)
- `ev_7dd7c6e4…` pseudocode for `0x1000041eb`: prints usage, `_exit(1)`
- `ev_527df70e…` callers of `0x1000041eb`: `0x100000978` only
- `ev_2fb3a203…` pseudocode for `0x100000978`: an option-parsing loop over `getopt_long`

Ghidra labels `0x100000978` as `entry`. This is a label Ghidra assigned to the Mach-O entry point, not a verified name. Its arguments (`argc`, `argv`) and the `getopt_long` call indicate it is `main`. That is derived, not observed.

### Caveat from the evidence

The `0x100000978` result says several terminal calls (`_exit`, `_err`, `_errx`) are treated as non-returning by Ghidra. Code reachable only through their fall-through is therefore missing from the pseudocode. To compare, re-analyze with `REA_GHIDRA_DISABLED_ANALYZERS='Non-Returning Functions - Discovered'`.

### DownUnderCTF `ms_flag_checker` (Linux container)

Target SHA-256 `dcd3bec4…51ae` (matches the case study). Ghidra on Linux: 39 procedures, 49 strings.

- Strings: `0x102004` "What is the flag? ", `0x10201c` "Incorrect!", `0x102027` "Correct!".
- Checker `0x10124d` reads 36 characters into a 6×6 grid and runs 26 mask/target checks.
  `0x101189` writes mask cells, `0x101217` sums the selected cells.
- Ghidra addresses are image-based (PIE base `0x100000`). File offset = address − `0x100000`.
- Check 0: 16 cells, target 1441.
- z3 with the alphabet and the `DUCTF{…}` format gives one solution:
  `DUCTF{ezzzpzzz_07bcda7bfe81faf43caa}`. Without the format, many solutions.
- Original run on a container copy: `Correct!` exit 0. One character changed (`z`→`y`): `Incorrect!` exit 255.

Not checked: the site's 26-mask total and the "3,205 / 63 bytes" claims apply to DX-Ball, not this case.

## Source disagreements

| Topic | rea.tools says | Repo says | Used |
|---|---|---|---|
| Ghidra version | 12.1.x (`/guides/native/`) | 12.2 | 12.2 |
| JDK | 21 or newer | 25 or newer (12.2 check) | JDK 25 |
| Install command | `npx -y rea-agents@latest function …` (`/guides/native/`) | `npx` inside a checkout picks the checkout | Local `rea` binary |
| macOS Node | `brew install node` (`/get-started/`) | Forbidden by your global rule | MacPorts or existing install |

## Next steps

1. Walk through `LEARNING.md` on the `ls` slice yourself, using your open Ghidra GUI to compare the decompile with REA's output. Do not save into the GUI project from REA.
2. Start a new Claude Code session and confirm the `rea-site-workflows` skill and `rea-investigator` agent appear.
3. Decide whether to keep the desktop-client registrations out of scope (current choice) or add them.
4. Ask the maintainers about the 12.1.x versus 12.2 mismatch on the site.
