"""Lab-only change rehearsal. Intentionally modify just one inbound BGP policy."""
import hashlib
import os
import re
import shutil
import subprocess
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined
import yaml

from check import expect, kernel, parallel, save, snapshot, stamp, uplink, wait_for
from model import CLIENT, LAN, NODES, RID, ROOT, RUN, ZONES, peers, site, validate
from og import PREFIX, call, on, require_lab, vty

ROUTERS = tuple(n for n in NODES if not n.endswith("-pc"))
TARGET = "ship-edge"
TEMPLATE = Environment(loader=FileSystemLoader(ROOT/"automation"),
                       undefined=StrictUndefined, autoescape=False).get_template("preference.j2")


def planned(segmented):
    validate()
    hosts = {}
    for n in ROUTERS:
        ports = {p.name: p.cidr for p, _ in peers(n)}
        if segmented and n.endswith("-lan"):
            ports.pop("eth1")
            octet = CLIENT[site(n)].split(".")[1]
            ports.update({f"eth1.{v}": f"10.{octet}.{v}.1/24" for v in ZONES})
        hosts[n] = {"target": PREFIX+n, "router_id": RID[n], "ports": ports}
    return {"routers": {"vars": {"ansible_connection": "local"}, "hosts": hosts}}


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


def rehearse():
    require_lab()
    profile = call("docker", "inspect", "-f", '{{index .Config.Labels "oceangrid.profile"}}',
                   PREFIX+TARGET)
    report = {"utc": stamp(), "profile": profile, "preflight": preflight(profile == "segmented")}
    report["before"] = wait_for(snapshot)["edge_fib"]
    configs = parallel(ROUTERS, running)
    expect(preference(configs[TARGET]) == 200, "unexpected baseline")
    backup = RUN / "backups" / report["utc"].replace(":", "-")
    backup.mkdir(parents=True, exist_ok=False)
    for n, cfg in configs.items():
        (backup/(n+".conf")).write_text(cfg)
    before = {n: digest(cfg) for n, cfg in configs.items()}
    report["backup_sha256"] = before
    original = (backup/(TARGET+".conf")).read_text()
    expect(digest(original) == before[TARGET], "backup checksum")
    print("Ansible preflight passed. Six running backups saved.", flush=True)
    try:
        apply(80)
        changed = running(TARGET)
        report["during"] = wait_for(lambda: validate_drift(original, changed), timeout=20)
        report["drift"] = {"node": TARGET, "map": "FROM-wan-a", "before": preference(original),
                           "during": preference(changed), "sha256": digest(changed)}
        print("Detected preference drift and observed the ship switch to B", flush=True)
    finally:
        apply(preference(original))
    report["after"] = wait_for(snapshot)["edge_fib"]
    after = parallel(ROUTERS, lambda n: digest(running(n)))
    expect(before == after, "one or more running configs differ after rollback")
    report["restored_sha256"] = after
    report["completed_utc"] = stamp()
    save("change", report)


if __name__ == "__main__":
    rehearse()
