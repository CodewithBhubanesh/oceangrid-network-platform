# OceanGrid – Intelligent Maritime Network Automation and Reliability Platform

Intelligent Maritime Network Automation and Reliability Platform. Build a reproducible engineering portfolio for network reliability, network automation and cruise IT roles. Demonstrate packet forwarding, policy and recovery with real Linux network namespaces. The maritime scenario and addressing are fictional. Measurements come from the local lab.

## Identity and release tracks

v1.0 is the independently demonstrable local B.Tech and portfolio foundation. v2.0 retains advanced expansion and incomplete targets. The phase descriptions below are scope and acceptance goals. Use PROJECT_STATUS.md for delivered capability, FUTURE_FEATURES.md for gaps and EXTENSION_GUIDE.md for contracts.

Target roles include Google Network Implementation Engineer, Google Network Operation Engineer, Network Automation Engineer, Network Reliability Engineer, Cloud Network Engineer, Data Centre Network Engineer, Cruise Ship IT Officer, Cruise Ship Assistant IT Manager and Cruise Ship IT Manager.

## Operating contract

- Total budget zero. Windows 11 Home, 8 cores / 16 threads, 16 GB RAM, WSL2 Ubuntu 24.04, native Docker Engine, Containerlab, FRR, VS Code WSL. Prefer Linux CLI. Use the existing user virtual environment when needed. No mandatory GPU, cloud, SaaS or vendor appliance.
- Lightweight profile starts with one ship, HQ and two independent providers. Target under 2 GiB of container working memory. Enterprise profile is opt-in with five ships, HQ, a separate data centre and two shared providers. Measure before enabling additional services. Refuse insufficient headroom.
- Five trust zones per site (passenger, crew, administration, billing, IT). Separate management from customer traffic. No production connectivity, shared bridge, public ports or real credentials.
- Development gate for each phase is repeatable validation, a recorded failure mode and evidence. Prioritize phases 0–7. The local React UI is delivered. Defer extended learning material and speculative modules. GitHub intentionally deferred. No purchases or live cloud deployment.

## Complete roadmap and exit criteria

| Phase | Deliverable | Gate |
|---|---|---|
| 0 | Durable memory, structure, address plan, architecture and decisions | Can recover from files alone |
| 1 | One ship, HQ, Linux endpoints, access and FRR edge routers, dual provider links | All wired nodes boot in isolation with stable addressing |
| 2 | OSPF, eBGP, exact allowlists, redundant routes | Both directions forward, backup is present and unrelated prefixes stay out |
| 3 | Automatic convergence, recovery and incident harness | Take primary down, measure loss and path change, restore and verify preferred route |
| 4 | Five VLANs, VRFs, IPv6, DHCP, DNS, QoS and access policies | Positive and negative policy matrix on both paths, verify leases, DNS and queue counters |
| 5 | Python, Ansible, Jinja2, inventory, IPAM, generation, backups, drift, validation and rollback | Re-render deterministically, detect drift and restore a known-good lab after failure |
| 6 | Independent leaf-spine DC with eBGP, ECMP and redundant links, optional EVPN-VXLAN | Prove equal paths and service continuity on link loss |
| 7 | Configurable one-to-five ship topology generator, lightweight and enterprise deployment budgets | Uniqueness checks, resource preflight, named failure domains and five-site test |
| 8 | Prometheus, Grafana, Alertmanager, telemetry and logs | Capture availability, latency, jitter, loss, bandwidth and routing. Correlate a real outage with an alert |
| 9 | FastAPI, PostgreSQL, APIs, WebSockets, authentication and role-based permissions | Access-control tests and persisted events visible over an authorized stream |
| 10 | Explainable diagnosis from rules and event correlation, optional local AI | Trace diagnosis to evidence, confidence and corrective action on known and unknown failures |
| 11 | React, TypeScript and Tailwind dashboard with live topology, fleet, incidents, inventory, config history and analytics | End-to-end test from live event to rendered state |
| 12 | Cruise operations, Linux administration, asset management, helpdesk, backups, disaster recovery and Windows Server integration documentation | Walk through a simulated ticket and measured restore |
| 13 | Offline Google Cloud Terraform design for VPC, subnets, Cloud Router, NAT, VPN, IAM and monitoring | Validate without credentials, apply or billing |
| 14 | Integration, resource optimization, reliability, secure defaults and quality review | Repeat clean regression, measure overhead and document limitations |
| 15 | GitHub, CI/CD, setup, diagrams, professional docs and genuine screenshots | Publish only after permission. Verify clean checkout on a local runner first |
| 16 | 100 networking questions, 50 project questions, 25 practical exercises, 20 design questions, 10 demos and 30-day Hinglish roadmap | Check counts and reference tested project behavior |

## Four-day release scope
P0 requires reproducible start and stop, FRR/Containerlab, OSPF and BGP, verified dual WAN recovery, segmentation, Python automation, monitoring, a working dashboard, genuine evidence and professional README and local history. P1 retains ECMP, DC, generated fleet, backups, rollback, incidents, Ansible, dashboards and CI. P2 defers optional EVPN, language models, cloud expansion, extended learning, visual effects and enterprise integrations. The full roadmap above remains authoritative for long-term scope.
