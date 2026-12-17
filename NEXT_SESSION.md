# Next session · paused

Wait for authorization to resume. Start in Ubuntu at the Git root. Read AGENTS.md and HANDOVER.md. Run the handover's exact recovery commands before changing code. No lab is running. Last verified implementation is `5f79d32`. GitHub deferred.

| Level | ID | Needs | Status | Acceptance | Next exact action |
|---|---|---|---|---|---|
| STANDARD | MON-8A | FLEET-7 | Ready on resume | Both config tools and dashboard JSON checks pass | Run HANDOVER.md command block |
| HEAVY | MON-8B | MON-8A | Unfinished | Real metrics reach Prometheus and Grafana. WAN A loss fires and resolves in Alertmanager. Clean teardown | Implement lab/monitor.py sampler and isolated lifecycle, then run guarded incident |
| LIGHT | DOC-8 | MON-8B | Waiting | Rerun steps match genuine JSON and commands | Add measured results and limitations to TEST_RESULTS.md and README.md |

Phase 9 depends on MON-8B. The rest of the backlog is in PROJECT_SPEC.md.
