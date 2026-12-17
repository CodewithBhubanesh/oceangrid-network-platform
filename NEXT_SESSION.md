# Next session

Use Ubuntu from the Git root. Read AGENTS.md and PROJECT_STATUS.md. Levels are queue categories. PROJECT_SPEC.md holds the full backlog.

The release is frozen at `v1.0.0` (39dc1fa). Review [the Day 4 report](RELEASE.md) and [demo script](PRESENTATION.md) on main. The private target is `oceangrid-network-platform`. Use a separately authorized credential helper. To verify delivery without changing any refs, compare `git rev-parse main` with `git ls-remote origin refs/heads/main` and `git rev-parse v1.0.0^{commit}` with `git ls-remote origin 'refs/tags/v1.0.0^{}'`. Check Actions for that exact SHA. An empty run list is not a pass.

For v2, inspect `git status -sb` and the lab first. Work on `git switch codex/v2` once clean and idle. If starting from a new clone without that local branch, use `git switch -c codex/v2 main`. Do not move the v1 tag. Keep publication private and require explicit approval for additional access, paid resources or changes to visibility.

| Level | ID | Needs | Status | Acceptance | Next exact action |
|---|---|---|---|---|---|
| HEAVY | V2-60 | v1.0.0 | Future | Explicit role matrix and denial tests for shared deployments | Review FUTURE_FEATURES.md rows 60–62 and lab/control.py before designing a second trust boundary |
| STANDARD | V2-63 | v1.0.0 | Future | Reproduce on a second prepared host | Follow README.md from a clean archive and compare the new evidence with TEST_RESULTS.md |
| LIGHT | REVIEW | v1.0.0 | Ready | Five-minute walkthrough and owner licensing decision | Read DEMO.md, LICENSE.md and the release limitations before discussing publication |

## Hosted checks

Repository Actions are enabled. The initial upload at c3d816e predates activation. The existing workflow runs on pushes and pull requests with one five-minute Ubuntu job. Review the actual result for the latest remote main commit using an authenticated GitHub CLI in this checkout.

```bash
sha=$(git ls-remote origin refs/heads/main | cut -f1)
test -n "$sha" && gh run list --workflow checks.yml --branch main --commit "$sha" \
  --limit 1 --json headSha,status,conclusion,databaseId
```

Require `completed` and `success` for that SHA. Check individual steps for failures. A green workflow covers the production build and offline Python suites. Live network, rollback and browser evidence is in [the release report](RELEASE.md). Avoid unnecessary reruns and do not change billing settings.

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
