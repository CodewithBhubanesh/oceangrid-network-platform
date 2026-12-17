"""WAN monitoring and recovery drill. Run in Ubuntu, never inside a privileged web app."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import json
import re
import signal
import statistics
import subprocess
import sys
import time

from check import expect, kernel, metadata, save, snapshot, stamp, uplink, wait_for
from incident import CUT, interrupt
from model import CLIENT, IMAGE, LAN, PROVIDERS, ROOT, RUN
from og import PREFIX, call, inventory, on, require_lab, vty

CONFIG = ROOT / "monitor"
DATA = RUN / "samples"
IMAGES = {
    "exporter": IMAGE,
    "alertmanager": "prom/alertmanager@sha256:4e3d029e69c7f61dd53a2b31a3dc427a2b81736cffca185c0854075e07969e36",
    "prometheus": "prom/prometheus@sha256:a6f2ddb4d32d78318cb4b13444db5bc15121785be19b74599ae1067a9a20761c",
    "grafana": "grafana/grafana@sha256:0dcf4655bb133fe9f477dadc16c89b28d3da234b4598221ea693c391ac0d68b2",
}
LABEL = "org.oceangrid.component=wan-monitor"
LAB_CLI = [sys.executable, str(ROOT / "lab/og.py")]


def ping_stats(text):
    summary = re.search(r"(\d+) packets transmitted, (\d+) packets received", text)
    delays = [float(x) for x in re.findall(r"time=([0-9.]+) ms", text)]
    if not summary or int(summary[1]) != 5 or int(summary[2]) != len(delays):
        raise ValueError("incomplete probe window")
    stats = {"og_probe_success": int(bool(delays)), "og_loss_percent": (5-len(delays))*20}
    if delays:
        stats["og_rtt_ms"] = round(statistics.mean(delays), 4)
    if len(delays) >= 2:
        stats["og_jitter_ms"] = round(statistics.mean(abs(a-b) for a, b in zip(delays, delays[1:])), 4)
    return stats


def probe():
    p = subprocess.run(["docker", "exec", PREFIX+"ship-pc", "ping", "-c", "5",
                        "-i", "0.15", "-W", "1", CLIENT["hq"]],
                       capture_output=True, text=True, timeout=8)
    if p.returncode not in (0, 1):
        raise RuntimeError("endpoint probe failed to execute")
    return ping_stats(p.stdout)


def sample():
    with ThreadPoolExecutor(max_workers=4) as pool:
        latency = pool.submit(probe)
        neighbors = pool.submit(vty, "ship-edge", "show bgp ipv4 unicast summary json")
        route = pool.submit(kernel, "ship-edge", LAN["hq"])
        links = json.loads(on("ship-edge", "ip", "-j", "-s", "link"))
        peers = json.loads(neighbors.result())["peers"]
        selected = route.result().get("gateway")
        values = latency.result()
    for wan in PROVIDERS:
        port, remote = uplink("ship", wan)
        label = '{provider="' + wan + '"}'
        values["og_bgp_established"+label] = int(peers.get(remote.ip, {}).get("state") == "Established")
        values["og_provider_in_use"+label] = int(selected == remote.ip)
        link = next(x for x in links if x["ifname"] == port.name)
        values["og_interface_up"+label] = int(link.get("operstate") == "UP")
        for direction in ("rx", "tx"):
            values[f"og_wan_{direction}_bytes_total"+label] = link["stats64"][direction]["bytes"]
    values["og_sample_timestamp_seconds"] = round(time.time(), 3)
    tmp = DATA / "metrics.new"
    tmp.write_text("".join(f"{k} {v}\n" for k, v in sorted(values.items())))
    tmp.replace(DATA / "metrics")
    return values


def monitors():
    return call("docker", "ps", "-aq", "--filter", "label="+LABEL).split()


class Stack:
    def __init__(self):
        self.ids = {}

    def start(self, name, opts, args):
        network = "none" if not self.ids else "container:"+self.ids["exporter"]
        cid = call("docker", "run", "-d", "--rm", "--name", "ogmon-"+name, "--label", LABEL,
                   "--network", network, "--cap-drop=ALL", "--security-opt=no-new-privileges",
                   "-v", f"{CONFIG}:/config:ro", *opts, IMAGES[name], *args)
        expect(re.fullmatch("[a-f0-9]{64}", cid), "unexpected docker run result")
        self.ids[name] = cid

    def boot(self):
        self.start("exporter", ["--entrypoint", "python3", "-v", f"{DATA}:/samples:ro",
                                "--read-only", "--user", "65534:65534"], ["/config/exporter.py"])
        self.start("alertmanager", ["--tmpfs", "/alertmanager:uid=65534"],
                   ["--config.file=/config/alertmanager.yml", "--storage.path=/alertmanager",
                    "--web.listen-address=127.0.0.1:9093", "--cluster.listen-address="])
        self.start("prometheus", ["--tmpfs", "/prometheus:uid=65534"],
                   ["--config.file=/config/prometheus.yml", "--storage.tsdb.path=/prometheus",
                    "--web.listen-address=127.0.0.1:9090"])
        env = ["GF_PATHS_PROVISIONING=/config/provisioning", "GF_SERVER_HTTP_ADDR=127.0.0.1",
               "GF_AUTH_ANONYMOUS_ENABLED=true", "GF_AUTH_ANONYMOUS_ORG_ROLE=Viewer",
               "GF_SECURITY_DISABLE_INITIAL_ADMIN_CREATION=true", "GF_PLUGINS_PREINSTALL_DISABLED=true",
               "GF_ANALYTICS_REPORTING_ENABLED=false", "GF_ANALYTICS_CHECK_FOR_UPDATES=false"]
        self.start("grafana", ["--tmpfs", "/var/lib/grafana:uid=472",
                               *["-e"+x for x in env]], [])

    def get(self, port, path):
        # Requests originate from the sealed namespace. No proxy, listener or credentials on the host.
        code = ("import urllib.request,sys;"
                "print(urllib.request.urlopen(sys.argv[1],timeout=4).read().decode())")
        return json.loads(call("docker", "exec", self.ids["exporter"], "python3", "-c", code,
                               f"http://127.0.0.1:{port}"+path, timeout=8))

    def dashboard(self):
        info = self.get(3000, "/api/health")
        dash = self.get(3000, "/api/dashboards/uid/og-wan")["dashboard"]
        expect(len(dash["panels"]) == 8, "missing Grafana panels")
        query = self.get(3000, "/api/datasources/proxy/uid/ogprom/api/v1/query?query=og_probe_success")
        results = query["data"]["result"]
        expect(len(results) == 1 and results[0]["value"][1] == "1", "no live dashboard data")
        return {"version": info["version"], "uid": dash["uid"], "panels": len(dash["panels"]),
                "probe_via_datasource": 1}

    def providers(self):
        result = self.get(9090, "/api/v1/query?query=og_provider_in_use")
        return [x["metric"]["provider"] for x in result["data"]["result"] if x["value"][1] == "1"]

    def alerts(self):
        alerts = self.get(9093, "/api/v2/alerts")
        return sorted(a["labels"]["alertname"] for a in alerts if a["status"]["state"] == "active")

    def observe(self, failed):
        wan = "wan-b" if failed else "wan-a"
        active, names = self.providers(), self.alerts()
        if active != [wan] or ("PrimaryWanLost" in names) != failed:
            return None
        return {"utc": stamp(), "provider": wan, "alerts": names}


@contextmanager
def managed():
    import fcntl
    RUN.mkdir(exist_ok=True)
    with (RUN/"collector.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        with deploy_stack() as stack:
            yield stack


@contextmanager
def deploy_stack():
    if inventory() or monitors():
        raise RuntimeError("existing lab or monitoring run detected, refusing to adopt it")
    for image in IMAGES.values():
        call("docker", "image", "inspect", "--format", "{{.Id}}", image)
    stack = Stack()
    DATA.mkdir(parents=True, exist_ok=True)
    subprocess.run([*LAB_CLI, "up"], check=True)
    try:
        wait_for(snapshot)
        sample()
        stack.boot()
        yield stack
    finally:
        for cid in reversed(list(stack.ids.values())):
            subprocess.run(["docker", "rm", "-f", cid], capture_output=True, timeout=30)
        subprocess.run([*LAB_CLI, "down"], check=True)


def record(stack, failed, samples, publish):
    deadline = time.monotonic()+75
    last = "waiting for rule transition"
    while time.monotonic() < deadline:
        samples.append(sample())
        publish()
        try:
            observed = stack.observe(failed)
            if observed:
                return observed
        except (RuntimeError, KeyError) as exc:
            last = str(exc)
        time.sleep(.4)
    raise RuntimeError(last)


def drill(stack, publish):
    report = {"runtime": metadata(), "images": IMAGES, "samples": []}
    samples = report["samples"]
    def refresh():
        publish(report)
    report["healthy"] = record(stack, False, samples, refresh)
    report["grafana"] = wait_for(stack.dashboard, timeout=60)
    print("Grafana and Prometheus verified", flush=True)
    refresh()
    require_lab()
    try:
        on(*CUT, "down")
        report["fault"] = record(stack, True, samples, refresh)
        refresh()
        report["backup_icmp"] = wait_for(lambda: snapshot(True))["icmp"]
        print("Alertmanager confirmed PrimaryWanLost on WAN B", flush=True)
    finally:
        on(*CUT, "up")
    report["recovery"] = record(stack, False, samples, refresh)
    refresh()
    report["restored_icmp"] = wait_for(snapshot)["icmp"]
    return report


def main(publish=lambda report: None, name="monitoring-rerun"):
    signal.signal(signal.SIGTERM, interrupt)
    with managed() as stack:
        report = drill(stack, publish)
    expect(not inventory() and not monitors(), "incomplete teardown")
    report["remaining_containers"] = 0
    save(name, report)
    return report


if __name__ == "__main__":
    main()
