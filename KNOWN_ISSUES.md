# Limits and unresolved issues

Two simulated providers share one WSL VM, CPU, clock and physical machine. Results cannot establish geographic redundancy or sea-link performance. Windows Python is separate from Ubuntu. Run lab commands in Ubuntu. See PROJECT_STATUS.md for current delivery status.

WSL can shut down after its last active client exits. Docker's default always-restart policy brought containers back without veth links. The lab now sets restart-policy no. Keep a WSL session open or use a single run. If stopped, use og.py down followed by up. Containerlab Linux nodes are privileged. Only run the pinned trusted image and reviewed config.
FRR on this WSL kernel logs unsupported link settings and disables MPLS. IPv4 unicast is tested. No MPLS dependency.

IPv6 is local to each test VLAN. The intersite dynamic path and IT lease service are IPv4. The same client namespace represents five trusted lab interfaces. Packet-filter checks cover ICMP reachability and the listed service transactions. They are not a general firewall certification. The tagged profile depends on WSL 802.1Q, VRF, clsact, flower and TBF support.

The change drill is scoped to one known policy and an in-memory FRR change. It does not automatically replay arbitrary backups or repair arbitrary drift. Unrelated changes cause the final digest check to fail.

The enterprise test models IT-only clients. It checks every ship's full route set, plus an intership ping ring, not an all-pairs ICMP matrix. The preflight uses Linux available memory and disk, not underlying Windows free disk or a hard workload reservation.

The collector and loopback stack were implemented and verified after recovery. Grafana's optional Internet plugin metadata check can log a failed lookup in the isolated namespace. The provisioned dashboard and datasource still worked. No external notification channel is configured.

The segmented recovery run matched all 330 probe outcomes. Aggregate drop counters advanced by 267 for 264 deliberate denials. Extra traffic was not attributed. Per-rule minimums held. Five-packet monitoring windows are sparse. Use incident.py for transition loss.

Live monitoring covers one ship. The console also includes recorded fleet and fabric runs. SQLite stores 2,000 samples locally and separate incident records. Prometheus data is ephemeral. A forced process kill can bypass cleanup. See HANDOVER.md for scoped recovery. Independent reproduction of the complete lab and persistent multi-user incident management remain outstanding.
Day 1 isolated IPv6 ingress counters now distinguish echo requests, router solicitations, MLDv2 reports and other drops. Four extra increments in the new run were router solicitations. Earlier aggregate-only records cannot identify packet types.

## Troubleshooting the release

| Symptom | Check and safe response |
|---|---|
| Root URL returns 404 | Build frontend/dist, then restart the viewer from the same checkout. GET /healthz must return 200. |
| Lab offline or /readyz 503 | Expected when stopped, stale or degraded. Check status, timestamps and /api/v1/telemetry. Start watch only with an empty lab. |
| Missing diagnosis or interface value | Legacy records lack some fields. Collect new observations. Never infer recovery from absent data. |
| Drill returns 401, 403 or 409 | Check the operator terminal, same-origin browser and existing deployments. Each arming allows one start. Keep phrases out of URLs and logs. |
| Missing backups | Only current .run/backups manifests are inspected. Use lab/automation.py backup in a verified lab. A recorded example remains in Configurations. |
| Docker inventory mismatch | Work in the original directory. Never prune or fabricate ownership. Follow HANDOVER.md. |
| Failure fetching dnsmasq | Check the pinned Alpine source and expected SHA. Never bypass integrity or signature checks. |

Single-user loopback lab only. Viewer clients can read fictional addressing and history. No shared sessions or external TLS endpoint. Never expose the service on a LAN. Stopping the web server cannot cancel a detached drill. Monitor the collector and confirm teardown.

No independent lab host, physical satellite or production cruise ship was tested. Hosted checks use Node 24 and run without Docker networking or browser interaction. The local build used Node 26. The eight-node lab, five-ship profile and standalone DC are separate. ECMP next hops do not prove equal flow distribution.
