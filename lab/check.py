"""Evidence for wiring, OSPF, eBGP policy, installed routes and real ICMP."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
import re
import time

from model import AS, CLIENT, IMAGE, LAN, NODES, PROVIDERS, RID, ROOT, SITES, ZONES, other, peers
from og import PREFIX, call, inventory, on, require_lab, vty


def expect(value, message):
    if not value:
        raise AssertionError(message)


def stamp():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def parallel(keys, fn):
    with ThreadPoolExecutor(max_workers=4) as pool:
        return dict(zip(keys, pool.map(fn, keys)))


def save(name, data):
    folder = ROOT / "evidence"
    folder.mkdir(exist_ok=True)
    dest = folder / (name + ".json")
    tmp = dest.with_suffix(".partial")
    tmp.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
    tmp.replace(dest)
    print(f"Recorded evidence/{dest.name}", flush=True)


def metadata():
    return {"utc": stamp(), "image": IMAGE, "docker": call("docker", "version", "-f", "{{.Server.Version}}"),
            "containerlab": re.search(r"version:\s*([.0-9]+)", call("containerlab", "version"))[1],
            "frr": vty("ship-edge", "show version").splitlines()[0].split()[1]}


def kernel(n, prefix):
    routes = json.loads(on(n, "ip", "-j", "-4", "route", "show", "exact", prefix))
    if not routes:
        return {}
    expect(len(routes) == 1, f"{n}: ambiguous route to {prefix}")
    return {k: routes[0].get(k) for k in ("dst", "protocol", "dev", "gateway")}


def uplink(s, wan):
    return next((p, q) for p, q in peers(s+"-edge") if q.node == wan)


def edges(wan):
    def read(s):
        route = kernel(s+"-edge", LAN[other(s)])
        local, peer = uplink(s, wan)
        expect((route.get("dev"), route.get("gateway"), route.get("protocol")) ==
               (local.name, peer.ip, "bgp"), f"{s}: expected {wan}, got {route}")
        return route
    return parallel(SITES, read)


def wait_for(fn, timeout=50):
    limit = time.monotonic() + timeout
    while True:
        try:
            return fn()
        except (AssertionError, RuntimeError, json.JSONDecodeError, KeyError) as exc:
            if time.monotonic() >= limit:
                raise RuntimeError(f"convergence timed out: {exc}") from exc
            time.sleep(.25)


def ospf(n):
    adj = json.loads(vty(n, "show ip ospf neighbor json"))["neighbors"]
    s, role = n.split("-")
    peer = s + ("-lan" if role == "edge" else "-edge")
    expect(set(adj) == {RID[peer]}, f"{n}: unexpected OSPF peer set")
    record = adj[RID[peer]][0]
    expect(record["converged"] == "Full", f"{n}: OSPF incomplete")
    lan = LAN[s if role == "edge" else other(s)]
    route = kernel(n, lan)
    expect(route.get("protocol") == "ospf" and
           route["gateway"] == next(p.ip for _, p in peers(n) if p.node == peer),
           f"{n}: missing OSPF {lan}")
    return {"state": record["nbrState"], "neighbor": RID[peer], "route": route}


def bgp(n, failed):
    sessions = json.loads(vty(n, "show bgp ipv4 unicast summary json"))["peers"]
    configured = {p.ip: p.node for _, p in peers(n) if p.node in AS}
    active = {ip for ip, peer in configured.items()
              if not (failed and {peer, n} == {"ship-edge", "wan-a"})}
    up = {ip for ip, data in sessions.items() if data["state"] == "Established"}
    expect(up == active, f"{n}: expected {active}, got {up}")
    for ip in up:
        expect(sessions[ip]["remoteAs"] == AS[configured[ip]], f"{n}: wrong neighbor AS")
    routes = json.loads(vty(n, "show bgp ipv4 unicast json"))["routes"]
    allowed = {LAN["hq"]} if failed and n == "wan-a" else set(LAN.values())
    expect(set(routes) == allowed, f"{n}: prefix set {list(routes)}")
    paths = {prefix: [{"as_path": p["path"], "best": p.get("bestpath", False),
                       "via": p["nexthops"][0]["ip"], "preference": p.get("locPrf", 100)}
                      for p in entries if p.get("valid")]
             for prefix, entries in routes.items()}
    if n in PROVIDERS:
        for s in SITES:
            if LAN[s] in paths:
                expect([p["as_path"] for p in paths[LAN[s]]] == [str(AS[s+"-edge"])],
                       f"{n} learned unexpected transit path")
    else:
        s = n.split("-")[0]
        remote = paths[LAN[other(s)]]
        expected = PROVIDERS[1:] if failed else PROVIDERS
        expect(len(remote) == len(expected), f"{n} missing usable BGP paths")
        for w in expected:
            match = [p for p in remote if p["via"] == uplink(s, w)[1].ip]
            expect(len(match) == 1 and match[0]["as_path"] ==
                   f"{AS[w]} {AS[other(s)+'-edge']}" and
                   match[0]["preference"] == (200 if w == "wan-a" else 100) and
                   match[0]["best"] == (w == expected[0]), f"{n} invalid preference or AS path")
    return {"established": sorted(up), "routes": paths}


def ping(s):
    result = on(s+"-pc", "ping", "-c", "5", "-i", "0.2", "-W", "1", CLIENT[other(s)])
    expect("5 packets transmitted, 5 packets received" in result, f"{s} packet loss")
    return result.splitlines()


def snapshot(failed=False):
    wan = "wan-b" if failed else "wan-a"
    return {"utc": stamp(), "selected": wan, "edge_fib": edges(wan),
            "ospf": parallel([s+"-"+role for s in SITES for role in ("lan", "edge")], ospf),
            "bgp": parallel(AS, lambda n: bgp(n, failed)),
            "icmp": parallel(SITES, ping)}


def wiring(n, segmented=False):
    addrs = json.loads(on(n, "ip", "-j", "-4", "addr", "show"))
    actual = {a["ifname"]: i["local"]+"/"+str(i["prefixlen"]) for a in addrs
              for i in a["addr_info"] if i["scope"] == "global"}
    expected = {p.name: p.cidr for p, _ in peers(n)}
    if segmented and n.endswith(("-pc", "-lan")):
        base = expected.pop("eth1")
        expected.update({f"eth1.{v}": base.replace(".50.", f".{v}.") for v in ZONES})
    expect(actual == expected, f"{n}: addresses {actual}")
    if not n.endswith("-pc"):
        expect(not on(n, "ip", "-4", "route", "show", "default"), f"{n} unexpected default")
        on(n, "vtysh", "-C", "-f", "/etc/frr/frr.conf")
    return actual


def verify():
    require_lab()
    mode = call("docker", "inspect", "-f", '{{index .Config.Labels "oceangrid.profile"}}',
                PREFIX+"ship-pc")
    segmented = mode == "segmented"
    wait_for(lambda: edges("wan-a"))
    result = {"runtime": metadata(), "profile": mode, "network_mode": "none", "nodes": inventory(),
              "addresses": wait_for(lambda: parallel(NODES, lambda n: wiring(n, segmented))),
              "baseline": wait_for(snapshot)}
    save("tagged" if segmented else "baseline", result)


if __name__ == "__main__":
    verify()
