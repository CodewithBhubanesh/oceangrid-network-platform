# OceanGrid v1.0.0 · Day 4 release review

**Local acceptance passed.** The tagged application at `39dc1fa25ec9a67388dac711f0f3925945333c94` was exercised from two clean archives on the prepared WSL2 machine. No critical defect was observed. The delivery checkpoint adds evidence, screenshots and documentation after the immutable tag. See [project status](PROJECT_STATUS.md) for publication state.

## Run a five-minute demo

From the project root in Ubuntu, keep the serving terminal open. On a fresh checkout follow [Quick start](README.md#quick-start) first.

```bash
bash scripts/oceangrid.sh status
# Only if the console is offline
bash scripts/oceangrid.sh start
```

Open [the dashboard](http://127.0.0.1:8766/). Follow [the demo](DEMO.md) with [speaker notes and interview answers](PRESENTATION.md). The bundled replay works without deploying containers. A new checkout starts with empty local history.

```bash
# Optional second terminal, only when no OceanGrid lab is deployed
bash scripts/oceangrid.sh drill
# After the drill finishes, verify cleanup and shut down the managed viewer
bash scripts/oceangrid.sh status
bash scripts/oceangrid.sh stop
```

The drill creates an isolated single-ship lab and monitoring stack, cuts the virtual primary uplink, restores it and cleans up. Watch **Performance → Current lab**. The fleet and fabric views use recorded results.

## Acceptance evidence · 17 December 2026 UTC

| Area | Observation |
|---|---|
| [Routing](evidence/day4/tagged.json) | Eight nodes with Docker network mode none. OSPF Full at both sites. Four eBGP sessions, route filters and preferred next hops checked. |
| [Failover](evidence/day4/segmented-regression.json) | A → B → A. Four → three → four BGP sessions. All 25 packets in each stable burst returned. Provider receive counters confirmed the selected path. |
| Isolation | Two sites × 55 cases × three phases. All 66 expected replies and 264 expected denials matched. The run checked VRFs, VLANs, leases, DNS, drop counters and passenger shaping. |
| [Automation](evidence/day4/change.json) | Python inventory and Jinja2 generation, Ansible preflight, backup, controlled local preference change from 200 to 80, detected drift on ship-edge, restored preference, six identical hashes, zero remaining drift. |
| [Data centre](evidence/day4/fabric.json) | Two leaves and two spines. Each leaf had 2 → 1 → 2 → 1 → 2 next hops through two separate link cuts and restorations. Stable endpoint probes passed. |
| [Fleet](evidence/day4/fleet-5.json) | Five ships, HQ, providers and DC ran together in 26 containers. The ship-five cut produced 18 → 17 → 18 sessions. Each checkpoint passed site and endpoint checks. |
| [Operations](evidence/day4/release-drill.json) | Real local HTTP test returned 401 without authorization, 202 on the armed request and 403 on reuse. Interface samples were 1, 0, 0, 1, 1. Prometheus data reached the Grafana datasource with eight panels provisioned. Alertmanager observed PrimaryWanLost. Rules verified recovery after clearance. |
| Application | Clean build passed 23 lab and 7 API, migration and diagnosis tests. Eight versioned GET routes returned 200. New history was empty. Viewer mode disabled drills. The test server on port 8792 stopped and the port closed. |
| Browser | Edge passed the [integration script](frontend/test-console.mjs) with no captured page errors or HTTP failures. It checked replay, provider details, ECMP, inventory, diagnosis, backups, settings, theme, graphs and 375 px width. [Fleet](docs/screenshots/fleet.png) and [performance](docs/screenshots/performance.png) were captured from that build. The protected action was tested through HTTP. |
| Dependencies | Linux Python 3.12 environment passed pip check and matched all direct pins. Cached npm install from the lockfile, npm dependency tree, TypeScript and Vite passed with Node 26.15.0 and npm 11.21.3. Shell syntax and YAML parsing passed. Reused pinned images and a cached dnsmasq package. |

### Timing and resource limits

| Event | Both kernel tables observed | Both BGP tables observed | Probes received per direction |
|---|---:|---:|---:|
| Primary cut | 765.8 ms | 1084.5 ms | 99/100 |
| Primary restoration | 2073.7 ms | 2196.3 ms | 100/100 |

Elapsed times include the Docker command and polling. They bound when the states were observed. They do not measure exact downtime or establish protocol event order. Packet counts were measured independently.

[Resource samples](evidence/day4/resources.json) show 167.01 MiB and 1.61% summed Docker CPU for eight nodes at one routing checkpoint. The fleet recorded 440.62–441.37 MiB across three checkpoints. The test viewer used 53,944 KiB RSS after the browser run. These are separate samples, exclude host and Docker engine overhead and cannot establish peak demand. No project containers remained.

### Scope and release controls

- Use the reviewed, local lab only. Ownership labels, isolated networking, prefix filters and recovery checks constrain operations. Docker privileges are powerful. The API binds to loopback with viewer defaults and an optional single-use drill.
- The publication review scans reachable Git content, metadata and non-ignored files for common credential formats, secret assignments, sensitive filenames and personal paths without printing matches. A pattern scan cannot exclude every secret. Runtime history, backups, keys, captures, dependencies and build output stay outside Git.
- One prepared laptop was used. No physical carrier, second host or new OS installation was validated. Hosted CI only covers the build and offline tests. See [limits](KNOWN_ISSUES.md) and the [83-entry roadmap](FUTURE_FEATURES.md) for optional work.
- Reproduce the checks using [the test ledger](TEST_RESULTS.md#day-4-delivery-audit). Start future development on `codex/v2`. Keep the release tag fixed.
