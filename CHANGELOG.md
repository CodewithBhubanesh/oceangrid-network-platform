# Changelog

- Phase 0. Defined delivery gates, boundary, address plan, routing policies and recovery workflow.
- Phases 1–2. Generated isolated Containerlab links, FRR and endpoint startup, OSPF and filtered eBGP. Added ownership checks and verified a fresh baseline.
- Phase 3. Added guarded link cut, bidirectional loss measurement, FIB and provider counter validation, automatic recovery, offline tests and cold regression.
- Phase 4. Tagged segment option, kernel VRFs and ingress policy, DHCP/DNS, IPv6 gateway checks, passenger shaping and negative checks on both paths.
- Phase 5. Python-generated address inventory, local Ansible preflight, running backups, Jinja2 policy change, live drift verification and scoped rollback.
- Phase 6. Standalone leaf-spine eBGP, kernel ECMP and a six-node cut/restore/cleanup regression.
- Phase 7. Added one-to-five ship generation, optional attached DC, resource gates and a live 26-node regression with scoped memory accounting.
- Recovery. Audited Git, eight evidence records, stopped labs and seven phase 8 drafts. Added portable handover and a four-day delivery plan.
- Live monitoring. Added a real FRR and probe sampler, isolated Prometheus, local Alertmanager and Grafana lifecycle, alert recovery and fresh fabric evidence.
- Dashboard. Added a loopback live view, portable evidence replay and second monitored drill.
- Reproduced segmented failover from a clean archive and preserved earlier evidence. Added offline monitoring tests and a read-only CI workflow. Headless reruns now write monitoring-rerun.json to protect the demo snapshot.
- Release rehearsal. Verified byte-identical offline export and a third live monitoring drill from a clean local archive. Updated the demo guide, limits, test record, recovery commands and P1 queue.
- Day 1. Rechecked fleet routing and expanded DC testing to both leaf1 uplinks with exact peer checks and guaranteed link restoration on verification failure.
- Day 1 WAN. Measured both FRR and kernel route transitions, separated IPv6 control drops from denied probes and verified both eight-node profiles.
- Day 2. Added offline inventory and plan generation, standalone backup and compare commands, per-router checksums and scoped rollback evidence.
- Day 2. Added local read-only FastAPI, bounded SQLite samples, alert history, live health checks and an HTTP acceptance drill.
- Verified independent watch and API processes, stopped-state reporting, retained incident history and HTTP limits. Added API tests to the offline CI workflow.
- Day 3. Added per-device routing observations and optional static console hosting on FastAPI.
