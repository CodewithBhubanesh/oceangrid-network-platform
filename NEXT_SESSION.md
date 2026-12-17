# Next session

Use Ubuntu from the Git root. Read AGENTS.md and PROJECT_STATUS.md. Levels are queue categories. PROJECT_SPEC.md holds the full backlog.

| Level | ID | Needs | Status | Acceptance | Next exact action |
|---|---|---|---|---|---|
| HEAVY | V2-60 | v1.0.0 | Future | Explicit role matrix and denial tests for shared deployments | Review FUTURE_FEATURES.md rows 60–62 and lab/control.py before designing a second trust boundary |
| STANDARD | V2-63 | v1.0.0 | Future | Reproduce on a second prepared host | Follow README.md from a clean archive and compare the new evidence with TEST_RESULTS.md |
| LIGHT | REVIEW | v1.0.0 | Ready | Five-minute walkthrough and owner licensing decision | Read DEMO.md, LICENSE.md and the release limitations before discussing publication |

## Resume safely

Day 4 work is complete locally. No new setup or link cut is needed for a review. The original viewer is managed by scripts/oceangrid.sh. At the checkpoint no lab was active. Always inspect first.

```bash
git status --short --branch
git log -3 --oneline
git show --no-patch v1.0.0
bash scripts/oceangrid.sh status
bash scripts/oceangrid.sh test
```

Use [the console](http://127.0.0.1:8766/) if available or `bash scripts/oceangrid.sh start` if offline. The initial build is documented in README.md. Stop the viewer with `bash scripts/oceangrid.sh stop`. Preserve ignored runtime history. Never move the release tag. Publishing and paid resources require new explicit permission. Use EXTENSION_GUIDE.md before implementing the expansion track.
