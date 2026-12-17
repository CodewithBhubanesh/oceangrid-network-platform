# Next session

Use Ubuntu from the Git root. Read AGENTS.md and PROJECT_STATUS.md. Levels are queue categories. PROJECT_SPEC.md holds the full backlog.

| Level | ID | Needs | Status | Acceptance | Next exact action |
|---|---|---|---|---|---|
| HEAVY | D2-WATCH | D2-API | Ready | Standalone API and collector start and shut down cleanly | Verify lab/backend.py with lab/collect.py --watch |
| STANDARD | D2-HTTP | D2-API | Ready | Check API inputs, freshness and method restrictions | Add API contract tests to CI |
| LIGHT | D2-VERIFY | D2-CHANGE | Passed | One observed alert opened and resolved | See evidence/day2-api.json |
