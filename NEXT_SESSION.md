# Next session

Use Ubuntu from the Git root. Read AGENTS.md and PROJECT_STATUS.md. Levels are queue categories. PROJECT_SPEC.md holds the full backlog.

| Level | ID | Needs | Status | Acceptance | Next exact action |
|---|---|---|---|---|---|
| HEAVY | DAY1-CORE | Fleet, DC, WAN | Passed | Four labs removed, evidence saved | No rerun needed unless routing changes. See TEST_RESULTS.md |
| STANDARD | P1-CHANGE | P1-FLEET teardown | Queued | All six hashes restored | Follow the segmented automation sequence in HANDOVER.md and always run python3 lab/og.py down |
| LIGHT | P1-INCIDENT | Monitoring evidence | Queued | Open and resolved records link to actual alert checkpoints | Review evidence/monitoring-recovery.json and define a local incident lifecycle |

## Resume after the Day 1 pause

No lab is awaiting recovery. Start in Ubuntu at the repository root. Confirm the branch, clean state, empty OceanGrid inventory and 16 passing tests.

```bash
git status --short --branch
git log -3 --oneline
docker ps -a --filter 'name=^/clab-og' --format '{{.Names}} {{.State}}'
docker ps -a --filter 'label=org.oceangrid.component=wan-monitor' --format '{{.Names}} {{.State}}'
python3 -m unittest discover -s lab -p 'test_*.py'
```

When P1 work resumes, run the queued rollback check in a fresh archive if no other lab is active. Keep the archive until teardown is confirmed.

```bash
(
  set -eo pipefail
  mkdir -p .run
  stage=$(mktemp -d .run/p1.XXXXXX)
  echo "$stage"
  git archive HEAD | tar -xf - -C "$stage"
  cd "$stage"
  python3 lab/og.py up --segmented
  trap 'python3 lab/og.py down' EXIT
  python3 lab/check.py
  python3 lab/automation.py
)
```

Check all six restored hashes in the archive's evidence/change.json and repeat the inventory checks. GitHub login and pushes remain deferred.
