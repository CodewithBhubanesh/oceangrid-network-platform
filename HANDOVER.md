# OceanGrid · portable handover

OceanGrid is an intelligent maritime network automation and reliability portfolio for network engineering roles at Google, automation teams and cruise IT management. The maritime setting is fictional. Evidence comes from Linux network namespaces. No prior chat, account or GitHub login is needed.

## Start here · v1.0.0 local foundation

**Day 4 delivery.** The immutable v1.0.0 tag at 39dc1fa contains the tested runtime. The delivery branch main adds [the release review](RELEASE.md), [presentation](PRESENTATION.md), new screenshots and [audit evidence](evidence/day4/). Use main for the full submission. The local codex/v2 branch begins from delivery, with the [future register](FUTURE_FEATURES.md) intact. Use `git switch codex/v2` only from a clean tree with no active deployment. In a new clone, create the branch from main if absent. Never move the stable tag or force-push a release.

The private GitHub target is `oceangrid-network-platform` on the verified owner's personal account. Authentication is per developer. Do not include account names, credential material, ignored runtime folders or generated backups in project memory. Check NEXT_SESSION.md for remote verification and workflow limits. Earlier notes about deferring GitHub describe prior milestones.

Use the repository itself as memory. Start with AGENTS.md, PROJECT_STATUS.md and NEXT_SESSION.md. Read [DEMO.md](DEMO.md) for the walkthrough and TEST_RESULTS.md for measurements. For a clean copy extract `git archive v1.0.0` into a new empty directory. Never overwrite an active deployment. Use `git show --no-patch v1.0.0` to identify the frozen commit.

Check `bash scripts/oceangrid.sh status` before starting anything. Follow README.md for a fresh setup. Use `bash scripts/oceangrid.sh start` for the viewer and `bash scripts/oceangrid.sh stop` in another terminal. Only the optional operator entrypoint accepts a temporary passphrase and enables POST /api/v1/drills for one fixed drill. Never run the CLI drill and the web drill concurrently. After a hard stop inspect the original .run markers and Docker inventory before attempting cleanup.

The laptop has a Ryzen 7 7840HS, 16 GB DDR5 and RTX 4050 Laptop GPU with 6 GB VRAM. The GPU is optional. Live multi-ship telemetry, shared identities, PostgreSQL, advanced networking, cloud and AI remain on the [v2 register](FUTURE_FEATURES.md). Read EXTENSION_GUIDE.md before extending. Earlier notes below describe the sequence of verified milestones.

## Delivery contract

Ship a repeatable local demo within four days of the recovery request. P0 is working routing, redundancy, isolation, Python automation, telemetry, a functional dashboard, evidence and documented lifecycle. P1 includes data centre, fleet, Ansible, rollback, incident handling and CI. Preserve the full phase 0–16 scope in PROJECT_SPEC.md. Long-term work includes telemetry history, FastAPI, PostgreSQL, WebSockets, RBAC, explainable incident correlation, React/TypeScript/Tailwind UI, support operations, disaster recovery, Windows integration, offline Google Cloud Terraform, quality gates, publication and interview materials. Defer optional EVPN, AI, effects, enterprise integration and learning content.

## Environment and layout

Windows 11 Home x64, Ryzen 7 7840HS, 16 GB RAM, WSL2 Ubuntu 24.04.5 with systemd. About 7.4 GiB available to the VM in total. No GPU requirement. Use one lab at a time. Zero purchases, no public endpoints, cloud applies, credential files or remote pushes. Use local Docker Engine 29.10.2 (Compose 5.8.1), Containerlab 0.83.0 and the FRR 10.7.1 image pinned by digest in lab/model.py. Native Linux Docker, no Desktop integration for this distro. The account needs effective docker and clab_admins membership, which are root-equivalent. Never use untrusted containers. No changes to unrelated networks or files.

Run from the Git root in Ubuntu. Use system Python 3.12, PyYAML 6.0.1 and Jinja2 3.1.2. The optional change drill uses Ansible Core 2.21.7 from PATH or ~/.venvs/oceangrid/bin. A new machine needs these dependencies, Linux veth, VRF, 802.1Q, clsact, flower and TBF support. Use the pinned image loop in README.md on an empty image cache. The tagged lab fetches a pinned signed Alpine dnsmasq package if needed. Do not reinstall a working environment.

- lab/model.py, boot.sh and og.py generate and manage the lightweight network. check.py and incident.py collect real FIB, BGP, OSPF and ICMP observations. zones.sh and segments.py implement and test policy.
- lab/automation.py and automation/ hold inventory generation, Jinja2 and Ansible. lab/bgp_lab.py, fabric.py and fleet.py implement the other profiles.
- monitor/ holds the telemetry stack. evidence/ holds tracked JSON. .run/ is disposable generated state only after teardown. It contains ownership markers and ignored backups. Do not commit it.
- Root Markdown files are the recovery record. ARCHITECTURE.md documents addressing and topology. TEST_RESULTS.md identifies evidence and limitations.

## Packet path and operating commands

Ship IT 10.1.50.0/24 → OSPF access and edge → eBGP WAN A (AS65101, preference 200) or B (AS65102, 100) → HQ edge and OSPF access → 10.100.50.0/24. Bidirectional allowlists restrict advertisements. Explicit veth links, no default management network. Cutting ship-edge eth2 must move both FIBs to B, then restore A. Tagged access uses four local VRFs plus IT, with IPv6 gateways, IT DHCP/DNS and passenger shaping. Enterprise connects up to five ships and a two-leaf/two-spine DC using IT LANs only.

```bash
# Choose one complete workflow, one at a time
bash lab/demo.sh
bash lab/demo.sh --segmented
python3 lab/fabric.py
python3 lab/fleet.py --ships 5 --enterprise
# Manual inspection and change rehearsal in a persistent Ubuntu shell
python3 lab/og.py up --segmented
python3 lab/check.py
python3 lab/automation.py
python3 lab/og.py down
```

WSL idle exit can remove veth links. Never trust container state alone. Run og.py status first. After a forced stop restore A with python3 lab/og.py restore if live, then use down and a fresh up. For DC use python3 lab/fabric.py --down. For fleet use the identical ship count/profile and --mode down. Never prune Docker. Prior failures included missing links after WSL idle, premature ping before convergence, and local IPv4 gateway leakage. Restart policy no, readiness checks and ingress ACLs addressed those. No claim of physical satellite performance or intersite IPv6.

## Day 3 · React console

The FastAPI root on 127.0.0.1:8766 serves frontend/dist when built before startup. Source, Vite config and lockfile live in frontend/. React 19, TypeScript 5 and Vite 7 compile local assets, including Inter, Lucide and Natural Earth geometry via world-atlas. On an empty checkout run `(cd frontend && npm ci --ignore-scripts && npm run build)`. On this machine use the existing build or `(cd frontend && npm run build)`. Start `~/.venvs/oceangrid-api/bin/python lab/backend.py` once. Check port 8766 before starting another server. See README.md for the five-minute demo. Legacy dashboard.html and port 8765 still work independently.

Fleet, topology, routing and DC use measured Day 1 JSON. Ship positions and routes on the map are illustrative. Inventory, history, incidents, configuration snapshots and Performance use GET endpoints. The collector reads container states, BGP peer states and OSPF routes each window. An alert clearing is independent of healthy path restoration. Incident reviews and theme selection persist in browser storage only. Day 3 used viewer-only HTTP. V1 adds the explicitly armed drill. No remote access.

Checkpoint f9e5da7 added routing observations and static hosting. Use `git log -1 -- frontend` for the UI checkpoint. The full trace observed in the browser is evidence/day3-console.json. All test deployments stopped. Keep .run/history.sqlite3 for local incident and run browsing.

## Day 2 · automation and read-only API

Use Ubuntu at the Git root. The existing API environment is `~/.venvs/oceangrid-api` (Python 3.12, FastAPI 0.168.1, Uvicorn 0.58.0). On a fresh machine only, use `python3 -m venv ~/.venvs/oceangrid-api` and `~/.venvs/oceangrid-api/bin/python -m pip install -r requirements-api.txt`. Keep the existing Ansible environment separate.

```bash
# Inventory, Ansible hosts and six FRR files in .run/plans/segmented
python3 lab/automation.py generate --segmented
# With a verified owned segmented lab only
id=$(python3 lab/automation.py backup)
python3 lab/automation.py compare "$id"
python3 lab/automation.py rehearse
python3 lab/automation.py compare "$id"
python3 lab/og.py down
```

Comparison exits 1 on drift. Manifests cover all six running configurations. The rehearsal changes only the ship's WAN A preference and verifies restoration. Full backups in .run/backups stay local. Never edit a manifest to force a match.

Use one collector at a time with no existing lab. Terminal 1 runs `~/.venvs/oceangrid-api/bin/python lab/backend.py`. Terminal 2 runs `~/.venvs/oceangrid-api/bin/python lab/collect.py --watch` for continuous sampling or `~/.venvs/oceangrid-api/bin/python lab/collect.py --drill` for one deliberate cut and recovery. Stop watch with Ctrl+C, wait for teardown, then stop the API. The existing dashboard remains independent. Avoid concurrent deployments. Use `~/.venvs/oceangrid-api/bin/python lab/verify_api.py` alone for an end-to-end HTTP drill that writes evidence/api-rerun.json.

GET http://127.0.0.1:8766/api/status for freshness, /api/devices for the startup inventory, /api/runs for config hashes and Grafana checks, /api/telemetry and /api/incidents for newest-first records with optional run_id and limit. /healthz checks the API and database. /readyz returns 200 only for a healthy current sample. /openapi.json lists the routes. These reads are local. Operator writes are restricted to the opt-in drill. Treat local clients as trusted.

Preserve .run/history.sqlite3 across sessions. It keeps the last 2,000 samples and separate run and incident records. Times are Unix seconds. Samples over 30 seconds old are stale. An unknown Alertmanager response cannot resolve an incident. A stopped run without a clear event leaves an unconfirmed incident. The earlier dashboard and monitor scripts do not populate this database. Keep the tracked JSON evidence for portability.

## Recovery point

Branch codex/oceangrid-core. Day 1 began at 35b69c6. Fleet and two-link ECMP checkpoint a8c1089. WAN checkpoint f57b74f is visible with `git log -1 --oneline -- evidence/day1-regression.json`. Initial checkpoint 5925e3f, last pre-interruption fleet code 5f79d32. Use git log -1 for the latest checkpoint. At recovery the tree was clean, no project containers were active, all eight evidence files parsed and the topology sizes matched. No unfinished files were discarded. GitHub deferred.

Day 2 resumed from e0cc0fa. See 89f2258 for automation and e7a23ad for the collector, SQLite history and API. Check git log -1 for the most recent verification checkpoint.

## Verified work

| Commit | Completed and observed |
|---|---|
| faf7870 | Architecture, addressing, permanent memory and phases 0–16 roadmap |
| 42b0e1f, 7d946ac | Eight isolated nodes, OSPF, dual-provider eBGP, filters, bidirectional forwarding |
| 14391b4 | Primary carrier cut, automatic backup path, timed loss and restoration on two runs |
| 4b1ebb7 | Five tagged zones on the lightweight profile, VRFs, ingress isolation, local IPv6, IT DHCP/DNS and passenger shaping |
| 3d97c0f | Ansible preflight, six backups, controlled Jinja2 preference drift and matching post-rollback hashes |
| 55ccbfc | Independent six-node eBGP fabric, ECMP 2 → 1 → 2 and teardown |
| 5f79d32 | One-to-five ship generator, memory/disk gates, five ships plus HQ and DC tested in 26 containers. Ship 5 alone changed WAN. All 300 positive and 30 negative probes matched expectations |
| 0468ba7 | Recovery audit and account-independent release plan |
| 54504e6 | New DC run, real WAN sampler, private metrics stack and alert verification |
| c3d4a3c | Browser drill and portable dashboard |
| 724ad71 | Tagged recovery evidence, 14 offline checks and local CI definition |

See TEST_RESULTS.md for measured values and known test limitations. Enterprise clients currently use IT LANs only. The tagged access regression is separate.

## Monitoring and operator view

Pinned image references are in lab/monitor.py. The exporter reuses the FRR image.

| Image | Observed repository digest |
|---|---|
| prom/prometheus:v3.17.0 | sha256:a6f2ddb4d32d78318cb4b13444db5bc15121785be19b74599ae1067a9a20761c |
| prom/alertmanager:v0.35.1 | sha256:4e3d029e69c7f61dd53a2b31a3dc427a2b81736cffca185c0854075e07969e36 |
| grafana/grafana:13.4.0 | sha256:0dcf4655bb133fe9f477dadc16c89b28d3da234b4598221ea693c391ac0d68b2 |

The Ubuntu runner reads FRR, the kernel forwarding table, interface byte counters and five-packet probe windows. It atomically replaces .run/samples/metrics. The exporter serves that file inside an isolated network namespace shared with Prometheus, Alertmanager and Grafana. No external receiver. The original port 8765 read-only HTTP view exposes only the page and /api/state on loopback. Grafana is checked by API and a datasource query from inside the namespace. The live browser is a separate Python and HTML implementation.

## Resume from this checkout

Use the Ubuntu WSL terminal at the Git root. Keep it open. Inspect local changes before rerunning commands that replace evidence. Stop if a lab is in use or ownership is unclear.

```bash
git status --short --branch
git log -5 --oneline
docker info --format '{{.ServerVersion}}'
docker ps -a --filter 'name=^/clab-og' --format '{{.Names}} {{.State}}'
docker ps -a --filter 'label=org.oceangrid.component=wan-monitor' --format '{{.Names}} {{.State}}'
python3 lab/og.py status
python3 -m unittest discover -s lab -p 'test_*.py'
```

If images are missing on a prepared Linux host, use the following once. An installed and running Docker Engine and Containerlab with trusted local permissions are prerequisites.

```bash
PYTHONPATH=lab python3 -c 'from monitor import IMAGES; print(*IMAGES.values(), sep="\n")' |
while read -r image; do
  docker image inspect "$image" >/dev/null 2>&1 || docker pull "$image" || exit 1
done
```

Open dashboard.html locally for an immediate recorded demo. For the live demo run `python3 lab/dashboard.py --live` and open http://127.0.0.1:8765/ while it starts. The drill automatically cuts and restores A. Wait for completion and container removal, then Ctrl+C stops the viewer. The latest browser run writes evidence/dashboard-run.json. Headless `python3 lab/monitor.py` writes evidence/monitoring-rerun.json. The offline page embeds evidence/monitoring.json. Use `python3 lab/dashboard.py --export` only to refresh that embedded record.

After unexpected termination, use the checks above in the exact deployment directory. Never transfer ownership markers, prune Docker or destroy unknown containers. If the lab is running, restore the link before teardown. If the runner is gone and orphaned monitors remain, confirm IDs, label and expected ogmon- names. Remove only confirmed orphan IDs using `docker rm -f <confirmed-id>` in order grafana, prometheus, alertmanager, exporter. Use `python3 lab/og.py down` for the owned lightweight topology. Confirm empty inventories. Git history preserves earlier sources and evidence. Compare with `git diff 5925e3f..HEAD --stat`. Save work before any recovery. Use a new archive of HEAD for clean verification instead of resetting the checkout.

## Acceptance and remaining work

- Day 1 core networking passed. Both WAN profiles independently timed FRR BGP tables and Linux FIB changes. Each lost 1/100 per direction on cut and zero on restore. All 330 policy probes matched. Four additional drops were identified as IPv6 router solicitations by the new counters. All four deployments removed, 16 offline tests passed. Use TEST_RESULTS.md and evidence/day1-*.json. No active core blocker.
- Earlier tagged rehearsal from c3d4a3c passed OSPF, BGP, bidirectional A → B → A, 66 allowed and 264 denied probes, DHCP, DNS, queue and cleanup. One of 100 packets in each direction was lost during cut, none during restore. Counters incremented three extra times in aggregate. No causal attribution for those increments.
- Day 1 DC tests cut each leaf1 uplink separately. Both leaves showed 2 → 1 → 2 → 1 → 2 paths and passed 50/50 stable probes. Five-ship enterprise rerun passed with 18 → 17 → 18 BGP sessions. See evidence/day1-fabric.json and evidence/day1-fleet-5.json. Day 2 also reverified scoped Ansible rollback.
- Three monitoring runs confirmed WAN A, PrimaryWanLost on B, then A with the alert cleared. The Windows browser followed one drill. A clean archive of 724ad71 passed 14 tests, reproduced the embedded page byte for byte and completed the headless drill. Zero project containers at handoff. See TEST_RESULTS.md for the JSON files.
- Release gate on any new host requires the above routing, segmentation, genuine alert and dashboard behavior, offline tests and clean shutdown. A fresh archive here reused installed dependencies and pinned images. Independent lab reproduction is outstanding. [Hosted checks](NEXT_SESSION.md#hosted-checks) cover the frontend build and offline tests only.
- Day 2 passed six-router comparison and rollback, API failover, alert persistence, continuous sampling and clean shutdown. See evidence/day2-*.json. No active deployment. Next use NEXT_SESSION.md.
- Remaining engineering includes shared incident acknowledgement, central logs, PostgreSQL, WebSockets and roles, live multi-ship collection and cross-host testing. Short-lived samples can miss convergence losses. Do not substitute them for incident.py. P2 remains deferred per ROADMAP.md. No remote CI run, push, cloud apply or GitHub login was attempted during recovery.

## Foundation gate 1

lab/control.py permits one authenticated fixed drill per explicitly armed server. Default is viewer. lab/diagnosis.py explains incidents using only associated measured windows. Existing GET paths still work alongside /api/v1. Local history now has a transactional schema version. Preserve .run/history.sqlite3.

## Foundation gate 2

Use bash scripts/oceangrid.sh start for the viewer or operator for a single guarded lab drill, and stop for a managed server. Settings shows control state. Incidents explains measured failures. Configuration backups lists integrity-checked local manifests.
