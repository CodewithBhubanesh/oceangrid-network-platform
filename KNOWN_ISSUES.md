# Limits and unresolved issues

GitHub authentication is intentionally deferred. Two simulated providers share one WSL VM, CPU, clock and physical machine. Results cannot establish geographic redundancy or sea-link performance. Windows Python is separate from Ubuntu. Run lab commands in Ubuntu.

WSL can shut down after its last active client exits. Docker's default always-restart policy brought containers back without veth links. The lab now sets restart-policy no. Keep a WSL session open or use a single run. If stopped, use og.py down followed by up. Containerlab Linux nodes are privileged. Only run the pinned trusted image and reviewed config.
FRR on this WSL kernel logs unsupported link settings and disables MPLS. IPv4 unicast is tested. No MPLS dependency.

IPv6 is local to each test VLAN. The intersite dynamic path and IT lease service are IPv4. The same client namespace represents five trusted lab interfaces. Packet-filter checks cover ICMP reachability and the listed service transactions. They are not a general firewall certification. The tagged profile depends on WSL 802.1Q, VRF, clsact, flower and TBF support.

The change drill is scoped to one known policy and an in-memory FRR change. It does not automatically replay arbitrary backups or repair arbitrary drift. Unrelated changes cause the final digest check to fail.

The enterprise test models IT-only clients. It checks every ship's full route set, plus an intership ping ring, not an all-pairs ICMP matrix. The preflight uses Linux available memory and disk, not underlying Windows free disk or a hard workload reservation.

The collector and loopback stack were implemented and verified after recovery. Grafana's optional Internet plugin metadata check can log a failed lookup in the isolated namespace. The provisioned dashboard and datasource still worked. No external notification channel is configured.

The segmented recovery run matched all 330 probe outcomes. Aggregate drop counters advanced by 267 for 264 deliberate denials. Extra traffic was not attributed. Per-rule minimums held. Five-packet monitoring windows are sparse. Use incident.py for transition loss.

The dashboard covers one ship and one controlled failure. Telemetry history is ephemeral outside the JSON records. A forced process kill can bypass cleanup. See HANDOVER.md for scoped recovery. Hosted CI, a second host, and persistent multi-user incident management remain unverified or unfinished.
Day 1 isolated IPv6 ingress counters now distinguish echo requests, router solicitations, MLDv2 reports and other drops. Four extra increments in the new run were router solicitations. Earlier aggregate-only records cannot identify packet types.
