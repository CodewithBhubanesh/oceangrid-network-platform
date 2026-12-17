"""Independent two-leaf, two-spine ECMP exercise."""
import argparse
import json
from bgp_lab import Fabric
from check import expect, parallel, save, stamp, wait_for
from model import IMAGE

LEAVES = ("leaf1", "leaf2")
SPINES = ("spine1", "spine2")


def build():
    dc = Fabric("ogdc", "10.252.0.0/24")
    return add_dc(dc)


def add_dc(dc):
    for spine in SPINES:
        dc.router(spine, 65200)
    for i, leaf in enumerate(LEAVES, 1):
        dc.router(leaf, 65200+i, f"10.110.{i}.0/24")
    for i, leaf in enumerate(LEAVES):
        for spine in SPINES:
            dc.connect(leaf, spine, [dc.origins[leaf]], [dc.origins[LEAVES[1-i]]])
    return dc


def verify(dc, failed):
    def leaf_paths(leaf):
        dst = LEAVES[1-LEAVES.index(leaf)]
        subnet = dc.origins[dst]
        routes = json.loads(dc.run(leaf, "ip", "-j", "route", "show", "exact", subnet))
        expect(len(routes) == 1 and routes[0]["protocol"] == "bgp", f"no BGP FIB on {leaf}")
        route = routes[0]
        paths = [(hop["gateway"], hop["dev"], hop.get("weight", 1))
                 for hop in route.get("nexthops", [route])]
        expected = {p.ip for p, *_ in dc.sessions[leaf] if not failed or p.node == "spine2"}
        expect({p[0] for p in paths} == expected and len({p[2] for p in paths}) == 1,
               f"{leaf} unexpected kernel paths {paths}")
        bgp = dc.show(leaf, "show bgp ipv4 unicast")["routes"]
        expect(set(bgp) == set(dc.origins.values()), "unauthorized fabric prefix")
        expect({x["peerId"] for x in bgp[subnet] if x["valid"]} == expected,
               "BGP and FIB disagree")
        return {"destination": subnet, "fib_gateway_device_weight": sorted(paths),
                "as_paths": sorted(x["path"] for x in bgp[subnet] if x["valid"])}

    fib = parallel(LEAVES, leaf_paths)
    peers = parallel(dc.asn, lambda n: sorted(ip for ip, data in
                     dc.show(n, "show bgp ipv4 unicast summary")["peers"].items()
                     if data["state"] == "Established"))
    expect(sum(map(len, peers.values())) == (6 if failed else 8), "wrong adjacency count")
    probes = parallel(LEAVES, lambda n: dc.ping(n, LEAVES[1-LEAVES.index(n)]))
    return {"utc": stamp(), "routing": fib, "established": peers, "icmp": probes}


def test(dc):
    report = {"image": IMAGE, "fault": "leaf1:eth2 to spine1"}
    with dc:
        for key, failed in (("before", False), ("during", True), ("restored", False)):
            if key != "before":
                dc.run("leaf1", "ip", "link", "set", "eth2", "down" if failed else "up")
            report[key] = wait_for(lambda: verify(dc, failed), timeout=45)
            print(key, "forwarding verified", flush=True)
    expect(not dc.state(), "teardown failed")
    report["remaining_nodes"] = 0
    save("fabric", report)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--down", action="store_true")
    lab = build()
    if parser.parse_args().down:
        lab.down()
    else:
        test(lab)
