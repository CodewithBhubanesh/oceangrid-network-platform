# OceanGrid

A small, real maritime routing lab for a ship and headquarters. Two simulated providers carry an IT subnet in each direction. Local preference chooses A. Cutting its ship-facing link forces BGP to withdraw the primary path. An independent probe stream records what the endpoints experience. No route is injected by the test.

## Reproduce from Ubuntu

Use the Git root in an open Ubuntu 24.04 WSL2 terminal. The tested versions are Containerlab 0.83.0, native Docker 29.10.2 and FRR 10.7.1 on x86-64. Use Ubuntu's system Python 3 with PyYAML. Docker and clab_admins membership grant effective root privileges. Use a dedicated lab environment. All experiment interfaces are namespace-local. There is no management bridge, external uplink, host port or cloud resource.

```bash
# Fetch once if absent. The installed image is reused by digest.
docker image inspect quay.io/frrouting/frr:10.7.1@sha256:e995beaa50fdc9edb35eadcfefa29b7f062cc06f2b812613789b68fa541554d2 >/dev/null 2>&1 ||
  docker pull quay.io/frrouting/frr:10.7.1@sha256:e995beaa50fdc9edb35eadcfefa29b7f062cc06f2b812613789b68fa541554d2

bash lab/demo.sh
bash lab/demo.sh --segmented
```

Run one at a time. Each command checks offline invariants, starts eight nodes, verifies routing, cuts and restores A, writes JSON evidence, and removes its deployment. The segmented profile also downloads one pinned Alpine dnsmasq package on first use. It checks the hash and Alpine signature. The actual containers have no Internet path. Evidence filenames are reused on reruns. Git preserves the previous record.

## Inspect a live lab

```bash
python3 lab/og.py up --segmented
python3 lab/check.py
docker exec clab-oglite-ship-edge vtysh -c 'show bgp ipv4 unicast'
docker exec clab-oglite-hq-edge vtysh -c 'show ip ospf neighbor'
python3 lab/segments.py
python3 lab/incident.py
python3 lab/og.py down
```

Keep Ubuntu open during a manual lab. Use `python3 lab/og.py status` to check ownership and state. A forced interrupt may leave A down. Use `python3 lab/og.py restore` to bring it up. For stale nodes after WSL shutdown or a partial deployment, run `python3 lab/og.py down` and deploy again. Preserve the ignored .run directory while deployed. The owner marker prevents adopting another deployment.

Read [the packet path](ARCHITECTURE.md), [recorded tests](TEST_RESULTS.md), [limitations](KNOWN_ISSUES.md) and [the roadmap](PROJECT_SPEC.md). The environment is local and the company is fictional.

### Scoped change rehearsal

From a live segmented lab, after check.py, run `python3 lab/automation.py`. Requires system Jinja2 and an ansible-playbook on PATH or under ~/.venvs/oceangrid/bin. The Ansible inventory uses local Docker exec. No SSH keys or agent are needed. Inventory and six pre-change FRR configs go to .run, only checksums and scoped diagnostics to evidence/change.json. The exercise lowers the ship's preference for A and restores just that setting from backup in a finally block. A killed process can be recovered by a fresh deployment. Do not apply to real routers.

### Data centre

Run `python3 lab/fabric.py` for an independent six-node fabric. It tests both ECMP paths in the FIB, cuts leaf1:eth2 toward spine1, validates the surviving route on each leaf, restores the link and removes the lab. `python3 lab/fabric.py --down` recovers a stopped run. See [fabric.json](evidence/fabric.json).

### Fleet

```bash
python3 lab/fleet.py --ships 5 --enterprise --mode plan
python3 lab/fleet.py --ships 5 --enterprise
```

Choose one through five ships. Omitting --enterprise removes the DC. The default test deploys, checks all sites, cuts the highest-numbered ship's A link, verifies each route and probe, restores A, then tears down. On forced interruption use the same arguments with --mode down. The 26-node profile requires at least 4032 MiB available in Ubuntu and 2 GiB free on its filesystem. Check the Windows host disk separately. The enterprise test uses IT LANs, while the segmented profile exercises five tagged networks separately.
