# OceanGrid – Intelligent Maritime Network Automation and Reliability Platform

**v1.0 · Local portfolio foundation** · [Release report](RELEASE.md) · [Five-minute demo](DEMO.md) · [Technical presentation](PRESENTATION.md) · [Architecture and IP plan](ARCHITECTURE.md) · [Test results](TEST_RESULTS.md) · [V2 backlog](FUTURE_FEATURES.md)

![Five-vessel replay with dual WAN status](docs/screenshots/fleet.png)

What happens to traffic between a ship and headquarters when its primary carrier fails? OceanGrid cuts a real virtual Ethernet link, observes both routing tables and counts missed packets in both directions. It runs on one laptop with FRRouting, Containerlab and Python.

## Quick start

Use Ubuntu 24.04 on x86-64 with Python 3.12, venv, Node.js and npm. No Docker or account is required to explore the viewer with the bundled recordings. From a fresh checkout run the following, skipping any existing environment setup.

```bash
python3 -m venv ~/.venvs/oceangrid-api
~/.venvs/oceangrid-api/bin/python -m pip install -r requirements-api.txt
bash scripts/oceangrid.sh build
bash scripts/oceangrid.sh test
bash scripts/oceangrid.sh start
```

Open [the console](http://127.0.0.1:8766/) and choose **Play failover** for the recorded walkthrough. Stop the managed server from a second terminal with `bash scripts/oceangrid.sh stop`. Use `curl -fsS http://127.0.0.1:8766/healthz` for viewer health. On a Docker-equipped host, `bash scripts/oceangrid.sh status` also checks the lab. OCEANGRID_PORT and OCEANGRID_PYTHON override the default port and Python path.

The release was rehearsed from clean archives on a 16 GB Windows 11 WSL2 laptop. See [limits and troubleshooting](KNOWN_ISSUES.md) and [recovery instructions](HANDOVER.md).

## Operations console

FastAPI serves the production build in frontend/dist. No separate frontend server is needed. On the prepared machine use `bash scripts/oceangrid.sh start` from the Ubuntu Git root if the viewer is offline. The local build used Node 26.15.0 and npm 11.21.3. See [backend environment instructions](HANDOVER.md#day-2--automation-and-read-only-api).

### Five-minute walkthrough

1. Choose **Play failover** on Fleet overview. The recorded OG-05 uplink failure leaves the other four ships on WAN A. Check 18 → 17 → 18 sessions.
2. Open **Topology**. Select a vessel or provider. Use **Routing** to compare primary and backup next hops.
3. Step through **Data centre** to see each leaf uplink fail and recover independently.
4. Under **Performance** select a drill or the built-in WAN replay. **Inventory** shows each device's recorded or live state. **Incidents** links each stored alert to its telemetry. Marking a review is local to this browser.
5. In **Configurations**, compare the preference change and six restored hashes. Expand the hash comparison to see the exact change.

The map uses illustrative positions and logical routes. The fleet and DC are recorded lab measurements. For a real single-ship demo, start with no other lab deployed. Run `~/.venvs/oceangrid-api/bin/python lab/collect.py --drill` in another Ubuntu terminal and watch **Performance → Current lab**. This triggers one real laboratory link cut and automatic recovery. Use `--watch` instead for continuous observation without a deliberate fault. Stop watch with Ctrl+C. On a fresh machine a drill populates the local history. The default viewer cannot initiate changes. The [optional operator control](DEMO.md#optional-live-path) allows one guarded drill.

**[Open the original offline dashboard](dashboard.html)** locally in a browser and choose **Play incident**. It works offline. The timeline lets you inspect the selected path, BGP peers, probe loss and alerts at each checkpoint. A Git hosting preview may display the HTML source. Open the file from the checkout.

```text
 Ship IT ── OSPF ── Ship edge ──┬── WAN A · preferred ──┬── HQ edge ── OSPF ── HQ IT
                                └── WAN B · standby ────┘
                            eBGP                       eBGP
```

Both edges prefer A by local preference. When A withdraws the route, B carries traffic without a test-injected route. Both carriers share the same physical host. These timings include polling, Docker and local scheduling.

| Check | Observed result |
|---|---|
| [Tagged failover](evidence/release-network/segmented-regression.json) | Both FIBs on B after 696.0 ms, back on A after 1708.6 ms. 99/100 replies each way during cut and 100/100 during restoration |
| [Access policy](TEST_RESULTS.md) | Five zones at both sites. 66 allowed probes and 264 denials as expected across A → B → A. Earlier counter caveats are in TEST_RESULTS.md |
| [Live monitoring](evidence/release-drill.json) | Grafana returned eight panels and a probe value of 1. Alertmanager fired PrimaryWanLost and cleared it |
| [Data centre](evidence/release-network/fabric.json) | Two equal paths, one surviving path, then two again |
| [Fleet deployment](evidence/release-network/fleet-5.json) | Five ships plus HQ and data centre, 26 nodes. Only ship 5 switched WAN |

## Standalone WAN viewer and lab dependencies

Use the Git root in an open Ubuntu 24.04 WSL2 terminal. The tested versions are Containerlab 0.83.0, native Docker 29.10.2 and FRR 10.7.1 on x86-64. Use Python 3.12 with PyYAML and Jinja2. Activate the prepared API venv if system Python lacks them. Live profiles require native Docker Engine, Containerlab, veth, VRF, VLAN, clsact, flower and TBF support. The scoped change drill also requires Ansible Core (tested with 2.21.7). Docker and clab_admins membership grant effective root privileges. Use a dedicated lab environment. All experiment interfaces are namespace-local. There is no management bridge, external lab uplink or published container port. The operator view binds only to host loopback.

```bash
# Check that the engine is available and no other lab is running
docker info --format '{{.ServerVersion}}'
python3 lab/og.py status
python3 -m unittest discover -s lab -p 'test_*.py'

# Only on an empty or incomplete image cache, fetch missing pinned images
PYTHONPATH=lab python3 -c 'from monitor import IMAGES; print(*IMAGES.values(), sep="\n")' |
while read -r image; do
  docker image inspect "$image" >/dev/null 2>&1 || docker pull "$image" || exit 1
done

python3 lab/dashboard.py --live
```

Open **http://127.0.0.1:8765/** promptly. The page labels the archive while starting, follows the live drill, then keeps the completed timeline for review. Watch A → B → A and check that the alert clears. The runner removes the eight network nodes and four monitoring containers after the drill. Press **Ctrl+C** to stop the viewer. Grafana stays inside the isolated monitoring namespace. The browser view is served by Python.

- `python3 lab/dashboard.py` serves the embedded recording without Docker.
- `python3 lab/monitor.py` runs the same live drill headlessly and writes `evidence/monitoring-rerun.json`.
- Live browser runs replace `evidence/dashboard-run.json`. The embedded baseline remains [monitoring.json](evidence/monitoring.json). After intentionally replacing that baseline, use `python3 lab/dashboard.py --export` and rerun tests.
- Use one lab at a time. Check [recovery and dependencies](HANDOVER.md) before restarting an interrupted run.

## Verify forwarding and isolation

```bash
bash lab/demo.sh
bash lab/demo.sh --segmented
```

Run one at a time. Each command checks offline invariants, starts eight nodes, verifies routing, cuts and restores A, writes JSON evidence, and removes its deployment. The segmented profile also downloads one pinned Alpine dnsmasq package on first use. It checks the hash and Alpine signature. The actual containers have no Internet path. Evidence filenames are reused on reruns. Git preserves the previous record.

## Automation and status API

[Day 2 instructions](HANDOVER.md#day-2--automation-and-read-only-api) cover standalone inventory, backups, configuration comparison and optional local HTTP monitoring. On the prepared machine run `~/.venvs/oceangrid-api/bin/python lab/backend.py` in Ubuntu. Read [network status](http://127.0.0.1:8766/api/status) and [incident history](http://127.0.0.1:8766/api/incidents). In a second terminal run `~/.venvs/oceangrid-api/bin/python lab/collect.py --watch` with no other lab running. Ctrl+C stops collection and removes the lab. The API labels retained measurements offline. See [live HTTP evidence](evidence/day2-api.json).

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

Read [the packet path](ARCHITECTURE.md), [recorded tests](TEST_RESULTS.md), [limitations](KNOWN_ISSUES.md), [the four-day plan](ROADMAP.md) and [full scope](PROJECT_SPEC.md). The environment is local and the company is fictional.

### Scoped change rehearsal

From a live segmented lab, after check.py, run `python3 lab/automation.py`. Requires system Jinja2 and an ansible-playbook on PATH or under ~/.venvs/oceangrid/bin. The Ansible inventory uses local Docker exec. No SSH keys or agent are needed. Inventory and six pre-change FRR configs go to .run, only checksums and scoped diagnostics to evidence/change.json. The exercise lowers the ship's preference for A and restores just that setting from backup in a finally block. A killed process can be recovered by a fresh deployment. Do not apply to real routers.

### Data centre

Run `python3 lab/fabric.py` for an independent six-node fabric. It tests both ECMP paths in the FIB, cuts one leaf uplink at a time toward each spine, validates the surviving route on each leaf, restores each link and removes the lab. `python3 lab/fabric.py --down` recovers a stopped run. See [the two-link test](evidence/day4/fabric.json).

### Fleet

```bash
python3 lab/fleet.py --ships 5 --enterprise --mode plan
python3 lab/fleet.py --ships 5 --enterprise
```

Choose one through five ships. Omitting --enterprise removes the DC. The default test deploys, checks all sites, cuts the highest-numbered ship's A link, verifies each route and probe, restores A, then tears down. On forced interruption use the same arguments with --mode down. The 26-node profile requires at least 4032 MiB available in Ubuntu and 2 GiB free on its filesystem. Check the Windows host disk separately. The enterprise test uses IT LANs, while the segmented profile exercises five tagged networks separately.

## Performance view and project resources

![Recorded WAN graphs in light mode](docs/screenshots/performance.png)

[Design decisions](DECISIONS.md) · [Roadmap](ROADMAP.md) · [Extension guide](EXTENSION_GUIDE.md) · [Next session](NEXT_SESSION.md) · [Licensing status](LICENSE.md) · [Third-party notices](THIRD_PARTY_NOTICES.md)

## Resume bullets

- Built a local FRRouting and Containerlab network with five simultaneously tested ships, HQ and a leaf-spine data centre. Verified 18 → 17 → 18 BGP sessions during controlled failover.
- Automated inventory, preflight and scoped rollback with Python, Ansible and Jinja2. Verified all six router configuration hashes after rollback.
- Integrated Prometheus, Grafana and Alertmanager with a FastAPI and React console that separates alert clearance from verified routing recovery. Validated 330 access-policy outcomes in a separate segmented lab.
