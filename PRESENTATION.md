# OceanGrid technical interview

## Five-minute speaker script

Open the [walkthrough](DEMO.md) for the click sequence. Use the recorded path on a tight schedule. The numbers below refer to separate, named lab runs. Start a live drill only when time and an empty lab permit it.

| Clock | Screen | Suggested narration |
|---|---|---|
| 0:00–0:40 | Fleet | “A ship needs to reach headquarters even when its preferred carrier fails. My acceptance test is a packet getting through in both directions. This map is illustrative. The replay comes from five virtual ships running together with headquarters, two carriers and a data centre.” |
| 0:40–1:30 | Failover and topology | “Watch ship five change providers. There are 18 BGP sessions before the cut, 17 during the fault and 18 after restoration. The other four ships stay on A. In the separate single-ship test, OSPF carries each site's local routes. The edge filters prefixes and uses BGP local preference to choose A.” |
| 1:30–2:15 | Data centre | “Each leaf has two equal-cost routes. Removing one uplink leaves a route through the other spine. Restore it, then try the opposite uplink. The forwarding tables and stable probes show redundancy. This test doesn't measure load distribution or packets in flight during convergence.” |
| 2:15–3:15 | Performance and inventory | “Here is a recorded WAN trace. For precise measurements I use the [Day 4 report](RELEASE.md). Both edges had switched by the 766 ms observation. One out of 100 probes was missed in each direction. Restoring the preferred path took about 2.07 seconds, with all probes received through that transition. Traffic could still use B.” |
| 3:15–4:15 | Incidents | “The monitored run ties a down interface to the missing BGP peer. The collector records the incident and the dashboard explains affected services. Even when the alert clears, I wait for the preferred route, healthy peers and successful probes before marking recovery.” |
| 4:15–5:00 | Configurations | “I also deliberately changed routing policy. The automation detected drift, restored the backed-up preference, checked six running-configuration hashes and retested forwarding. All of this ran on one laptop. My next validation would repeat it on another host.” |

## Slide outline for a longer technical review

| Slide | Visual | Point to defend |
|---|---|---|
| 1. Can the ship reach shore? | [Fleet](docs/screenshots/fleet.png) | Define success and distinguish recordings from live observations. |
| 2. Follow a packet | [Address plan](ARCHITECTURE.md) | Trace ship IT VLAN 50 through OSPF, both provider options and HQ. |
| 3. Break the preferred path | [Transition record](evidence/day4/segmented-regression.json) | Compare kernel observations, BGP observations and packet loss. |
| 4. Enforce boundaries | [Policy probes](lab/segments.py) | Explain why a reachable allowed target is a necessary control for a denial test. |
| 5. Undo a policy mistake | [Configuration evidence](evidence/day4/change.json) | Compare exact before and after hashes and prove that forwarding recovered. |
| 6. Scale within budget | [Fabric](evidence/day4/fabric.json) and [fleet](evidence/day4/fleet-5.json) | Show separate failure domains and measured memory. |
| 7. Close an incident | [Console](docs/screenshots/performance.png) and [drill](evidence/day4/release-drill.json) | Distinguish an alert clear from a verified recovery. |
| 8. State the limits | [Known issues](KNOWN_ISSUES.md) and [roadmap](FUTURE_FEATURES.md) | Explain the single-host boundary and the next independent test. |

## Interview questions and answers

1. **Why use OSPF and eBGP together?** OSPF provides reachability within each site. eBGP crosses administrative boundaries and lets each customer edge filter routes and choose a provider independently.
2. **How do you prevent accidental transit?** Each export policy permits specific originated prefixes. Check the accepted and advertised route sets on both ends. A successful ping alone would miss a route leak.
3. **How do you know the backup carried packets?** Read the kernel route on each edge, send a known burst, then compare receive-counter changes on both providers. BGP establishment by itself cannot prove forwarding.
4. **Why can failback take longer with no loss?** B remains usable while A re-establishes. Polling observes the new preference after control-plane and scheduling delays. A route change time is different from an outage duration.
5. **What did the isolation bug teach you?** A router's local table could accept a gateway address before a VRF lookup. Ingress filtering blocks that path. Repeat allowed and denied probes on A, B and restored A.
6. **What if one failed probe is just a dead endpoint?** Check positive controls in the same phase and verify policy counters. A timeout alone is ambiguous. Negative coverage is limited to the tested traffic.
7. **How safe is rollback?** Only one reviewed FRR policy change is automatically reversed. The test compares all six hashes and checks the selected routes. Unrelated drift fails verification and requires review.
8. **Why restrict the API to loopback?** Docker administration is highly privileged. The default process is read-only. An operator must arm one fixed action. Shared deployment would need stronger identity, permissions, transport security and auditing.
9. **How would you prove physical redundancy?** Repeat failures on independently powered equipment and carriers, test one-way and upstream failures, and record application-level service continuity. All current nodes share a host.
10. **How would you expand monitoring?** Start with per-site identifiers, retention and collection budgets. Validate concurrent observations and stale data handling before enabling live fleet views.

The [README](README.md#resume-bullets) includes resume bullets. The larger interview and learning collections remain in [the expansion register](FUTURE_FEATURES.md).
