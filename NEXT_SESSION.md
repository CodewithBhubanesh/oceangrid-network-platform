# Next session

Use Ubuntu from the Git root. Read AGENTS.md and PROJECT_STATUS.md. Levels are queue categories. PROJECT_SPEC.md holds the full backlog.

| Level | ID | Needs | Status | Acceptance | Next exact action |
|---|---|---|---|---|---|
| HEAVY | D3-VIEW | Day 2 API | Ready | Existing operator view can show saved incidents, stale and offline states | Inspect lab/dashboard.py and the GET routes in lab/backend.py before connecting the views |
| STANDARD | D3-RELEASE | D3-VIEW | Queued | Rehearse from a clean archive with live and offline paths | Follow HANDOVER.md and retain new evidence separately |
| LIGHT | D2-VERIFY | Day 2 automation | Passed | Both real drills and watch stopped cleanly | Inspect evidence/day2-api.json and evidence/day2-watch.json |

Nothing needs teardown at handoff. Use the existing Ubuntu environment. No new installation, authentication or push.

```bash
git status --short --branch
git log -3 --oneline
docker ps -a --filter 'name=^/clab-og' --format '{{.Names}} {{.State}}'
docker ps -a --filter 'name=^/ogmon-' --format '{{.Names}} {{.State}}'
api=~/.venvs/oceangrid-api/bin/python
"$api" -m unittest discover -s lab -p 'test_*.py'
PYTHONPATH=lab "$api" -m unittest discover -s tests -p 'test_*.py'
"$api" lab/backend.py
```

Start with http://127.0.0.1:8766/api/incidents to inspect stored history. Use HANDOVER.md for a live run. Do not replay a link cut merely to read history.

Day 3 update. Device-level collector checks verified. Continue with the React console and browser acceptance.
