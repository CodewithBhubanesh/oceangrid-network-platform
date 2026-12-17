# OceanGrid · 17 December 2026

**Day 3 console built and verified.** React + TypeScript is served by FastAPI at http://127.0.0.1:8766/. Browser verification included an actual single-ship WAN failure and recovery. Fleet and DC views use recorded lab data. All 27 automated tests passed. No lab containers remain.

| Scope | Measured status |
|---|---|
| Recovery | Clean checkpoint 5925e3f. Eight original records preserved. No installation repeated |
| Network | Day 1 untagged and tagged drills passed. Full OSPF and 4 → 3 → 4 BGP sessions. Received 99/100 per direction on cut, 100/100 on restore. All 330 policy outcomes matched. Four additional drops identified as IPv6 router solicitations |
| Monitoring | Three real A → B → A drills, alert raised and cleared. Browser verified on one. Eight Grafana panels and probe data checked by API |
| Reproduction | Archive of 724ad71 passed 14 offline tests, identical dashboard export and headless drill. Installed dependencies and images reused |
| P1 | Day 1 fleet and dual-uplink fabric passed. Day 2 segmented rollback repeated successfully. CI defined locally. Incident history, hosted CI and a second machine are pending |
| P2 | Deferred per ROADMAP.md. No account, push or cloud access needed for the demo |

Start with HANDOVER.md and NEXT_SESSION.md. Use TEST_RESULTS.md for evidence and KNOWN_ISSUES.md for limitations.

The local console server was left running for inspection. The five-vessel and data-centre recordings, illustrative map, real API history, local review state, failover and verified recovery are documented in README.md. Day 4 release rehearsal is next. Hosted CI, live multi-ship telemetry and multi-user features are still unverified or deferred.

Release gate 1 passed. Versioned API, interface status, typed one-shot operator drill, migration guard and evidence-based diagnosis verified. UI integration and clean rehearsal pending.

Gate 2 passed. Settings, diagnosis, backup manifest inspection, WAN interface state and controlled drills are integrated. Screenshots and browser test saved. Release archive documentation and final verification next.
