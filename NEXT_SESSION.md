# Next session

Use Ubuntu from the Git root. Read AGENTS.md and PROJECT_STATUS.md. Levels are queue categories. PROJECT_SPEC.md holds the full backlog.

| Level | ID | Needs | Status | Acceptance | Next exact action |
|---|---|---|---|---|---|
| HEAVY | P1-FLEET | P0 local demo | Ready | 18 → 17 → 18 BGP sessions, other ships stable, zero nodes afterward | In a clean archive run python3 lab/fleet.py --ships 5 --enterprise --mode plan then repeat without --mode plan if headroom allows |
| STANDARD | P1-CHANGE | P1-FLEET teardown | Queued | All six hashes restored | Follow the segmented automation sequence in HANDOVER.md and always run python3 lab/og.py down |
| LIGHT | P1-INCIDENT | Monitoring evidence | Queued | Open and resolved records link to actual alert checkpoints | Review evidence/monitoring-recovery.json and define a local incident lifecycle |

Before starting check git status, active lab inventories and the 14 tests as described in HANDOVER.md. To preserve release evidence for fresh P1 runs, use the following from the Ubuntu Git root. Keep the directory until teardown succeeds.

```bash
mkdir -p .run
stage=$(mktemp -d .run/p1.XXXXXX) && git archive HEAD | tar -xf - -C "$stage" && cd "$stage"
```

For a demonstration now, use dashboard.html or `python3 lab/dashboard.py --live`. Do not authenticate or push.
