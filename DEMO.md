# Five minutes with OceanGrid

Use the [speaker script and interview answers](PRESENTATION.md) alongside this walkthrough. The [Day 4 report](RELEASE.md) identifies the exact source and test runs. The built-in trace is an earlier measurement and its timestamps can differ.

**Question:** Can the ship still reach headquarters when its preferred provider disappears, and how do we prove recovery?

## Before the interview

Use Ubuntu from the Git root. Follow README.md for the environment. Build once with `bash scripts/oceangrid.sh build`. Check `bash scripts/oceangrid.sh status`. Do not start a second server on the same port. Keep WSL open. The read-only viewer needs no running Docker lab.

```bash
bash scripts/oceangrid.sh start
```

Open [the local console](http://127.0.0.1:8766/). The left navigation has a demo guide. For a repeatable demo use recorded results. A live drill is optional, takes variable time and requires an empty lab. Prepare both options.

| Time | Action | What to explain |
|---|---|---|
| 0:00–0:40 | Fleet overview → inspect OG-05 | Five ships were deployed together in a 26-node lab. Locations are illustrative. HQ probes, BGP sessions and latency come from the selected checkpoint. |
| 0:40–1:30 | Play failover → select WAN A lost → Topology and Routing | Local preference selects A. A carrier cut withdraws a route. Ship 5 switches to B. The other four stay on A. The measured session count changes from 18 to 17 and back. |
| 1:30–2:15 | Data centre → Cut spine 1 → Restore 1 → Cut spine 2 → Restore 2 | Both leaves retain one equal-cost path during each recorded fault. Stable probes are separate from transient loss. |
| 2:15–3:15 | Performance → a completed drill → Path changes and Inventory | Follow actual BGP, traffic, loss and health. If history is empty choose WAN replay and refer to the saved release trace. Inventory shows the latest single-ship run, not the fleet. |
| 3:15–4:15 | Incidents → diagnosis → View telemetry | Identify the down link and BGP session. A clear alert is insufficient. Verify WAN A, both peers and clean probes. An empty history shows a labeled bundled diagnosis. |
| 4:15–5:00 | Configurations → compare hashes | Explain the controlled preference change from 200 to 80, the switch to B and restoration of all six original hashes. Close with the resource limits and the v2 roadmap. |

## Optional live path

With the viewer running, use a second Ubuntu terminal and run `bash scripts/oceangrid.sh drill`. Watch Performance → Current lab. The collector creates eight network and four monitoring containers, cuts ship-edge eth2, verifies B, brings A back and tears down. The API then displays recorded data. For passive sampling use `watch` instead of `drill` and stop with Ctrl+C.

To demonstrate the protected control instead, first stop the viewer, then use `bash scripts/oceangrid.sh operator` in an interactive terminal. Choose a temporary passphrase of 16 or more printable ASCII characters. Keep it private. In Settings enter it, check the real failure confirmation and choose Run live drill. Only one start is permitted per armed process. Leave the server open until completion. Stop the managed viewer with `bash scripts/oceangrid.sh stop` from another terminal. Stopping the viewer does not cancel an active collector.

## Evidence and fallback

Open [tagged failover](evidence/release-network/segmented-regression.json), [rule diagnosis](evidence/release-drill.json), [rollback](evidence/release-network/change.json) and [test notes](TEST_RESULTS.md). If Docker is unavailable, keep the viewer in replay mode. Without the backend, open dashboard.html directly and choose Play incident. Do not describe replay as live.

## Automated browser check

With the built viewer running on default port 8766, run `node frontend/test-console.mjs` from the project root with Microsoft Edge installed. Windows Node can use the existing project playwright-core package. On Chrome set OG_BROWSER=chrome. The test uses a temporary browser profile. Add `--screenshots` for new images, with OG_SHOTS set to a separate output directory ending in a slash to preserve the release images. For an actual isolated operator acceptance test, use `~/.venvs/oceangrid-api/bin/python lab/verify_release.py` in a clean archive. It replaces evidence/release-drill.json there. No external notification or GitHub access is needed.
