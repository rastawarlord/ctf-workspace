---
name: dockerhost-lab
description: Operating the dockerhost lab from the Mac. SSH access to the Windows 11 Docker host, safe quoting with encoded PowerShell, the container inventory to keep, the ctf-lab image for challenge runs, lab web targets, the Metasploitable2 VM, and the known Docker pull issue. Use for any Docker command, container run, lab target check, or request to run something "on the lab" or "on dockerhost".
---

# dockerhost lab

## Host

- Windows 11 PC with GPUs. LAN address `192.168.86.49` (DHCP, so it can change; check `~/.ssh/config` and `lab/targets.json`).
- SSH alias `dockerhost`, user `rasta` (a local administrator). Key: `~/.ssh/id_ed25519_docker_new`. Key login only.
- Default remote shell is `cmd.exe`. Linux commands (`exec`, `[`, `sleep`) fail. Use PowerShell.
- Docker Desktop (Linux engine, v29). Ollama at `http://192.168.86.49:11434` (LAN only; prefer `ssh -L 11434:localhost:11434 dockerhost` from other projects).

## Quoting rule

Nested quotes break over SSH. Always send PowerShell as an encoded command:

```bash
enc=$(iconv -f UTF-8 -t UTF-16LE script.ps1 | base64 | tr -d '\n')
ssh dockerhost "powershell -NoProfile -EncodedCommand $enc"
```

Write the PowerShell into a local file first. Don't inline it. For file copies use the scp form `dockerhost:/C:/ctf-lab/...`.

## Containers to keep

| Container | Image | Purpose | Rule |
|---|---|---|---|
| `thezoo` | `thezoo:local` | theZoo malware samples, isolated | Never remove. Keep network `none`, no mounts. |
| `ollama` | `ollama/ollama` | local LLM endpoint | Keep. |
| `labs-juice-shop-1` | `bkimminich/juice-shop` | web target, port 3100 | Keep. |
| `labs-dvwa-1` | `vulnerables/web-dvwa` | web target, port 8081 | Keep. |
| `bloodhound-*` | `specterops/bloodhound` stack | AD graph lab | Keep. |
| `litellm-*`, `grafana` | LiteLLM stack | LLM proxy and metrics | Keep. |

Volume `claude-memory` holds an MCP memory server script. Nothing mounts it. Keep it.

Stopped `rea-linux-lab` (remnux image, exited) is not part of the workflow. Ask before removing it.

## The ctf-lab image

`lab/docker/Dockerfile` is the challenge runner. It's Ubuntu 22.04 with i386 multilib, gdb with pwndbg, pwntools, ropper, ROPgadget, socat, patchelf, and nasm. Build it on dockerhost, not on the Mac.

Layout on the host:
```
C:\ctf-lab\docker\Dockerfile     build context
C:\ctf-lab\work\<challenge>\     per-challenge working copies (copied in by run_in_lab)
```

Run a challenge in the container (work folder mounted, no host mounts beyond it):
```
docker run --rm -v C:\ctf-lab\work\<challenge>:/work ctf-lab:latest bash -lc "<command>"
```

Use the `ctf-lab` MCP server's `run_in_lab` tool for this. It base64-encodes the command so no quoting leaks through.

## Known Docker issue

`docker pull` over SSH can fail with "A specified logon session does not exist" (the credential helper). Workarounds, in order:
1. Use an image already on the host (`binexp-lab:latest`, `thezoo:local`).
2. Use a clean config: set `DOCKER_CONFIG` to a folder with `config.json` containing `{}`, and set `DOCKER_BUILDKIT=0` for builds.
3. If neither works, ask the user to run the pull in a local session on the host.

## Exploitable environments we own

The full list is in `lab/targets.json` under `exploitable_environments`. The user owns all of them and has root or administrator access on each (container root, VM root, or Windows administrator on the host). They are in scope for exploitation, privilege escalation and malware-analysis practice. Stay within this list: anything else needs explicit authorization. Each entry in the list records its privilege level.

Environments:

- `binexp-lab:latest`: binary-exploitation practice image (Ubuntu 22.04, gdb 12.1). Run challenge binaries here.
- `ctf-lab:latest`: challenge runner built from `lab/docker/Dockerfile` on top of `binexp-lab`. The `run_in_lab` tool uses it.
- `juice-shop`, `dvwa`, `metasploitable2`: vulnerable web apps and VM (listed under the web targets below).
- `thezoo`: malware sample container. Not an exploit target.

## Lab web targets

From `lab/targets.json` `targets` (checked by `scripts/lab.py status`):
- Juice Shop: http://192.168.86.49:3100
- DVWA: http://192.168.86.49:8081
- Metasploitable2 (VM): http://192.168.56.101 via tunnel `lab.py tunnel metasploitable2` (local port 18056)

Use them only for labs you own or practice environments.

## Metasploitable2 VM

- VirtualBox VM `Metasploitable2` on the host, host-only adapter at `192.168.56.1`.
- Snapshot `baseline`. Roll back with: `VBoxManage controlvm Metasploitable2 poweroff`, then `VBoxManage snapshot Metasploitable2 restore baseline`, then `VBoxManage startvm Metasploitable2 --type headless`.
- Run VBoxManage through `cmd /c` on the host: `C:\Program Files\Oracle\VirtualBox\VBoxManage.exe`.
- Check the VM IP after each restore. It's DHCP.
- Known default logins. Never expose this VM beyond the host-only network.

## Quick checks

```
ssh dockerhost "powershell -NoProfile -Command docker ps"     # simple one-liners only
python3 scripts/lab.py status                                  # target reachability
```

Prefer the encoded form for anything beyond a trivial command.
