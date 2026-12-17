"""Parameterised fleet. Real OSPF, eBGP and an optional dual-attached DC."""
import argparse
import json
import re
from ipaddress import ip_network
from pathlib import Path
import shutil

from bgp_lab import Fabric
from check import expect, parallel, save, stamp, wait_for
from fabric import add_dc, LEAVES
from model import IMAGE, PROVIDERS
from og import call


def budget(node_count, available_mib, free_mib):
    required = 1536 + 96*node_count
    if available_mib < required or free_mib < 2048:
        raise RuntimeError(f"need {required} MiB available and 2048 MiB disk, deployment refused")
    return {"nodes": node_count, "required_mib": required, "available_mib": available_mib,
            "free_disk_mib": free_mib}


def check_resources(count):
    available = next(int(x.split()[1])//1024 for x in Path("/proc/meminfo").read_text().splitlines()
                     if x.startswith("MemAvailable:"))
    return budget(count, available, shutil.disk_usage("/").free//2**20)


def memory_mib(usage):
    value = usage.split("/")[0].strip()
    number, unit = re.fullmatch(r"([0-9.]+)(B|KiB|MiB|GiB)", value).groups()
    return float(number) * {"B": 2**-20, "KiB": 2**-10, "MiB": 1, "GiB": 1024}[unit]


class Fleet(Fabric):
    def __init__(self, count=1, enterprise=False):
        if not 1 <= count <= 5:
            raise ValueError("ships must be 1 through 5")
        super().__init__("ogfleet", "10.252.0.0/24")
        self.enterprise = enterprise
        self.ships = [f"ship{x}" for x in range(1, count+1)]
        self.sites = self.ships + ["hq"]
        self.wans = {}
        if enterprise:
            add_dc(self)
        for i, wan in enumerate(PROVIDERS, 1):
            self.router(wan, 65100+i)
        for i, s in enumerate(self.sites, 1):
            self.add_site(s, 100 if s == "hq" else i)
        ship_lans = [self.origins[s] for s in self.ships]
        central = [self.origins["hq"]]
        if enterprise:
            for i, leaf in enumerate(LEAVES):
                self.connect("hq", leaf, [self.origins["hq"], *ship_lans],
                             [self.origins[leaf]], subnet=f"10.252.0.{8+i*2}/31")
                central.append(self.origins[leaf])
        for s in self.sites:
            offset = self.block(s)
            for i, wan in enumerate(PROVIDERS):
                sent, recv = (central, ship_lans) if s == "hq" else ([self.origins[s]], central)
                self.wans[s, wan] = self.connect(s, wan, sent, recv, 200 if i == 0 else 100,
                                                 subnet=f"10.254.0.{offset+4*i}/31")
        self.validate()

    @staticmethod
    def block(s):
        return 2 if s == "hq" else 16 * (int(s[4:])-1)

    def add_site(self, s, number):
        self.router(s, 65000 if s == "hq" else 65000+number)
        self.roles[s] = "edge"
        lan = s+"-lan"
        self.roles[lan] = "lan"
        self.ids[lan] = f"10.255.2.{number}"
        self.origins[s] = f"10.{number}.50.0/24"
        self.clients[s] = f"10.{number}.50.10"
        self.wire(lan, s+"-pc", f"10.{number}.50.1/24", self.clients[s]+"/24")
        offset = self.block(s)
        self.wire(s, lan, f"10.253.0.{offset}/31", f"10.253.0.{offset+1}/31")

    def config(self, n):
        if self.roles[n] == "bgp":
            return super().config(n)
        is_edge = self.roles[n] == "edge"
        s = n.removesuffix("-lan")
        lines = ["frr defaults traditional", f"hostname {n}", "ip forwarding"]
        if is_edge:
            lines = super().config(n).splitlines()[:-1]
            for dest, cidr in self.origins.items():
                if (s == "hq" and dest != s) or (s != "hq" and dest in ("hq", *LEAVES)):
                    lines.append(f"ip prefix-list REMOTE permit {cidr}")
            lines += ["route-map IMPORT-BGP permit 10", " match ip address prefix-list REMOTE", "exit"]
        for p in self.ports[n][:1 if is_edge else 2]:
            lines.append(f"interface {p.name}")
            if not is_edge:
                lines.append(f" ip address {p.cidr}")
            lines += [" ip ospf area 0.0.0.0"]
            if not is_edge and p.name == "eth1":
                lines.append(" ip ospf passive")
            else:
                lines += [" ip ospf network point-to-point", " ip ospf hello-interval 1",
                          " ip ospf dead-interval 4"]
            lines.append("exit")
        lines += ["router ospf", f" ospf router-id {self.ids[n]}"]
        if is_edge:
            lines.append(" redistribute bgp metric-type 1 route-map IMPORT-BGP")
        return "\n".join(lines + ["exit", "end", ""])

    def inspect_site(self, s, failed):
        peer = self.ids[s+"-lan"]
        adj = self.show(s, "show ip ospf neighbor")["neighbors"]
        expect(set(adj) == {peer} and adj[peer][0]["converged"] == "Full", s+" OSPF not ready")
        own = self.origins[s]
        destinations = self.ships if s == "hq" else ["hq"]
        if self.enterprise:
            destinations = destinations + list(LEAVES)
        table = self.show(s, "show bgp ipv4 unicast")["routes"]
        expected = {self.origins[n] for n in destinations} | {own}
        expect(set(table) == expected, f"{s}: BGP prefix set differs: {sorted(table)}")
        fib = json.loads(self.run(s, "ip", "-j", "-4", "route", "show"))
        routes = {r["dst"]: r for r in fib if r.get("protocol") in ("bgp", "ospf")}
        expect(set(routes) == expected and routes[own]["protocol"] == "ospf", f"{s}: FIB differs")
        selected = {}
        for dest in destinations:
            cidr = self.origins[dest]
            if s == "hq" and dest in LEAVES:
                via = next(p.ip for p, *_ in self.sessions[s] if p.node == dest)
                allowed = {via}
            else:
                affected = failed and (s == failed or dest == failed)
                paths = ("wan-b",) if affected else PROVIDERS
                allowed = {self.wans[s, w][1].ip for w in paths}
                via = self.wans[s, paths[0]][1].ip
            expect({p["peerId"] for p in table[cidr] if p["valid"]} == allowed,
                   f"{s} missing alternate path to {dest}")
            expect(routes[cidr].get("gateway") == via, f"{s} wrong next hop to {dest}")
            selected[cidr] = via
        return {"ospf_full": peer, "installed": selected, "advertised_lan": own}

    def check_sessions(self, n, failed):
        summary = self.show(n, "show bgp ipv4 unicast summary")["peers"]
        expected = {peer.ip for peer, *_ in self.sessions[n]
                    if not failed or {n, peer.node} != {failed, "wan-a"}}
        up = {ip for ip, record in summary.items() if record["state"] == "Established"}
        expect(up == expected, f"{n} session mismatch")
        return sorted(up)

    def sample(self, failed):
        sites = parallel(self.sites, lambda s: self.inspect_site(s, failed))
        sessions = parallel(self.asn, lambda n: self.check_sessions(n, failed))

        def probes(ship):
            results = {"hq": self.ping(ship, "hq"), "return": self.ping("hq", ship)}
            if self.enterprise:
                for leaf in LEAVES:
                    results[leaf] = self.ping(ship, leaf)
            if len(self.ships) > 1:
                neighbor = self.ships[(self.ships.index(ship)+1) % len(self.ships)]
                reply = self.run(ship+"-pc", "sh", "-c",
                                 'ping -q -c 2 -W 1 "$1"; test $? = 1', "probe", self.clients[neighbor])
                expect("2 packets transmitted, 0 packets received" in reply, "intership leak")
                results["denied_to_"+neighbor] = reply.splitlines()[-1]
            return results

        measured = parallel(self.ships, probes)
        usage = call("docker", "stats", "--no-stream", "--format", "{{.MemUsage}}",
                     *(self.prefix+n for n in self.ports), timeout=45).splitlines()
        expect(len(usage) == len(self.ports), "incomplete memory observation")
        return {"utc": stamp(), "sites": sites, "sessions": sessions,
                "data_plane": measured, "docker_stats_mib": round(sum(map(memory_mib, usage)), 2)}

    def exercise(self):
        resources = check_resources(len(self.ports))
        report = {"capacity": resources, "image": IMAGE, "ships": len(self.ships),
                  "dc": self.enterprise, "failed_ship": self.ships[-1]}
        victim = self.ships[-1]
        port = self.wans[victim, "wan-a"][0].name
        print("Capacity check passed:", resources, flush=True)
        with self:
            for phase, state in (("healthy", None), ("cut", "down"), ("recovered", "up")):
                if state:
                    self.run(victim, "ip", "link", "set", port, state)
                failed = victim if state == "down" else None
                report[phase] = wait_for(lambda: self.sample(failed), timeout=85)
                print(phase, "all site and endpoint checks passed", flush=True)
        expect(not self.state(), "nodes remain")
        report["remaining_nodes"] = 0
        name = "fleet" if self.enterprise else "wan"
        save(f"{name}-{len(self.ships)}", report)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--ships", type=int, choices=range(1, 6), default=1)
    parser.add_argument("--enterprise", action="store_true", help="add four DC switches and two clients")
    parser.add_argument("--mode", choices=("test", "plan", "down"), default="test")
    opts = parser.parse_args()
    lab = Fleet(opts.ships, opts.enterprise)
    if opts.mode == "plan":
        print(json.dumps({"nodes": sorted(lab.ports), "subnets": lab.origins, "links": len(lab.links)}))
    elif opts.mode == "down":
        lab.down()
    else:
        lab.exercise()
