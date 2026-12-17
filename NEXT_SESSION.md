# Next session

Use Ubuntu from the Git root. Read AGENTS.md and PROJECT_STATUS.md. Levels are queue categories. PROJECT_SPEC.md holds the full backlog.

| Level | ID | Needs | Status | Acceptance | Next exact action |
|---|---|---|---|---|---|
| HEAVY | DAY1-WAN | Fleet and DC passed | In progress | Validate FRR and FIB timing, probes and detailed IPv6 counters | Check current inventories and Day 1 evidence before rerunning bash lab/demo.sh --segmented |
| STANDARD | P1-CHANGE | P1-FLEET teardown | Queued | All six hashes restored | Follow the segmented automation sequence in HANDOVER.md and always run python3 lab/og.py down |
| LIGHT | P1-INCIDENT | Monitoring evidence | Queued | Open and resolved records link to actual alert checkpoints | Review evidence/monitoring-recovery.json and define a local incident lifecycle |

Before starting check git status, active lab inventories and the 14 tests as described in HANDOVER.md. To preserve release evidence for fresh P1 runs, use the following from the Ubuntu Git root. Keep the directory until teardown succeeds.

```bash
mkdir -p .run
stage=$(mktemp -d .run/p1.XXXXXX) && git archive HEAD | tar -xf - -C "$stage" && cd "$stage"
```

For a demonstration now, use dashboard.html or `python3 lab/dashboard.py --live`. Do not authenticate or push.
