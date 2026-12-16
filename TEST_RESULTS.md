# Validation ledger

Phase 0 preflight confirmed Containerlab 0.83.0, Docker 29.10.2, Ubuntu's Python YAML module and the local FRR 10.7.1 image. Its isolated tool check found iproute2, ping, traceroute and vtysh. No network result yet.

## Lightweight routing

The first pre-convergence probe lost 2/2. A subsequent validation timed out when WSL restarted and the original containers lacked links. After specifying restart policy no, adding vtysh.conf to each router and waiting for the FIB, a destroy/deploy/check passed. [Baseline](evidence/baseline.json) contains eight-node IPv4 inventory, four established eBGP sessions checked at both ends, two Full OSPF adjacencies, permitted BGP tables, kernel next hops and five replies each way.
