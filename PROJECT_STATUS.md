# OceanGrid · 17 December 2026

**Day 2 complete locally.** Six-router Ansible rollback, FastAPI status, persisted incidents, health checks and continuous collection passed. Five samples and one resolved incident survived the HTTP server restart. The separate watch test collected two further samples. All 26 automated tests passed. No lab or server left running.

| Scope | Measured status |
|---|---|
| Recovery | Clean checkpoint 5925e3f. Eight original records preserved. No installation repeated |
| Network | Day 1 untagged and tagged drills passed. Full OSPF and 4 → 3 → 4 BGP sessions. Received 99/100 per direction on cut, 100/100 on restore. All 330 policy outcomes matched. Four additional drops identified as IPv6 router solicitations |
| Monitoring | Three real A → B → A drills, alert raised and cleared. Browser verified on one. Eight Grafana panels and probe data checked by API |
| Reproduction | Archive of 724ad71 passed 14 offline tests, identical dashboard export and headless drill. Installed dependencies and images reused |
| P1 | Day 1 fleet and dual-uplink fabric passed. Day 2 segmented rollback repeated successfully. CI defined locally. Incident history, hosted CI and a second machine are pending |
| P2 | Deferred per ROADMAP.md. No account, push or cloud access needed for the demo |

Start with HANDOVER.md and NEXT_SESSION.md. Use TEST_RESULTS.md for evidence and KNOWN_ISSUES.md for limitations.

Next connect the existing operator view to stored incidents without losing offline replay. Local-only API. PostgreSQL, WebSockets and multi-user permissions remain future scope. No active blocker.

Day 3 in progress. Per-device BGP, OSPF and container observations passed the API drill. React console under construction.
