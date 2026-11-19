#!/usr/bin/env python3
"""ctf-lab: MCP server (stdio, stdlib only) for the CTF workspace lab.

Tools:
  lab_status                  scripts/lab.py status (targets from lab/targets.json)
  host_containers             docker ps -a on dockerhost
  new_challenge               scripts/new-challenge.sh <category> <name>
  run_in_lab                  copy a challenge folder to dockerhost and run a command
                              in the ctf-lab container with that folder mounted at /work

Commands never travel through cmd.exe quoting: PowerShell goes as -EncodedCommand, and
the challenge command goes as base64 inside the container.
Environment overrides: CTF_LAB_HOST (default dockerhost), CTF_LAB_IMAGE (default ctf-lab:latest).
"""
import base64
import json
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
HOST = os.environ.get("CTF_LAB_HOST", "dockerhost")
IMAGE = os.environ.get("CTF_LAB_IMAGE", "ctf-lab:latest")
WORK_WIN = r"C:\ctf-lab\work"
WORK_SSH = "C:/ctf-lab/work"
CATEGORIES = ["pwn", "rev", "web", "crypto", "forensics", "misc", "stego", "osint"]
NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
MAX_OUT = 20000
PROTOCOL_VERSION = "2024-11-05"


def log(msg):
    print(msg, file=sys.stderr, flush=True)


def ps_encoded(script):
    return base64.b64encode(script.encode("utf-16-le")).decode("ascii")


def run(cmd, timeout=120):
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    out = (p.stdout or "") + (p.stderr or "")
    return p.returncode, out[-MAX_OUT:]


def ssh_ps(script, timeout=120):
    remote = "powershell -NoProfile -EncodedCommand " + ps_encoded(script)
    return run(["ssh", "-o", "ConnectTimeout=10", HOST, remote], timeout)


def find_challenge(name):
    if not NAME_RE.match(name):
        raise ValueError("invalid challenge name: %r" % name)
    for cat in CATEGORIES:
        path = os.path.join(ROOT, cat, name)
        if os.path.isdir(path):
            return path
    raise ValueError("no challenge folder named %r under %s" % (name, ", ".join(CATEGORIES)))


def tool_lab_status(_args):
    rc, out = run(["python3", os.path.join(ROOT, "scripts", "lab.py"), "status"], timeout=60)
    return out or "(no output, exit %d)" % rc


def tool_host_containers(_args):
    rc, out = ssh_ps('docker ps -a --format "{{.Names}} | {{.Image}} | {{.Status}}"')
    return out or "(no output, exit %d)" % rc


def tool_new_challenge(args):
    category = args["category"]
    name = args["name"]
    if category not in CATEGORIES:
        raise ValueError("category must be one of: " + ", ".join(CATEGORIES))
    if not NAME_RE.match(name):
        raise ValueError("invalid challenge name: %r" % name)
    rc, out = run(["bash", os.path.join(ROOT, "scripts", "new-challenge.sh"), category, name])
    if rc != 0:
        raise RuntimeError(out.strip())
    return out.strip()


def tool_run_in_lab(args):
    name = args["challenge"]
    command = args["command"]
    timeout_s = int(args.get("timeout", 60))
    if not 1 <= timeout_s <= 300:
        raise ValueError("timeout must be between 1 and 300 seconds")
    if len(command) > 2000:
        raise ValueError("command too long (max 2000 characters)")
    folder = find_challenge(name)

    # 1. Create the work folder on the host.
    rc, out = ssh_ps("New-Item -ItemType Directory -Force -Path '%s\\%s' | Out-Null" % (WORK_WIN, name))
    if rc != 0:
        raise RuntimeError("could not create work folder on %s: %s" % (HOST, out.strip()))

    # 2. Copy the challenge folder contents (binary, inputs). notes.md and solve.py go too,
    #    so the run matches the local copy.
    rc, out = run(["scp", "-q", "-r", os.path.join(folder, "."), "%s:%s/%s/" % (HOST, WORK_SSH, name)], timeout=120)
    if rc != 0:
        raise RuntimeError("scp failed: " + out.strip())

    # 3. Run inside the container. The command is base64 so nothing in it needs quoting.
    b64 = base64.b64encode(command.encode()).decode("ascii")
    inner = 'cd /work && echo %s | base64 -d | timeout %d bash' % (b64, timeout_s)
    docker = 'docker run --rm -v %s\\%s:/work %s bash -lc "%s"' % (WORK_WIN, name, IMAGE, inner)
    rc, out = ssh_ps(docker, timeout=timeout_s + 60)
    return "exit %d\n%s" % (rc, out)


TOOLS = {
    "lab_status": {
        "fn": tool_lab_status,
        "description": "Check each lab target in lab/targets.json (TCP and HTTP reachability).",
        "schema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    "host_containers": {
        "fn": tool_host_containers,
        "description": "List all containers on dockerhost with name, image and status. Read-only.",
        "schema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    "new_challenge": {
        "fn": tool_new_challenge,
        "description": "Create <category>/<name>/ with a notes.md template and a pwntools solve.py.",
        "schema": {
            "type": "object",
            "properties": {
                "category": {"type": "string", "enum": CATEGORIES},
                "name": {"type": "string"},
            },
            "required": ["category", "name"],
            "additionalProperties": False,
        },
    },
    "run_in_lab": {
        "fn": tool_run_in_lab,
        "description": (
            "Copy a challenge folder to dockerhost and run a shell command inside the ctf-lab "
            "container with the folder at /work (working directory). Use for running and "
            "debugging Linux ELF binaries. Do not use for malware."
        ),
        "schema": {
            "type": "object",
            "properties": {
                "challenge": {"type": "string", "description": "Folder name under pwn/, rev/, etc."},
                "command": {"type": "string", "description": "Shell command, e.g. './challenge < payload.bin'"},
                "timeout": {"type": "integer", "description": "Seconds, 1 to 300. Default 60."},
            },
            "required": ["challenge", "command"],
            "additionalProperties": False,
        },
    },
}


def handle(msg):
    method = msg.get("method")
    if method == "initialize":
        return {
            "protocolVersion": msg.get("params", {}).get("protocolVersion", PROTOCOL_VERSION),
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "ctf-lab", "version": "1.0.0"},
        }
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": [
            {"name": n, "description": t["description"], "inputSchema": t["schema"]}
            for n, t in TOOLS.items()
        ]}
    if method == "tools/call":
        params = msg.get("params", {})
        name = params.get("name")
        if name not in TOOLS:
            raise ValueError("unknown tool: %s" % name)
        try:
            text = TOOLS[name]["fn"](params.get("arguments", {}) or {})
            return {"content": [{"type": "text", "text": text}], "isError": False}
        except Exception as e:  # tool errors go back to the model, not the protocol
            return {"content": [{"type": "text", "text": "error: %s" % e}], "isError": True}
    raise KeyError(method)


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            log("bad json: %r" % line[:200])
            continue
        msg_id = msg.get("id")
        if msg_id is None:  # notification (e.g. notifications/initialized): no reply
            continue
        try:
            result = handle(msg)
            resp = {"jsonrpc": "2.0", "id": msg_id, "result": result}
        except KeyError:
            resp = {"jsonrpc": "2.0", "id": msg_id,
                    "error": {"code": -32601, "message": "method not found: %s" % msg.get("method")}}
        except Exception as e:
            resp = {"jsonrpc": "2.0", "id": msg_id, "error": {"code": -32603, "message": str(e)}}
        sys.stdout.write(json.dumps(resp) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
