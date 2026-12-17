# Packet path and address plan

```text
                                     +-- wan-a AS65101 --+
ship-pc -- ship-lan -- ship-edge ----+                   +---- hq-edge -- hq-lan -- hq-pc
                                     +-- wan-b AS65102 --+
          OSPF area 0    AS65001          eBGP                AS65000   OSPF area 0
```

Each site is an independent OSPF domain. Only the access router attaches to the client LAN. The edge learns it over a point-to-point adjacency and originates that exact prefix into eBGP with network import checking. A site only admits the other site's authorized LAN. Each provider accepts only the respective origin and exports only to the opposite site. The two edges prefer A by local preference 200 over 100 on B. Each edge redistributes only the remote LAN into its own OSPF domain. No default route on routers and no transit between providers via a customer.

| Allocation | Rule |
|---|---|
| Site S | Ships 1–5, HQ 100, DC 110. IPv4 10.S.0.0/16, private AS 65000+S for ships, 65000 at HQ. Reserve AS 65200–65299 for DC |
| Services | 10.S.V.0/24 for VLAN V, gateway .1, test client .10. Passenger 10, crew 20, administration 30, billing 40, IT 50. Start with IT |
| IPv6 plan | fd71:6f67:S:V::/64 using site and VLAN labels as hex digits, gateway ::1 |
| Site uplinks | 10.253.0.0/31 ship, 10.253.0.2/31 HQ. Edge uses even, access odd |
| WAN A | 10.254.0.0/31 ship and 10.254.0.2/31 HQ |
| WAN B | 10.254.0.4/31 ship and 10.254.0.6/31 HQ |
| Expansion | Additional ships reserve separate /28 blocks in 10.254.0.0/16 and 10.253.0.0/16. Reserve 10.252.0.0/16 for DC fabrics and 10.255.0.0/16 for router IDs |

The site edge always holds the even WAN address. The providers hold odd addresses. Router IDs are identifiers, never advertised as client space. The ship-side A link is the primary fault domain. There is one edge and one access router per site, so neither chassis redundancy nor a measured maritime circuit is implied.

## Segmented access profile

The access-to-client veth is an 802.1Q trunk. Each site uses a single tagged endpoint namespace for resource efficiency. VLANs 10, 20, 30 and 40 have independent Linux VRFs with tables 1010 through 1040 on clients and routers. The client may reach its own dual-stack gateway. A router-side unreachable default stops fallback, and ingress flower filters block other destinations before Linux's local routing rule. IPv6 neighbor discovery remains allowed. These are controlled lab endpoints, not hostile-tenant isolation.

Tagged VLAN 50 uses the default routing table. Only its IPv4 /24 reaches OSPF and eBGP. Per-site dnsmasq provides an IT lease and local records for ship.it.og.test and hq.it.og.test with upstream resolution disabled. Static local IPv6 uses the address plan above. The passenger egress token bucket on each access router is configured at 10 Mbit/s. The test checks the configured rate and packet counter, not achieved throughput.

## Standalone DC

Two spines share AS 65200. Leaves 1 and 2 use AS 65201 and 65202 and originate 10.110.1.0/24 and 10.110.2.0/24. Four point-to-point /31 links start at 10.252.0.0. Each leaf allows only the other service subnet inbound and its own outbound. Equal AS paths plus maximum-paths 2 install two kernel next hops. This is a routed underlay without EVPN or VXLAN.

## Fleet allocation

Ship i takes offset 16 × (i−1) and HQ takes 2. Access /31s start at 10.253.0.offset. A and B point-to-point links use 10.254.0.offset and offset + 4. All sites have an OSPF access router, endpoint and a dual-connected edge. Each provider only accepts the five specific client prefixes from their respective ship sessions. HQ originates its own LAN and relays the two DC prefixes. Ships see no other ships. For the enterprise mode, HQ peers with both DC leaves on 10.252.0.8/31 and 10.252.0.10/31. Exact allowlists prevent transit between leaves via HQ. A single DC-to-HQ link per leaf remains a failure domain.

## Monitoring boundary
A host sampler may read only owned lab nodes. A separate shared loopback namespace carries the exporter, Prometheus, Grafana and Alertmanager. No Docker socket in monitoring containers. Expose only read-only results to the operator.

lab/monitor.py samples the ship-edge FIB, BGP peer state, RX/TX bytes and ship-to-HQ ICMP. An atomic file connects the runner to monitor/exporter.py. The four monitoring containers share only loopback. Grafana queries Prometheus. Alertmanager receives local alerts. lab/dashboard.py publishes a separate read-only operator view at 127.0.0.1:8765, with no Docker controls in HTTP. dashboard.html embeds a measured offline recording.

## Local status API
lab/collect.py owns the disposable lightweight lab and reads real probes, edge routing, Prometheus, Grafana health and Alertmanager. lab/history.py writes observations and incident transitions transactionally to SQLite. lab/backend.py serves viewer requests on loopback in a separate process. An explicitly armed operator can start one fixed collector subprocess via lab/control.py. Health is sampled at intervals. Incident times denote the collector's observation of an alert state.

## Console
FastAPI serves the compiled React application at / and hashed assets under /assets. The browser polls /api/status every 2.2 seconds and fetches details when the run or sample changes. Local bundles require no remote tiles or externally hosted scripts. The browser cannot access the Docker socket. Five-ship and ECMP recordings are independent of the local live single-ship history. The original offline viewer remains available.

## Component and control boundaries

```mermaid
flowchart LR
  UI[Local React viewer] -->|GET| API[FastAPI]
  UI -->|Confirmed one-shot POST| Gate[Operator gate]
  Gate -->|Fixed drill| Runner[Collector]
  Runner -->|Owned veth lab| FRR[FRR and endpoints]
  Runner -->|Atomic samples| Exporter
  Exporter --> Prometheus
  Prometheus --> Grafana
  Prometheus --> Alertmanager
  Alertmanager --> Runner
  Runner --> History[(SQLite)]
  API --> History
  API --> Rules[Diagnosis rules]
  Rules --> History
```

```mermaid
flowchart TB
  Fleet[Ships 1 to 5] --> A[WAN A]
  Fleet --> B[WAN B]
  A --> HQ
  B --> HQ
  HQ --> L1[Leaf 1]
  HQ --> L2[Leaf 2]
  L1 --> S1[Spine 1]
  L1 --> S2[Spine 2]
  L2 --> S1
  L2 --> S2
```

The second diagram describes enterprise mode. The independent six-node ECMP exercise omits HQ and the ships. The live sampler instruments the eight-node profile.
