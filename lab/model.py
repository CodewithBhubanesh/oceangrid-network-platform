"""The lightweight inventory and deterministic FRR configuration generator."""
from dataclasses import dataclass
from ipaddress import ip_interface, ip_network
from pathlib import Path
import shutil
import hashlib
import urllib.request
import yaml

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / ".run"
LAB = "oglite"
IMAGE = "quay.io/frrouting/frr:10.7.1@sha256:e995beaa50fdc9edb35eadcfefa29b7f062cc06f2b812613789b68fa541554d2"
SITES = ("ship", "hq")
CLIENT = {"ship": "10.1.50.10", "hq": "10.100.50.10"}
LAN = {s: str(ip_network(ip + "/24", strict=False)) for s, ip in CLIENT.items()}
AS = {"ship-edge": 65001, "hq-edge": 65000, "wan-a": 65101, "wan-b": 65102}
PROVIDERS = ("wan-a", "wan-b")
NODES = tuple(f"{s}-{r}" for s in SITES for r in ("pc", "lan", "edge")) + PROVIDERS
RID = {n: f"10.255.0.{i}" for i, n in enumerate(NODES, 1)}
TOPO = RUN / "oglite.clab.yml"
DNS_URL = "https://dl-cdn.alpinelinux.org/alpine/v3.22/main/x86_64/dnsmasq-2.91-r1.apk"
DNS_SHA = "ea0cdcf3fabad410f961a3b70c51d04a1d43d945811880b04698a44a948410d5"
ZONES = {10: "passenger", 20: "crew", 30: "administration", 40: "billing", 50: "it"}


def prepare_services():
    # Offline on subsequent deployments. The access container also checks the APK signature.
    dest = RUN / "dnsmasq.apk"
    if not dest.is_file():
        with urllib.request.urlopen(DNS_URL, timeout=45) as response:
            data = response.read(1024 * 1024)
        if hashlib.sha256(data).hexdigest() != DNS_SHA:
            raise ValueError("unexpected dnsmasq package digest")
        dest.write_bytes(data)
    if hashlib.sha256(dest.read_bytes()).hexdigest() != DNS_SHA:
        raise ValueError("cached dnsmasq package digest mismatch")
    for script in ("zones.sh", "lease.sh"):
        shutil.copyfile(ROOT / "lab" / script, RUN / script)


@dataclass(frozen=True)
class Port:
    node: str
    name: str
    cidr: str

    @property
    def ip(self):
        return str(ip_interface(self.cidr).ip)

    @property
    def endpoint(self):
        return f"{self.node}:{self.name}"


def wiring():
    for i, s in enumerate(SITES):
        gw = ip_network(LAN[s])[1]
        yield Port(s+"-pc", "eth1", CLIENT[s]+"/24"), Port(s+"-lan", "eth1", f"{gw}/24")
        yield (Port(s+"-edge", "eth1", f"10.253.0.{i*2}/31"),
               Port(s+"-lan", "eth2", f"10.253.0.{i*2+1}/31"))
        for j, wan in enumerate(PROVIDERS):
            offset = j*4 + i*2
            yield (Port(s+"-edge", f"eth{j+2}", f"10.254.0.{offset}/31"),
                   Port(wan, f"eth{i+1}", f"10.254.0.{offset+1}/31"))


LINKS = tuple(wiring())


def peers(node):
    return [(p, q) for a, b in LINKS for p, q in ((a, b), (b, a)) if p.node == node]


def site(node):
    return node.split("-")[0]


def other(s):
    return SITES[1 - SITES.index(s)]


def validate():
    ports = [p for pair in LINKS for p in pair]
    if len({p.endpoint for p in ports}) != len(ports) or len({p.ip for p in ports}) != len(ports):
        raise ValueError("duplicate port or IP")
    networks = []
    for a, b in LINKS:
        net = ip_interface(a.cidr).network
        if net != ip_interface(b.cidr).network or any(net.overlaps(x) for x in networks):
            raise ValueError("overlap or mismatched peer masks")
        networks.append(net)
    if set(NODES) != {p.node for p in ports}:
        raise ValueError("unwired node")


def router(node, segmented=False):
    edge = node.endswith("-edge")
    local = site(node)
    cfg = ["frr defaults traditional", f"hostname {node}", "log stdout warnings",
           "service integrated-vtysh-config", "ip forwarding"]
    for port, peer in peers(node):
        name = port.name + (".50" if segmented and peer.node.endswith("-pc") else "")
        cfg += ["!", f"interface {name}", f" description to-{peer.node}",
                f" ip address {port.cidr}"]
        if node not in PROVIDERS and peer.node not in PROVIDERS:
            cfg += [" ip ospf area 0.0.0.0"]
            if peer.node.endswith("-pc"):
                cfg += [" ip ospf passive"]
            else:
                cfg += [" ip ospf network point-to-point", " ip ospf hello-interval 1",
                        " ip ospf dead-interval 4"]
    if node in AS:
        for s in SITES:
            cfg += ["!", f"ip prefix-list {s.upper()} seq 10 permit {LAN[s]}"]
        for _, p in peers(node):
            if p.node not in AS:
                continue
            src = other(local) if edge else site(p.node)
            dst = local if edge else other(src)
            cfg += ["!", f"route-map FROM-{p.node} permit 10",
                    f" match ip address prefix-list {src.upper()}"]
            if edge:
                cfg += [f" set local-preference {200 if p.node == 'wan-a' else 100}"]
            cfg += ["!", f"route-map TO-{p.node} permit 10",
                    f" match ip address prefix-list {dst.upper()}"]
        cfg += ["!", f"router bgp {AS[node]}", f" bgp router-id {RID[node]}",
                " bgp ebgp-requires-policy", " bgp network import-check",
                " no bgp default ipv4-unicast", " no bgp default show-hostname"]
        neighbors = [p for _, p in peers(node) if p.node in AS]
        for p in neighbors:
            cfg += [f" neighbor {p.ip} remote-as {AS[p.node]}",
                    f" neighbor {p.ip} timers 1 3", f" neighbor {p.ip} timers connect 2"]
        cfg += [" !", " address-family ipv4 unicast"]
        if edge:
            cfg += [f"  network {LAN[local]}"]
        for p in neighbors:
            cfg += [f"  neighbor {p.ip} activate",
                    f"  neighbor {p.ip} route-map FROM-{p.node} in",
                    f"  neighbor {p.ip} route-map TO-{p.node} out"]
        cfg += [" exit-address-family"]
    if node not in PROVIDERS:
        if edge:
            cfg += ["!", "route-map REMOTE permit 10",
                    f" match ip address prefix-list {other(local).upper()}"]
        cfg += ["!", "router ospf", f" ospf router-id {RID[node]}",
                " timers throttle spf 50 100 1000"]
        if edge:
            cfg += [" redistribute bgp metric-type 1 route-map REMOTE"]
    return "\n".join(cfg + ["!", "end", ""])


def render(owner, segmented=False):
    validate()
    RUN.mkdir(exist_ok=True)
    shutil.copyfile(ROOT / "lab" / "boot.sh", RUN / "boot.sh")
    if segmented:
        prepare_services()
    nodes = {}
    for n in NODES:
        is_pc = n.endswith("-pc")
        env = {"PORT_COUNT": str(len(peers(n))), "ROLE": n.split("-")[-1]}
        binds = ["./boot.sh:/og-boot.sh:ro"]
        if segmented and n.endswith(("-pc", "-lan")):
            env.update(SITE=CLIENT[site(n)].split(".")[1], ZONES=" ".join(map(str, ZONES)))
            binds += ["./zones.sh:/og-zones.sh:ro"]
            binds += ["./lease.sh:/og-lease.sh:ro" if is_pc else "./dnsmasq.apk:/dnsmasq.apk:ro"]
        if is_pc:
            host, gateway = peers(n)[0]
            env.update(ADDRESS=host.cidr, GATEWAY=gateway.ip)
        else:
            (RUN / (n+".conf")).write_text(router(n, segmented))
            binds += [f"./{n}.conf:/og-frr.conf:ro"]
        nodes[n] = {"env": env, "binds": binds, "labels": {"oceangrid.owner": owner,
                    "oceangrid.profile": "segmented" if segmented else "lite"},
                    "sysctls": {"net.ipv4.ip_forward": "0" if is_pc else "1"}}
    write_topology(LAB, nodes, LINKS, TOPO)


def write_topology(name, nodes, links, path):
    data = {"name": name, "mgmt": {"skip-when-unused": True, "external-access": False},
            "topology": {"defaults": {"kind": "linux", "image": IMAGE, "network-mode": "none",
                                      "restart-policy": "no", "cmd": "/bin/sh /og-boot.sh"},
                         "nodes": nodes,
                         "links": [{"endpoints": [a.endpoint, b.endpoint]} for a, b in links]}}
    path.write_text(yaml.safe_dump(data, sort_keys=False))
