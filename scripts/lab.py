#!/usr/bin/env python3
"""Helper for the CTF lab workflow: tools on the Mac, targets on the Docker host.

Commands:
  status                    check each target in lab/targets.json (TCP connect + HTTP)
  tunnel [name ...]         open SSH port forwards for targets (default: all with a port)
  untunnel                  close SSH port forwards opened by this script
  pull <dir> <remote-path>  copy a folder from the Docker host into <dir> (e.g. evidence)
  push <dir> <remote-path>  copy a local folder to the Docker host
  report <category> <name> create reports/<category>-<name>.md from the template

Uses only the standard library and the system ssh/scp.
"""
import argparse
import json
import os
import shlex
import socket
import subprocess
import sys
import urllib.error
import urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TARGETS = os.path.join(ROOT, "lab", "targets.json")
REPORTS = os.path.join(ROOT, "reports")
PIDFILE_DIR = os.path.join(ROOT, "lab", ".tunnels")


def load_targets():
    with open(TARGETS) as f:
        return json.load(f)


def usable(t):
    return t.get("url", "TBD") != "TBD" and t.get("port", 0) > 0


def check_tcp(host, port, timeout=3):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def check_http(url, timeout=5):
    try:
        req = urllib.request.Request(url, method="GET")
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:
        return None


def cmd_status(_args):
    cfg = load_targets()
    for t in cfg["targets"]:
        if not usable(t):
            print(f"{t['name']:<14} not configured (edit lab/targets.json)")
            continue
        host = cfg["host_lan_ip"] if t["host"] == "dockerhost" else "127.0.0.1"
        if t["access"] == "tunnel":
            host = "127.0.0.1"
            port = t["tunnel_local_port"]
        else:
            port = t["port"]
        tcp = check_tcp(host, port)
        http = check_http(t["url"]) if t["kind"] != "service" and tcp else None
        state = "UP" if tcp else "DOWN"
        extra = f" http={http}" if http is not None else ""
        print(f"{t['name']:<14} {state:<5} {t['url']}{extra}")


def tunnel_pidfile(name):
    return os.path.join(PIDFILE_DIR, f"{name}.pid")


def cmd_tunnel(args):
    cfg = load_targets()
    os.makedirs(PIDFILE_DIR, exist_ok=True)
    wanted = set(args.names)
    for t in cfg["targets"]:
        if wanted and t["name"] not in wanted:
            continue
        if not usable(t) or t["host"] != "dockerhost":
            continue
        if t["kind"] == "service" and not wanted:
            continue
        local = t["tunnel_local_port"]
        remote = t["port"]
        target_addr = t.get("remote_addr", "localhost")
        spec = f"{local}:{target_addr}:{remote}"
        cmd = ["ssh", "-f", "-N", "-o", "ExitOnForwardFailure=yes", "-L", spec, cfg["ssh_alias"]]
        r = subprocess.run(cmd)
        if r.returncode == 0:
            print(f"tunnel {t['name']}: http://127.0.0.1:{local} -> {target_addr}:{remote} (via dockerhost)")
        else:
            print(f"tunnel {t['name']} failed (is the port already in use?)", file=sys.stderr)


def cmd_untunnel(_args):
    cfg = load_targets()
    for t in cfg["targets"]:
        local = t.get("tunnel_local_port", 0)
        if not local:
            continue
        r = subprocess.run(["pgrep", "-f", f"ssh .*-L {local}:"], capture_output=True, text=True)
        for pid in r.stdout.split():
            subprocess.run(["kill", pid])
            print(f"closed tunnel on port {local} (pid {pid})")


def cmd_pull(args):
    os.makedirs(args.local, exist_ok=True)
    cfg = load_targets()
    # Remote is Windows: stream a tar archive over ssh, unpack locally.
    remote = f'tar -cf - -C "{args.remote_dir}" .'
    p1 = subprocess.Popen(["ssh", cfg["ssh_alias"], remote], stdout=subprocess.PIPE)
    p2 = subprocess.run(["tar", "-xf", "-", "-C", args.local], stdin=p1.stdout)
    p1.stdout.close()
    p1.wait()
    if p1.returncode != 0 or p2.returncode != 0:
        print("pull failed", file=sys.stderr)
        sys.exit(1)
    print(f"pulled {args.remote_dir} -> {args.local}")


def cmd_push(args):
    cfg = load_targets()
    remote_dir = args.remote_dir
    subprocess.run(["ssh", cfg["ssh_alias"], f'if not exist "{remote_dir}" mkdir "{remote_dir}"'], check=False)
    p1 = subprocess.Popen(["tar", "-cf", "-", "-C", args.local, "."], stdout=subprocess.PIPE)
    p2 = subprocess.run(["ssh", cfg["ssh_alias"], f'tar -xf - -C "{remote_dir}"'], stdin=p1.stdout)
    p1.stdout.close()
    p1.wait()
    if p1.returncode != 0 or p2.returncode != 0:
        print("push failed", file=sys.stderr)
        sys.exit(1)
    print(f"pushed {args.local} -> dockerhost:{remote_dir}")


REPORT_TEMPLATE = """# {title}

- Category: {category}
- Target(s):
- Date:
- Tester:
- Environment: lab (Docker host / local VM)

## Summary

## Scope and method

## Findings

### 1. <title>
- Severity:
- Location:
- Impact:
- Steps to reproduce:
  1.
- Evidence: (files pulled into `{category}/{name}/`)
- Remediation:

## Flag / proof

## Appendix
"""


def cmd_report(args):
    os.makedirs(REPORTS, exist_ok=True)
    path = os.path.join(REPORTS, f"{args.category}-{args.name}.md")
    if os.path.exists(path):
        print(f"already exists: {path}", file=sys.stderr)
        sys.exit(1)
    title = args.name.replace("-", " ").title()
    with open(path, "w") as f:
        f.write(REPORT_TEMPLATE.format(title=title, category=args.category, name=args.name))
    print(path)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("status").set_defaults(fn=cmd_status)

    t = sub.add_parser("tunnel")
    t.add_argument("names", nargs="*")
    t.set_defaults(fn=cmd_tunnel)

    sub.add_parser("untunnel").set_defaults(fn=cmd_untunnel)

    pl = sub.add_parser("pull")
    pl.add_argument("local")
    pl.add_argument("remote_dir")
    pl.set_defaults(fn=cmd_pull)

    ps = sub.add_parser("push")
    ps.add_argument("local")
    ps.add_argument("remote_dir")
    ps.set_defaults(fn=cmd_push)

    r = sub.add_parser("report")
    r.add_argument("category")
    r.add_argument("name")
    r.set_defaults(fn=cmd_report)

    args = p.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
