# OceanGrid · portable handover

OceanGrid is an intelligent maritime network automation and reliability portfolio for network engineering roles at Google, automation teams and cruise IT management. The maritime setting is fictional. Evidence comes from Linux network namespaces. No prior chat, account or GitHub login is needed.

## Delivery contract

Ship a repeatable local demo within four days of the recovery request. P0 is working routing, redundancy, isolation, Python automation, telemetry, a functional dashboard, evidence and documented lifecycle. P1 includes data centre, fleet, Ansible, rollback, incident handling and CI. Preserve the full phase 0–16 scope in PROJECT_SPEC.md. Long-term work includes telemetry history, FastAPI, PostgreSQL, WebSockets, RBAC, explainable incident correlation, React/TypeScript/Tailwind UI, support operations, disaster recovery, Windows integration, offline Google Cloud Terraform, quality gates, publication and interview materials. Defer optional EVPN, AI, effects, enterprise integration and learning content.

## Environment and layout

Windows 11 Home x64, Ryzen 7 7840HS, 16 GB RAM, WSL2 Ubuntu 24.04.5 with systemd. About 7.4 GiB available to the VM in total. No GPU requirement. Use one lab at a time. Zero purchases, no public endpoints, cloud applies, credential files or remote pushes. Use local Docker Engine 29.10.2 (Compose 5.8.1), Containerlab 0.83.0 and the FRR 10.7.1 image pinned by digest in lab/model.py. Native Linux Docker, no Desktop integration for this distro. The account needs effective docker and clab_admins membership, which are root-equivalent. Never use untrusted containers. No changes to unrelated networks or files.

Run from the Git root in Ubuntu. Use system Python 3.12, PyYAML 6.0.1 and Jinja2 3.1.2. The optional change drill uses Ansible Core 2.21.7 from PATH or ~/.venvs/oceangrid/bin. A new machine needs these dependencies, Linux veth, VRF, 802.1Q, clsact, flower and TBF support. Use the FRR pull command in README.md on an empty image cache. The tagged lab fetches a pinned signed Alpine dnsmasq package if needed. Do not reinstall a working environment.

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

## Recovery point

Branch codex/oceangrid-core. Initial checkpoint 5925e3f, last pre-interruption fleet code 5f79d32. Use git log -1 for the latest checkpoint. At recovery the tree was clean, no project containers were active, all eight evidence files parsed and the topology sizes matched. No unfinished files were discarded. GitHub deferred.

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

See TEST_RESULTS.md for measured values and known test limitations. Enterprise clients currently use IT LANs only. The tagged access regression is separate.

## Phase 8 work in progress

The following images were pulled into local Docker storage. The three monitoring images are present locally.

| Image | Observed repository digest |
|---|---|
| prom/prometheus:v3.17.0 | sha256:a6f2ddb4d32d78318cb4b13444db5bc15121785be19b74599ae1067a9a20761c |
| prom/alertmanager:v0.35.1 | sha256:4e3d029e69c7f61dd53a2b31a3dc427a2b81736cffca185c0854075e07969e36 |
| grafana/grafana:13.4.0 | sha256:0dcf4655bb133fe9f477dadc16c89b28d3da234b4598221ea693c391ac0d68b2 |

Recovery checks passed for all eight unit tests, Prometheus config and three rules, Alertmanager config and dashboard JSON syntax. Live sampling, stack startup and dashboard verification remain pending. monitor/exporter.py currently reads /samples/metrics only.

## Exact next commands for recovery

Use the Ubuntu WSL terminal in the Git root. Keep it open through any live run. Use these checks to confirm current state.

```bash
git status --short --branch
git log -1 --oneline
docker ps -a --filter 'name=^/clab-og' --format '{{.Names}} {{.State}}'
python3 -m unittest discover -s lab -p 'test_*.py'
docker run --rm --network none -v "$PWD/monitor:/config:ro" --entrypoint /bin/promtool prom/prometheus:v3.17.0 check config /config/prometheus.yml
docker run --rm --network none -v "$PWD/monitor:/config:ro" --entrypoint /bin/amtool prom/alertmanager:v0.35.1 check-config /config/alertmanager.yml
python3 -m json.tool monitor/dashboards/ship.json >/dev/null
```

Next implement a host-side sampler in lab/monitor.py using existing ownership checks, real ping, FRR state, FIB selections and interface byte counters. Publish atomic samples to a dedicated runtime directory. Start the monitoring namespace with network mode none, join sidecars to that namespace only, and keep data ephemeral. Verify real Prometheus queries, Grafana datasource and dashboard, and a PrimaryWanLost alert firing and resolving in Alertmanager during a guarded cut. Record genuine evidence. Reuse lab/incident.py and tear down owned resources in finally. Until the runner exists, do not claim monitoring results.
