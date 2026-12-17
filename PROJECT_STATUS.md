# OceanGrid · v1.0.0 foundation · 17 December 2026

**Local acceptance passed.** Branch codex/oceangrid-core. Use `git show --no-patch v1.0.0` for the release commit. At handoff, the managed loopback viewer is available on port 8766, operator mode is disabled and no project containers remain. Check current state with `bash scripts/oceangrid.sh status`. No GitHub authentication, push or public release.

| Gate | Evidence |
|---|---|
| Network | The segmented release run validated OSPF, eBGP policy, A → B → A, 330 probe outcomes, DHCP/DNS, shaping and teardown. Both FIBs observed B in 696.0 ms and A in 1708.6 ms. Loss per direction was 1/100 on cut and 0/100 on restore. |
| Fleet and DC | Five ships, HQ, WANs and DC actually ran in 26 containers with 18 → 17 → 18 sessions. Standalone DC passed 2 → 1 → 2 → 1 → 2 paths. |
| Automation | Eight-device plan, six FRR configs, Ansible, integrity-checked backup, change comparison and six matching restored hashes. |
| API and monitoring | FastAPI, SQLite schema guard, 2,000 retained samples, incident records, Prometheus, Alertmanager, Grafana and rule-based diagnosis. Protected drill rejected missing and reused authorization. |
| Console | React and TypeScript viewer, settings, operator controls, performance, replay and incident analysis. Live collection covers one ship. Five-ship and DC views use recordings. Geography is illustrative. |
| Reproduction | Clean Git archives on the same laptop. 23 lab and 7 API, diagnosis and migration tests passed. Headless Edge test passed and screenshots were saved. |

No known critical local blocker. Hosted CI, another computer, shared authentication, live fleet telemetry, cloud and AI are outside local acceptance. The owner has not selected a public license. See KNOWN_ISSUES.md, LICENSE.md, TEST_RESULTS.md and DEMO.md.

## Earlier milestones

| Scope | Measured status |
|---|---|
| Recovery | Clean checkpoint 5925e3f. Eight original records preserved. No installation repeated |
| Network | Day 1 untagged and tagged drills passed. Full OSPF and 4 → 3 → 4 BGP sessions. Received 99/100 per direction on cut, 100/100 on restore. All 330 policy outcomes matched. Four additional drops identified as IPv6 router solicitations |
| Monitoring | Three real A → B → A drills, alert raised and cleared. Browser verified on one. Eight Grafana panels and probe data checked by API |
| Reproduction | Archive of 724ad71 passed 14 offline tests, identical dashboard export and headless drill. Installed dependencies and images reused |
| P1 | Day 1 fleet and dual-uplink fabric passed. Day 2 segmented rollback repeated successfully. CI defined locally. Incident history, hosted CI and a second machine are pending |
| P2 | Deferred per ROADMAP.md. No account, push or cloud access needed for the demo |
