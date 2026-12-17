"""Lab-only change rehearsal. Intentionally modify just one inbound BGP policy."""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined
import yaml

from check import expect, kernel, parallel, save, snapshot, stamp, uplink, wait_for
from model import AS, router, LAN, NODES, RID, ROOT, RUN, ZONES, peers, validate
from og import PREFIX, call, on, require_lab, vty

ROUTERS = tuple(n for n in NODES if not n.endswith("-pc"))
TARGET = "ship-edge"
TEMPLATE = Environment(loader=FileSystemLoader(ROOT/"automation"),
                       undefined=StrictUndefined, autoescape=False).get_template("preference.j2")


def devices(segmented=False):
    validate()
    devices = {}
    for n in NODES:
        ports = {p.name: p.cidr for p, _ in peers(n)}
        if segmented and n.endswith(("-lan", "-pc")):
            base = ports.pop("eth1")
            ports.update({f"eth1.{v}": base.replace(".50.", f".{v}.") for v in ZONES})
        devices[n] = {"target": PREFIX+n, "router_id": RID[n] if n in ROUTERS else None,
                      "ports": ports, "asn": AS.get(n),
                      "role": "provider" if n.startswith("wan-") else n.split("-")[1]}
    return devices


def planned(segmented):
    nodes = devices(segmented)
    return {"routers": {"vars": {"ansible_connection": "local"},
                        "hosts": {n: nodes[n] for n in ROUTERS}}}


def generate(segmented):
    # Keep generated plans separate from active bind mounts.
    target = RUN/"plans"/("segmented" if segmented else "lite")
    target.mkdir(parents=True, exist_ok=True)
    (target/"devices.json").write_text(json.dumps(devices(segmented), indent=2)+"\n")
    (target/"routers.yml").write_text(yaml.safe_dump(planned(segmented)))
    for n in ROUTERS:
        (target/(n+".conf")).write_text(router(n, segmented))
    return target


def preflight(segmented):
    path = RUN / "routers.yml"
    path.write_text(yaml.safe_dump(planned(segmented)))
    playbook = shutil.which("ansible-playbook") or str(
        Path.home()/".venvs/oceangrid/bin/ansible-playbook")
    result = subprocess.run([playbook, "-i", str(path), str(ROOT/"automation/preflight.yml")],
                            timeout=120, text=True, capture_output=True,
                            env=dict(os.environ, ANSIBLE_NOCOLOR="1", LC_ALL="C.UTF-8"))
    recap = [line.strip() for line in result.stdout.splitlines()
             if re.match(r"^(ship-|hq-|wan-).*: ok=", line)]
    expect(result.returncode == 0 and len(recap) == len(ROUTERS),
           "Ansible failed. Run ansible-playbook -i .run/routers.yml automation/preflight.yml")
    return recap


def running(n):
    raw = vty(n, "show running-config")
    start = raw.index("frr version ")
    cfg = raw[start:].strip()+"\n"
    expect("hostname "+n+"\n" in cfg and cfg.endswith("end\n"), f"unexpected running config on {n}")
    expect(not re.search(r"(?im)\b(password|secret|key-string|auth-key)\b", cfg),
           "will not back up credentials")
    return cfg


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def preference(cfg):
    matches = re.findall(r"(?m)^route-map FROM-wan-a permit 10\n match ip address prefix-list HQ\n"
                         r" set local-preference (\d+)\nexit$", cfg)
    expect(len(matches) == 1, "unexpected inbound policy, refusing change")
    return int(matches[0])


def apply(value):
    expect(value in (80, 200), "value outside rehearsal bounds")
    lines = TEMPLATE.render(preference=value).splitlines()
    args = [x for line in ["configure terminal", *lines, "end"] for x in ["-c", line]]
    on(TARGET, "vtysh", *args)
    peer = uplink("ship", "wan-a")[1].ip
    vty(TARGET, f"clear bgp ipv4 unicast {peer} soft in")


def validate_drift(original, changed):
    expected = original.replace(TEMPLATE.render(preference=200), TEMPLATE.render(preference=80))
    expect(preference(changed) == 80 and changed == expected and changed != original,
           "unexpected config delta")
    path = kernel(TARGET, LAN["hq"])
    expect(path.get("gateway") == uplink("ship", "wan-b")[1].ip, "standby not selected")
    return path


def lab_profile():
    require_lab()
    profile = call("docker", "inspect", "-f", '{{index .Config.Labels "oceangrid.profile"}}',
                   PREFIX+TARGET)
    expect(profile in ("lite", "segmented"), "unknown topology")
    return profile


def checksums(configs):
    expect(set(configs) == set(ROUTERS), "incomplete router set")
    return {n: digest(configs[n]) for n in ROUTERS}


def backup_live(profile):
    configs = parallel(ROUTERS, running)
    key = stamp().replace(":", "-")
    folder = RUN/"backups"/key
    folder.mkdir(parents=True, exist_ok=False, mode=0o700)
    for n, cfg in configs.items():
        (folder/(n+".conf")).write_text(cfg)
    manifest = {"profile": profile, "sha256": checksums(configs)}
    (folder/"manifest.json").write_text(json.dumps(manifest, indent=2)+"\n")
    return key


def load_backup(key, profile):
    expect(re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d-\d\d-\d\d\.\d{3}\+00-00", key),
           "invalid backup identifier")
    folder = RUN/"backups"/key
    manifest = json.loads((folder/"manifest.json").read_text())
    expect(profile == manifest["profile"], "backup profile mismatch")
    saved = {n: (folder/(n+".conf")).read_text() for n in ROUTERS}
    expect(checksums(saved) == manifest["sha256"], "backup checksum mismatch")
    return saved


def backup_records():
    # Only verified manifests and hashes cross the API boundary.
    result = []
    for path in sorted((RUN/"backups").glob("*/manifest.json"), reverse=True):
        key = path.parent.name
        if not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d-\d\d-\d\d\.\d{3}\+00-00", key):
            continue
        try:
            profile = json.loads(path.read_text())["profile"]
            expect(profile in ("lite", "segmented"), "unknown profile")
            hashes = checksums(load_backup(key, profile))
            result.append({"id": key, "profile": profile, "verified": True, "sha256": hashes})
        except (OSError, AssertionError, KeyError, TypeError, ValueError):
            result.append({"id": key, "verified": False})
        if len(result) == 20:
            break
    return result


def comparison(saved, current):
    before, after = checksums(saved), checksums(current)
    return {n: {"backup_sha256": before[n], "running_sha256": after[n]}
            for n in ROUTERS if before[n] != after[n]}


def rehearse():
    profile = lab_profile()
    report = {"utc": stamp(), "profile": profile, "preflight": preflight(profile == "segmented")}
    report["before"] = wait_for(snapshot)["edge_fib"]
    key = backup_live(profile)
    saved = load_backup(key, profile)
    original = saved[TARGET]
    expect(preference(original) == 200, "unexpected baseline")
    report.update(backup_id=key, backup_sha256=checksums(saved))
    print("Ansible preflight passed. Six running backups saved.", flush=True)
    try:
        apply(80)
        current = parallel(ROUTERS, running)
        report["changed_devices"] = comparison(saved, current)
        expect(set(report["changed_devices"]) == {TARGET}, "unexpected configuration drift")
        changed = current[TARGET]
        report["during"] = wait_for(lambda: validate_drift(original, changed), timeout=20)
        report["drift"] = {"node": TARGET, "map": "FROM-wan-a", "before": preference(original),
                           "during": preference(changed), "sha256": digest(changed)}
        print("Detected preference drift and observed the ship switch to B", flush=True)
    finally:
        apply(preference(original))
    report["after"] = wait_for(snapshot)["edge_fib"]
    final = parallel(ROUTERS, running)
    report["remaining_drift"] = comparison(saved, final)
    expect(not report["remaining_drift"], "one or more running configs differ after rollback")
    report["restored_sha256"] = checksums(final)
    report["completed_utc"] = stamp()
    save("change", report)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command")
    commands.add_parser("generate").add_argument("--segmented", action="store_true")
    commands.add_parser("backup")
    commands.add_parser("compare").add_argument("backup_id")
    commands.add_parser("rehearse")
    args = parser.parse_args()
    if args.command == "generate":
        print(generate(args.segmented).relative_to(ROOT))
    elif args.command == "backup":
        print(backup_live(lab_profile()))
    elif args.command == "compare":
        saved = load_backup(args.backup_id, lab_profile())
        delta = comparison(saved, parallel(ROUTERS, running))
        print(json.dumps({"changed_devices": delta}, indent=2))
        raise SystemExit(1 if delta else 0)
    else:
        rehearse()
