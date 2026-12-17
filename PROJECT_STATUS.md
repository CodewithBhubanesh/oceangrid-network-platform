# OceanGrid · 17 December 2026

**P0 demo verified locally.** Open dashboard.html offline or follow README.md for a fresh drill. No OceanGrid containers or viewer left running. GitHub deferred.

| Scope | Measured status |
|---|---|
| Recovery | Clean checkpoint 5925e3f. Eight original records preserved. No installation repeated |
| Network | Clean archive of c3d4a3c passed OSPF, eBGP, failover, recovery, 330 segmentation outcomes and teardown. Three excess aggregate drop increments remain unexplained |
| Monitoring | Three real A → B → A drills, alert raised and cleared. Browser verified on one. Eight Grafana panels and probe data checked by API |
| Reproduction | Archive of 724ad71 passed 14 offline tests, identical dashboard export and headless drill. Installed dependencies and images reused |
| P1 | Fresh leaf-spine ECMP passed. Five-ship and Ansible tests have earlier evidence only. CI defined locally. Incident history, hosted CI and a second machine are pending |
| P2 | Deferred per ROADMAP.md. No account, push or cloud access needed for the demo |

Start with HANDOVER.md and NEXT_SESSION.md. Use TEST_RESULTS.md for evidence and KNOWN_ISSUES.md for limitations.
