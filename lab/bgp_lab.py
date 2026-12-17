"""Small, isolated eBGP fabrics with per-neighbor allowlists and owned lifecycles."""
from collections import defaultdict
from ipaddress import ip_interface, ip_network
import json
import secrets
import shutil

from model import Port, ROOT, RUN, IMAGE, write_topology
from og import call, inventory


class Fabric:
    def __init__(self, name, transit):
        self.name = name
        self.work = RUN / name
        self.owner = self.work / "owner"
        self.file = self.work / (name+".clab.yml")
        self.prefix = f"clab-{name}-"
        self.subnets = ip_network(transit).subnets(new_prefix=31)
        self.ports = defaultdict(list)
        self.clients = {}
        self.asn = {}
        self.roles = {}
        self.sessions = defaultdict(list)
        self.links = []
        self.origins = {}
        self.ids = {}

    def wire(self, a, b, x, y):
        pa = Port(a, f"eth{len(self.ports[a])+1}", x)
        pb = Port(b, f"eth{len(self.ports[b])+1}", y)
        self.links.append((pa, pb))
        self.ports[a].append(pa)
        self.ports[b].append(pb)
        return pa, pb

    def router(self, name, asn, lan=None):
        if name in self.asn:
            raise ValueError("duplicate node")
        self.asn[name] = asn
        self.roles[name] = "bgp"
        self.ids[name] = f"10.255.1.{len(self.asn)}"
        if lan:
            self.origins[name] = lan
            net = ip_network(lan)
            self.clients[name] = str(net[10])
            self.wire(name, name+"-pc", f"{net[1]}/24", f"{net[10]}/24")

    def connect(self, a, b, exports_a, exports_b, prefer_a=None, subnet=None):
        subnet = next(self.subnets) if subnet is None else ip_network(subnet)
        left, right = self.wire(a, b, f"{subnet[0]}/31", f"{subnet[1]}/31")
        self.sessions[a].append((right, exports_b, exports_a, prefer_a))
        self.sessions[b].append((left, exports_a, exports_b, None))
        return left, right

    def config(self, n):
        lines = ["frr defaults traditional", f"hostname {n}", "ip forwarding"]
        for p in self.ports[n]:
            lines += [f"interface {p.name}", f" ip address {p.cidr}", "exit"]
        bgp = [f"router bgp {self.asn[n]}", f" bgp router-id {self.ids[n]}",
               " bgp ebgp-requires-policy", " bgp network import-check", " no bgp default ipv4-unicast"]
        af = [" address-family ipv4 unicast", "  maximum-paths 2"]
        if n in self.origins:
            af.append(f"  network {self.origins[n]}")
        for p, received, sent, pref in self.sessions[n]:
            bgp += [f" neighbor {p.ip} remote-as {self.asn[p.node]}",
                    f" neighbor {p.ip} timers 1 3", f" neighbor {p.ip} timers connect 2"]
            af.append(f"  neighbor {p.ip} activate")
            for direction, permitted in (("in", received), ("out", sent)):
                key = f"{direction}-{p.node}"
                for cidr in permitted:
                    lines.append(f"ip prefix-list {key} permit {cidr}")
                lines += [f"route-map {key} permit 10", f" match ip address prefix-list {key}"]
                if direction == "in" and pref:
                    lines.append(f" set local-preference {pref}")
                lines.append("exit")
                af.append(f"  neighbor {p.ip} route-map {key} {direction}")
        return "\n".join(lines + bgp + af + [" exit-address-family", "exit", "end", ""])

    def validate(self):
        seen = []
        for a, b in self.links:
            subnet = ip_interface(a.cidr).network
            if a.ip == b.ip or subnet != ip_interface(b.cidr).network or any(
                    subnet.overlaps(net) for net in seen):
                raise ValueError("invalid or overlapping subnet")
            seen.append(subnet)
        if set(self.asn) != set(self.sessions):
            raise ValueError("router without peer")

    def render(self):
        self.validate()
        self.work.mkdir(parents=True, exist_ok=True)
        if not self.owner.is_file():
            self.owner.write_text(secrets.token_hex(12))
        shutil.copyfile(ROOT/"lab/boot.sh", self.work/"boot.sh")
        nodes = {}
        for n, ports in self.ports.items():
            is_router = n in self.roles
            env = {"PORT_COUNT": str(len(ports)), "ROLE": self.roles.get(n, "pc")}
            binds = ["./boot.sh:/og-boot.sh:ro"]
            if is_router:
                (self.work/(n+".conf")).write_text(self.config(n))
                binds += [f"./{n}.conf:/og-frr.conf:ro"]
            else:
                env.update(ADDRESS=ports[0].cidr, GATEWAY=str(ip_interface(ports[0].cidr).network[1]))
            nodes[n] = {"env": env, "binds": binds,
                        "labels": {"oceangrid.owner": self.owner.read_text().strip()},
                        "sysctls": {"net.ipv4.ip_forward": "1" if is_router else "0"}}
        write_topology(self.name, nodes, self.links, self.file)

    def state(self):
        return inventory(self.prefix, self.ports, self.owner)

    def down(self):
        if self.state():
            call("containerlab", "destroy", "-t", str(self.file), timeout=180)
            if self.state():
                raise RuntimeError("incomplete teardown")

    def __enter__(self):
        if self.state():
            raise RuntimeError("lab already exists")
        call("docker", "image", "inspect", "--format", "{{.Id}}", IMAGE)
        self.render()
        try:
            call("containerlab", "deploy", "-t", str(self.file), "--skip-post-deploy", timeout=240)
            if self.state() != dict.fromkeys(self.ports, "running"):
                raise RuntimeError("nodes did not start")
        except BaseException:
            self.down()
            raise
        return self

    def __exit__(self, *_):
        self.down()

    def run(self, node, *args):
        if node not in self.ports:
            raise ValueError(node)
        return call("docker", "exec", self.prefix+node, *args, timeout=15)

    def show(self, node, command):
        return json.loads(self.run(node, "vtysh", "-c", command+" json"))

    def ping(self, src, dst):
        txt = self.run(src+"-pc", "ping", "-q", "-c", "5", "-i", "0.15", "-W", "1",
                       self.clients[dst])
        if "5 packets transmitted, 5 packets received" not in txt:
            raise AssertionError(f"{src} to {dst} loss")
        return txt.splitlines()[-2:]
