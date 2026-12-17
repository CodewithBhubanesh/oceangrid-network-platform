# Next session

Use Ubuntu from the Git root. Read AGENTS.md and PROJECT_STATUS.md. Levels are queue categories. PROJECT_SPEC.md holds the full backlog.

| Level | ID | Needs | Status | Acceptance | Next exact action |
|---|---|---|---|---|---|
| HEAVY | D4-RELEASE | Day 3 passed | Ready | Clean archive builds and runs with no carried runtime state | Use git archive HEAD in a fresh directory and follow README.md |
| STANDARD | D4-DEMO | D4-RELEASE | Queued | Five-minute demo with evidence and offline fallback | Verify recorded and live procedures, incident history and teardown |
| LIGHT | D3-VIEW | D2-API | Passed | Browser and live drill verified | See TEST_RESULTS.md and evidence/day3-console.json |

Before changing anything, check the current server, owned lab inventories and worktree in Ubuntu. At Day 3 delivery the console was serving on port 8766 and the lab was stopped. Use the existing server if available. A fresh archive needs its own frontend build, API history and free port (e.g. backend.py --port 8767). Do not copy runtime ownership markers, publish or authenticate.

```bash
git status --short --branch
git log -3 --oneline
ss -lnt | grep ':8766' || true
docker ps -a --filter 'name=^/clab-og' --format '{{.Names}} {{.State}}'
docker ps -a --filter 'name=^/ogmon-' --format '{{.Names}} {{.State}}'
api=~/.venvs/oceangrid-api/bin/python
"$api" -m unittest discover -s lab -p 'test_*.py'
PYTHONPATH=lab "$api" -m unittest discover -s tests -p 'test_*.py'
```

Release gate 1 passed. Next connect Settings, diagnosis and local backup records to /api/v1. Rehearse in an archive before tagging.

Gate 2 passed. Finish release instructions, v2 registry, clean console reproduction and tag review.
