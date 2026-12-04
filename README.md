# CTF workspace

Notes, solves, and tooling for CTF challenges, reverse engineering, pwn, and malware analysis. Start with `CLAUDE.md` for the layout and rules, and with `progress.md` for what's solved.

## Quick start

```
scripts/new-challenge.sh pwn <name>      # new pwn challenge folder with notes.md and solve.py
scripts/new-challenge.sh rev <name>      # new reverse-engineering folder
scripts/new-sample.sh <name> <file>      # static triage for a malware sample (never executes it)
scripts/lab.py status                    # check lab targets
scripts/install-tools.sh                 # run in a plain terminal; installs root-level tools
```

For questions about shipped software, ask Claude Code to use REA (MCP server `rea`). See the `reverse-engineering` skill.

Linux challenge binaries run in the `ctf-lab` container on dockerhost. See the `dockerhost-lab` skill.

## License

Our own notes, scripts, and solves are released under CC0 1.0. The material in `courses/` and `library/` belongs to its authors and is not part of this repo.
