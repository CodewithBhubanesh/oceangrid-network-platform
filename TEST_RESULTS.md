# Validation ledger

## Private delivery and hosted verification

The original private upload at c3d816e matched local main. The remote annotated tag resolved to 39dc1fa. Every file in the 121-file delivery ZIP matched the GitHub tree by path and Git blob hash. The initial upload had zero Actions runs. The owner then authorized enabling the existing workflow. [Check the result for the exact main revision](NEXT_SESSION.md#hosted-checks). Earlier CI observations below describe the state when each lab test was recorded.

## Day 4 delivery audit

Read [the release report](RELEASE.md) for the measurements, screenshots and limits. The earlier runs below retain their original values. The latest independent rerun used the exact v1.0.0 tree. Results are in [evidence/day4](evidence/day4/). The clean build and the lab used separate copies so that the browser saw an empty database. The managed viewer at 8766 was left untouched.

To reproduce the engineering checks from the repository root in Ubuntu, start with no OceanGrid nodes or collectors. The following creates an isolated, disposable copy and keeps its outputs for review. Do not run two labs at once. The tagged lab may fetch the pinned dnsmasq APK if absent. Day 4 reused its cache.

```bash
(
  set -euo pipefail
  mkdir -p .run
  work=$(mktemp -d .run/audit.XXXXXX)
  echo "$work"
  git archive v1.0.0 | tar -x -C "$work"
  cd "$work"
  bash scripts/oceangrid.sh test
  python3 lab/automation.py generate --segmented
  python3 lab/og.py up --segmented
  trap 'python3 lab/og.py down' EXIT
  python3 lab/check.py
  python3 lab/incident.py --name regression
  python3 lab/automation.py rehearse
  python3 lab/og.py down
  trap - EXIT
  python3 lab/fabric.py
  ~/.venvs/oceangrid-api/bin/python lab/verify_release.py
  python3 lab/fleet.py --ships 5 --enterprise
  bash scripts/oceangrid.sh status
)
```

The recorded drill used an isolated HTTP server and a temporary operator capability. Both plan variants were generated twice with identical outputs per profile. The final monitoring deployment used the untagged profile. Its six rendered files matched that plan. The tagged plan intentionally uses eth1.50 on access routers. See [browser steps](DEMO.md#automated-browser-check). Use a second clean archive for the empty-history check and the same OCEANGRID_PORT for the server, browser test and shutdown.

## Earlier measurements

Phase 0 preflight confirmed Containerlab 0.83.0, Docker 29.10.2, Ubuntu's Python YAML module and the local FRR 10.7.1 image. Its isolated tool check found iproute2, ping, traceroute and vtysh. No network result yet.

## Lightweight routing

The first pre-convergence probe lost 2/2. A subsequent validation timed out when WSL restarted and the original containers lacked links. After specifying restart policy no, adding vtysh.conf to each router and waiting for the FIB, a destroy/deploy/check passed. [Baseline](evidence/baseline.json) contains eight-node IPv4 inventory, four established eBGP sessions checked at both ends, two Full OSPF adjacencies, permitted BGP tables, kernel next hops and five replies each way.

## Provider A carrier failure and recovery

| Evidence | Command start to both FIBs on B | Back on A | Cut loss each way | Restore loss each way |
|---|---:|---:|---:|---:|
| [First run](evidence/incident.json) | 1081.2 ms | 2152.9 ms | 1/100 | 0/100 |
| [Cold regression](evidence/regression.json) | 797.4 ms | 2193.4 ms | 1/100 | 0/100 |

Each timestamp is an observation including the Docker command, polling and scheduling, not a measurement of exact downtime. BusyBox ping requested 100 ms spacing. Each stable phase also passed five probes per direction and a 25-packet burst checked against both WAN receive counters. Four eBGP sessions became three and returned to four. No static route was inserted. Five offline tests passed including forced verification failure with link restoration.

## Tagged access

A first negative test unexpectedly reached the IT gateway from passenger IPv4. The Linux local table took precedence over VRF lookup. Ingress policy fixed it. The [segmented regression](evidence/segmented-regression.json) recorded 55 tests per site per state (A, B, A). All 66 allowed probes replied. The 264 expected denials matched 264 measured ingress drops. Each state validated the two DHCP leases, local DNS A answers, VLAN and VRF bindings, and 10 additional replies counted in each passenger queue. [Address and control-plane evidence](evidence/tagged.json).

With tags, both FIBs were observed on B after 1075.8 ms and A after 2161.3 ms. Each direction missed one of 100 during the cut and none during restoration. The clean demo removed the deployment.

## Controlled drift

[Change evidence](evidence/change.json) shows four Ansible checks on each of six routers, no preflight changes or failures, and a 200 to 80 local preference change on ship-edge. The ship FIB selected 10.254.0.5 via eth3. Restoring the backed-up preference returned both edges to A. All six SHA-256 hashes matched their original running configs and the same snapshot routine retested both directions.

## Standalone DC

[Fabric evidence](evidence/fabric.json) shows two equal weight-1 kernel next hops on each leaf, only spine2 while leaf1:eth2 was down, and two paths again on restoration. Client ping passed 5/5 in both directions at all three stable checkpoints. The test validated all 30 replies and removed all six nodes. No claim is made about packet loss during convergence or per-flow traffic distribution.

## Fleet gate

[Five ships](evidence/fleet-5.json) used 26 containers and 32 links. During the ship 5 cut the established eBGP count moved 18 → 17 → 18. HQ's ship 5 route moved 10.254.0.3 → 10.254.0.7 → 10.254.0.3. All other ships stayed on A. The three stable checkpoints yielded 300/300 intended ICMP replies, plus 30/30 unanswered intership probes in a directed ring. Every ship's full BGP and FIB prefix sets excluded every other ship. The three Docker memory samples totaled 453.40, 454.88 and 453.80 MiB respectively. These are per-checkpoint sums, not peak usage or total VM cost. Eight offline tests passed, including generation of all ten size/profile combinations, overlap detection and refusal below resource limits.

## Pause checkpoint · 17 December 2026

Last verified run is [fleet-5.json](evidence/fleet-5.json) at commit 5f79d32, with remaining_nodes = 0. At pause Windows reported the Ubuntu WSL2 distribution stopped. No incident was left active. The eight existing evidence files were retained. Prometheus, Alertmanager and Grafana image pulls completed. No phase 8 syntax, integration, telemetry, alert or dashboard test has been executed. The seven draft files are explicitly unverified. No new lab tests were run during the checkpoint.

## Recovery at 5925e3f
Rechecked the eight tracked JSON records including the six-node ECMP record. Topology files described 8, 6 and 26 isolated nodes. Eight unit tests passed. promtool accepted the scrape config and all three rules. amtool accepted the local receiver. Dashboard JSON parsed. Syntax checks alone do not demonstrate runtime behavior.

## Recovery live runs

[Fresh fabric](evidence/fabric-recovery.json) independently repeated the leaf1 uplink cut, 2 → 1 → 2 installed paths on both leaves and checked five replies each direction in all three states. Zero DC nodes remained. The original fabric.json was preserved.

[Monitoring drill](evidence/monitoring.json) saved actual 5-packet samples, BGP peer status, selected route, counter values and UTC observations. Prometheus returned WAN A → B → A. Alertmanager returned no active primary alert → PrimaryWanLost → cleared. Grafana 13.4.0 returned the provisioned eight-panel dashboard and a live probe value of 1 through its datasource. Both stable ICMP checks passed. Zero lab and monitoring containers remained. These are sampled observations, not a lossless capture of convergence.

## Browser drill

[Second monitoring run](evidence/dashboard-run.json) completed with seven samples and zero remaining containers. In a Windows browser the local page followed WAN A, WAN B with PrimaryWanLost, then WAN A with no active alerts. The page showed completion after teardown. The embedded offline recording comes from monitoring.json. The browser exposed no control to cut a link.

## Clean segmented rehearsal · c3d4a3c

Deployed from a fresh git archive with no generated state, using the installed Docker images. `bash lab/demo.sh --segmented` passed its eight tests, [routing checks](evidence/tagged-recovery.json) and [segmented incident](evidence/segmented-recovery.json). Both FIBs observed on B after 1076.0 ms and back on A after 2119.6 ms. Each direction received 99/100 during cut and 100/100 during restoration. Across both sites and all three states, 66 allowed replies and 264 expected denials matched the matrix. Aggregate ingress counters advanced by 267 (three more than denied probes). Cause of the extra increments is unknown. Counters include all matching traffic. Each rule met the minimum. Teardown completed and no project containers remained.

Added six offline checks for probe math, loss, malformed output, Grafana readiness, transitions and embedded replay fidelity. All 14 passed in Ubuntu. Workflow YAML parsed locally. Hosted CI has not run.

## Monitoring release rehearsal · 724ad71

In a second clean archive, all 14 tests passed and dashboard export reproduced the exact HTML checksum. [Headless rerun](evidence/monitoring-recovery.json) recorded seven sample windows, the expected A → B → A and clear → PrimaryWanLost → clear sequence, eight Grafana panels and live probe value 1. The runner reported zero containers remaining. Docker independently listed zero project names. Both archive tests reused this host's installed tools and cached Docker images. No second machine was tested.

## Day 1 · fleet and DC

[Five ships, HQ and DC](evidence/day1-fleet-5.json) ran in 26 containers. Six site OSPF adjacencies were Full at all three checkpoints. BGP sessions went 18 → 17 → 18. Only the ship 5 path moved to B. Received 300/300 permitted replies, with 30/30 probes denied on the intership ring. Observed container memory totals ranged from 452.35 to 455.46 MiB.

[Standalone ECMP](evidence/day1-fabric.json) cut leaf1 eth2 and eth3 separately, restoring each before proceeding. Each leaf had 2 → 1 → 2 → 1 → 2 equal-weight next hops with the expected BGP peers. Stable bidirectional probes passed 50/50 across five checkpoints. No claim about transient DC loss or flow distribution. Both labs reported zero nodes after teardown.

## Day 1 · dual WAN and segmentation

Ran the [untagged](evidence/day1-baseline.json) and [tagged](evidence/day1-tagged.json) eight-node topologies with Containerlab 0.83.0 and FRR 10.7.1_git. Checked addresses, config syntax, OSPF-learned LANs, BGP prefix filters, AS paths, preferences and next hops. At all stable checkpoints both OSPF adjacencies were Full. eBGP sessions went 4 → 3 → 4. Each profile passed 30/30 endpoint pings and 75/75 burst probes with WAN receive counters confirming A → B → A.

| Drill | FIB to B | BGP to B | FIB to A | BGP to A | Cut / restore received per direction |
|---|---:|---:|---:|---:|---|
| [Untagged](evidence/day1-regression.json) | 697.3 ms | 1213.7 ms | 1707.1 ms | 1765.7 ms | 99/100 and 100/100 |
| [Tagged](evidence/day1-segmented-regression.json) | 731.2 ms | 1025.8 ms | 1805.6 ms | 2096.3 ms | 99/100 and 100/100 |

Times start at the ship-edge eth2 link command. Independent polls finish when both Linux forwarding tables or both FRR peer and route checks match. Polling, Docker and scheduling overhead differ. The readings cannot establish the order of internal protocol changes or exact downtime.

All 66 allowed and 264 denied outcomes matched across five zones, two sites and three states. Counters advanced 268 times, including four IPv6 router solicitations identified separately from echo requests. This accounts for the current difference only. DHCP, DNS, VRF bindings and passenger queue checks passed. Both deployments removed. Final offline suite passed 16/16.

## Day 1 pause · 17 December 2026, 11:17 UTC

Six Day 1 JSON files tracked across a8c1089 and f57b74f. Docker inventory including stopped containers returned zero OceanGrid entries. No tests or deployments started during checkpointing. The last offline result was 16/16. Ansible rollback and monitoring retain earlier evidence only. Hosted CI and a second machine remain unverified.

## Day 2 · automation

[Network check](evidence/day2-tagged.json) verified eight owned nodes, OSPF, BGP and forwarding. Both sites passed 55 baseline policy probes each. [Initial rehearsal](evidence/day2-change.json) passed. [Extended rehearsal](evidence/day2-automation.json) verified six Ansible targets, changed only ship-edge (preference 200 → 80) and restored all six running hashes. Standalone compare reported no differences before and after. Six generated files matched the deployment byte for byte. Both deployments removed. 19 offline tests passed.

## Day 2 · FastAPI drill

[Measured HTTP and routing record](evidence/day2-api.json) covers a live eight-node network and four monitoring containers. Inventory matched eight address plans. Grafana 13.4.0 served eight panels and a live value of 1 through Prometheus. During a controlled cut, WAN A → B → A matched Prometheus. Readiness returned 200 → 503 → 200. A 503 indicated degraded redundancy while B forwarded. PrimaryWanLost opened on B and resolved once on A. The SQLite log retained five samples and the incident through a loopback API server restart. Status was offline and readiness 503 after collection stopped. A POST to status returned 405. Inventory confirmed zero containers after teardown. 23 local unit tests passed.

## Day 2 · separate service processes

[Watch run](evidence/day2-watch.json) used the actual 127.0.0.1:8766 backend and a separate collector. With no live run, readiness returned 503. Two healthy WAN A samples were available across HTTP, with readiness 200. SIGINT stopped collection, removed all lab containers, preserved the earlier incident and returned readiness to 503. The API then stopped. Three HTTP contract tests covered empty history, method and Host restrictions, limits, run selection, stale and stopped samples. Together with 23 lab tests, 26 passed locally. Hosted CI has not run.

## Day 3 · device routing

[Live API drill](evidence/day3-api.json) checked all eight containers, four routers with BGP and four with OSPF. Verified primary → standby → primary, incident persistence, server restart and teardown.

## Day 3 · production console

React and TypeScript built with Vite. 23 offline and four HTTP tests passed locally including static asset isolation. CI now builds before tests. Hosted execution remains unverified.

In the in-app browser checked 1366 × 820 desktop and 320 × 670 mobile layouts, both themes, vessel details, topology, provider sessions, routing, timed playback, inventory search, review toggling, incident links, configuration snapshots and ECMP controls. No browser console errors observed. Mobile tables scroll internally. Fixed provider selection, the one-path label and alert-clear versus forwarding recovery reporting.

[Observed collector run 4](evidence/day3-console.json) records five windows. Browser showed healthy WAN A at 15:59:19 UTC, reachable WAN B with one of two ship-edge peers at 15:59:23, PrimaryWanLost at 15:59:27, alert clear while still on B at 15:59:33, then healthy A at 15:59:36. These are sample times. Recovery was verified only on the final healthy sample. Lab returned to offline and retained the recorded result. Zero lab and monitoring containers remained.

## Release gate 1

[Protected drill](evidence/release-drill.json) verified HTTP 401 without authorization, 202 on one operator request and 403 on reuse. Both WAN interfaces were measured. Primary link transitioned up → down → up. The rules tied PrimaryWanLost to observed link and BGP loss, and verified post-clearance forwarding. No nodes remained. Seven HTTP, migration and diagnosis tests passed.

## Release gate 2

A fresh archive of 6546d86 ran the segmented, rollback, fabric and five-ship exercises with no carried .run state. [Routing](evidence/release-network/tagged.json) and [segmented failover](evidence/release-network/segmented-regression.json) passed 66 allowed and 264 denied checks. Both FIBs observed B at 696.0 ms and A at 1708.6 ms, both BGP tables at 977.8 and 1787.1 ms respectively. Each direction received 99/100 on cut and 100/100 on restore. [Rollback](evidence/release-network/change.json) restored all six hashes. [Fabric](evidence/release-network/fabric.json) passed 2 → 1 → 2 → 1 → 2. [Fleet](evidence/release-network/fleet-5.json) ran 26 nodes simultaneously with 18 → 17 → 18 BGP sessions and 440.79–441.75 MiB of summed Docker memory readings. This excludes WSL and Docker overhead. No nodes remained.

The production viewer passed frontend/test-console.mjs in an ephemeral Edge profile. The test checked failover, provider and route details, both ECMP path counts, inventory, diagnosis, backups, viewer-only Settings, theme, graphs and mobile width. Screenshots saved under docs/screenshots/.

## Final v1 acceptance

| Release step | Local result |
|---|---|
| Network archive 6546d86 | Gate 2 passed. Active network, DC and fleet tests ran sequentially. See evidence/release-network/. |
| Clean UI archive 1fe73c0 | No prior runtime database or node_modules. Reused installed API venv and cached npm packages. pip check passed. Locked npm install added 29 packages inside the fresh archive. TypeScript and Vite built the console. |
| Automated tests in archive | 23 lab tests and 7 API, permission, diagnosis and migration tests passed. |
| Startup and shutdown | Managed viewer served the console on 8791. Health OK. New database empty and offline. Operator disabled. Managed stop completed and port closed. |
| Browser | Viewer test used local Microsoft Edge and an isolated profile. See [fleet](docs/screenshots/fleet.png) and [performance](docs/screenshots/performance.png). |
| Artifact checks | Parsed 33 evidence JSON files and the workflow YAML. Verified local document links, PNG headers and all 78 master expansion requirements in FUTURE_FEATURES.md. |

Separate runs on the same WSL2 computer. Cached software and pinned images were reused. No pristine OS install, physical WAN, external GitHub Actions execution or public deployment is claimed. Vite ignored client-only directives in two Lucide modules for the client build. The compiled browser test passed.
