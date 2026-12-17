#!/usr/bin/env python3
"""Lifecycle for a single locally owned OceanGrid instance."""
import argparse
import json
import secrets
import subprocess
import sys
from model import LAB, NODES, RUN, TOPO, IMAGE, render

OWNER = RUN / "owner"
PREFIX = "clab-" + LAB + "-"


def call(*cmd, timeout=30):
    p = subprocess.run(cmd, text=True, capture_output=True, timeout=timeout)
    if p.returncode:
        raise RuntimeError(f"{cmd[0]} failed ({p.returncode}): {(p.stderr or p.stdout)[-1000:]}")
    return p.stdout.strip()


def inventory(prefix=PREFIX, names=NODES, owner=OWNER):
    ids = call("docker", "ps", "-aq", "--filter", "name=^/"+prefix).split()
    if not ids:
        return {}
    if not owner.is_file():
        raise RuntimeError("lab name already in use, no ownership record")
    token = owner.read_text().strip()
    rows = {}
    fmt = '{{.Name}} {{index .Config.Labels "oceangrid.owner"}} {{.HostConfig.NetworkMode}} {{.State.Status}}'
    for line in call("docker", "inspect", "-f", fmt, *ids).splitlines():
        name, label, mode, status = line.split()
        node = name.removeprefix("/"+prefix)
        if node not in names or label != token or mode != "none":
            raise RuntimeError("foreign or non-isolated container, refusing operation")
        rows[node] = status
    return rows


def require_lab():
    if inventory() != dict.fromkeys(NODES, "running"):
        raise RuntimeError("expected eight running, owned, isolated lab nodes")


def on(n, *cmd, timeout=15):
    if n not in NODES:
        raise ValueError(n)
    return call("docker", "exec", PREFIX+n, *cmd, timeout=timeout)


def vty(n, command):
    return on(n, "vtysh", "-c", command)


def cli():
    p = argparse.ArgumentParser()
    p.add_argument("action", choices=["up", "down", "status", "restore"])
    p.add_argument("--segmented", action="store_true", help="up with tagged access and local services")
    args = p.parse_args()
    action = args.action
    if action == "status":
        print(json.dumps(inventory(), sort_keys=True))
    elif action == "up":
        if inventory():
            raise RuntimeError("lab exists, run status or down first")
        call("docker", "image", "inspect", "--format", "{{.Id}}", IMAGE)
        RUN.mkdir(exist_ok=True)
        if not OWNER.exists():
            OWNER.write_text(secrets.token_hex(12))
        render(OWNER.read_text().strip(), args.segmented)
        try:
            call("containerlab", "deploy", "-t", str(TOPO), "--skip-post-deploy", timeout=180)
            require_lab()
        except BaseException:
            if inventory():
                call("containerlab", "destroy", "-t", str(TOPO), timeout=120)
            raise
        print("Eight OceanGrid nodes running with network mode none")
    elif action == "down":
        if inventory():
            call("containerlab", "destroy", "-t", str(TOPO), timeout=120)
            if inventory():
                raise RuntimeError("incomplete teardown")
        print("OceanGrid nodes stopped")
    elif action == "restore":
        require_lab()
        on("ship-edge", "ip", "link", "set", "eth2", "up")


if __name__ == "__main__":
    try:
        cli()
    except (RuntimeError, subprocess.TimeoutExpired) as exc:
        sys.exit(str(exc))
