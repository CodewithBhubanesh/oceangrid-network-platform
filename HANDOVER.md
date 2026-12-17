# OceanGrid handover · 17 December 2026

**Paused at the user's request.** Branch `codex/oceangrid-core`. Last verified implementation commit `5f79d32`. The subsequent pause commit preserves the seven unfinished files under monitor/ and the recovery notes. Nothing was published. Keep GitHub sign-in deferred.

## Runtime at pause

At 16:17 IST, Windows reported Ubuntu-24.04 **Stopped** on WSL2. The project's only Docker Engine is inside that distribution. **Zero OceanGrid containers running**. The last enterprise run restored the failed link, removed its lab, and recorded remaining_nodes = 0. The earlier lightweight and DC runs were also removed. No monitoring stack was launched. No live fault needs repair.

All eight JSON records in evidence/ are tracked. Ignored .run/ remains on disk with generated topology and configs, owner records, the cached Alpine package, inventory and six local FRR backup files. Those local files are deliberately excluded from Git. Do not delete them as part of recovery.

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

The following images were pulled into local Docker storage. No monitoring service has been tested.

| Image | Observed repository digest |
|---|---|
| prom/prometheus:v3.17.0 | sha256:a6f2ddb4d32d78318cb4b13444db5bc15121785be19b74599ae1067a9a20761c |
| prom/alertmanager:v0.35.1 | sha256:4e3d029e69c7f61dd53a2b31a3dc427a2b81736cffca185c0854075e07969e36 |
| grafana/grafana:13.4.0 | sha256:0dcf4655bb133fe9f477dadc16c89b28d3da234b4598221ea693c391ac0d68b2 |

Unverified files are monitor/prometheus.yml, monitor/rules.yml, monitor/alertmanager.yml, monitor/exporter.py, monitor/dashboards/ship.json, monitor/provisioning/dashboards/ocean.yml and monitor/provisioning/datasources/ocean.yml.

**Blocker for live metrics:** the exporter only serves /samples/metrics on loopback port 9112. No collector writes that file and no lifecycle runner starts the services. Prometheus, Grafana and Alertmanager are configured to use loopback. They need a shared isolated network namespace. No credentials, public ports, external alert delivery, host networking or Docker socket mounts are required. No unresolved routing failure. Phases 9–16 have not started.

## Exact next commands after authorization to resume

Use the Ubuntu WSL terminal in the Git root. Keep it open through any live run. These are pending checks, not results.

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
