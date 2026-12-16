"""Verify that expected losses correspond to real access-router policy drops."""
import json
from pathlib import Path

from check import expect, parallel
from model import CLIENT, SITES, ZONES, other
from og import on

PROBE = Path(__file__).with_name("probe.py")


def tc(node, kind, dev, *extra):
    return json.loads(on(node, "tc", "-j", "-s", kind, "show", "dev", dev, *extra))


def stats(node):
    # One docker exec per sample, not per rule.
    script = 'for v in 10 20 30 40 50; do tc -j -s filter show dev eth1.$v ingress || exit 1; done'
    rows = on(node, "sh", "-c", script).splitlines()
    totals = {}
    for tag, rules in zip(ZONES, rows, strict=True):
        for protocol in ("ip", "ipv6"):
            counts = [action["stats"]["drops"] for rule in json.loads(rules)
                      if rule["protocol"] == protocol
                      for action in rule.get("options", {}).get("actions", [])
                      if action["control_action"]["type"] == "drop"]
            expect(counts, f"{node} {tag} {protocol} lacks drop rule")
            totals[f"{protocol}/{tag}"] = sum(counts)
    return totals


def zone_site(site):
    pc, lan = site+"-pc", site+"-lan"
    lease = on(pc, "cat", "/tmp/og.lease").split()
    gateway = CLIENT[site].rsplit(".", 1)[0]+".1"
    expect(lease[:3] == [CLIENT[site], gateway, gateway] and int(lease[3]) > 0,
           f"{site} DHCP options")
    host = other(site)+".it.og.test"
    dns = on(pc, "nslookup", "-type=A", host, gateway)
    expect("Address: "+CLIENT[other(site)] in dns.splitlines(), f"{site} DNS answer")
    links = json.loads(on(lan, "ip", "-j", "-d", "link", "show"))
    vlans = {l["ifname"]: l["linkinfo"]["info_data"]["id"] for l in links
             if l.get("linkinfo", {}).get("info_kind") == "vlan"}
    vrfs = {l["ifname"]: l["linkinfo"]["info_data"]["table"] for l in links
            if l.get("linkinfo", {}).get("info_kind") == "vrf"}
    expect(vlans == {f"eth1.{v}": v for v in ZONES}, f"{site} wrong VLANs")
    expect(vrfs == {f"zone{v}": 1000+v for v in ZONES if v != 50}, f"{site} wrong VRFs")
    for link in links:
        if link["ifname"] in vlans:
            tag = vlans[link["ifname"]]
            expect(link.get("master") == (None if tag == 50 else f"zone{tag}"), "wrong master")
    before = stats(lan)
    results = json.loads(on(pc, "python3", "-c", PROBE.read_text(), timeout=30))
    drops = {k: v-before[k] for k, v in stats(lan).items()}
    expected = {f"v{family}/{src}/{dst}": int(src == dst)
                for family in (4, 6) for src in ZONES for dst in ZONES}
    expected.update({f"v4/{src}/remote": int(src == 50) for src in ZONES})
    mismatches = {k: results.get(k) for k in expected if results.get(k) != expected[k]}
    expect(results == expected, f"{site} policy failures {mismatches}")
    for k, count in drops.items():
        required = 5 if k.startswith("ip/") and k != "ip/50" else 4
        expect(count >= required, f"{site} {k}: {count} counted drops, expected >= {required}")

    def queue():
        return next(x for x in tc(lan, "qdisc", "eth1.10") if x["kind"] == "tbf")

    q0 = queue()
    burst = on(pc, "ping", "-q", "-I", "eth1.10", "-s", "1024", "-c", "10",
               "-i", "0.03", "-W", "1", CLIENT[site].rsplit(".", 2)[0]+".10.1")
    q1 = queue()
    delta = q1["packets"] - q0["packets"]
    expect(q1["options"]["rate"] == 1250000 and delta >= 10 and "10 packets received" in burst,
           f"{site}: passenger queue or burst failed")
    return {"vlans": vlans, "vrf_tables": vrfs, "dhcp_client_router_dns_seconds": lease,
            "dns": dns.splitlines(), "replies": results, "expected_drop_counter_deltas": drops,
            "passenger_tbf": {"bytes_per_second": q1["options"]["rate"], "packet_delta": delta}}


def verify_zones():
    return parallel(SITES, zone_site)


if __name__ == "__main__":
    from og import require_lab
    require_lab()
    for s, matrix in verify_zones().items():
        print(s, len(matrix["replies"]), "policy probes passed", matrix["passenger_tbf"])
