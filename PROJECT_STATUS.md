# OceanGrid · 17 December 2026

**Day 2 automation verified.** Python-generated plans matched deployed files. Ansible, backups, drift and six hash restorations passed. Local API and incident persistence are next.

| Scope | Measured status |
|---|---|
| Recovery | Clean checkpoint 5925e3f. Eight original records preserved. No installation repeated |
| Network | Day 1 untagged and tagged drills passed. Full OSPF and 4 → 3 → 4 BGP sessions. Received 99/100 per direction on cut, 100/100 on restore. All 330 policy outcomes matched. Four additional drops identified as IPv6 router solicitations |
| Monitoring | Three real A → B → A drills, alert raised and cleared. Browser verified on one. Eight Grafana panels and probe data checked by API |
| Reproduction | Archive of 724ad71 passed 14 offline tests, identical dashboard export and headless drill. Installed dependencies and images reused |
| P1 | Day 1 fleet and dual-uplink fabric passed. Day 2 segmented rollback repeated successfully. CI defined locally. Incident history, hosted CI and a second machine are pending |
| P2 | Deferred per ROADMAP.md. No account, push or cloud access needed for the demo |

Start with HANDOVER.md and NEXT_SESSION.md. Use TEST_RESULTS.md for evidence and KNOWN_ISSUES.md for limitations.

Day 1 core networking complete. Four live deployments removed. Zero remaining OceanGrid containers. All 16 offline tests passed. No active core blocker. See evidence/day1-*.json.
