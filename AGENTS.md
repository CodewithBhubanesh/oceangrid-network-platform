# OceanGrid maintainer guide

Read NEXT_SESSION.md, PROJECT_STATUS.md and the relevant section of PROJECT_SPEC.md first.
Work in Ubuntu 24.04 on WSL2 from the Git root. Use the local Docker engine, Containerlab and pinned FRR. Keep Windows paths, user identifiers and credentials out of evidence.
Stay inside the isolated lab. Never alter host routes, other containers, unrelated files or personal settings. No paid resources, uploads, GitHub login or pushes without new authorization. Ask before new administrative access or restarting Windows.
Prefer working packet paths over UI. Test a narrow change first, then regress the whole lab. Never claim measured results without a saved run. Do not commit generated runtime files.
At each working increment update status, tests, issues, changelog and the three-level task queue. Commit scoped changes locally. Preserve existing work. Keep the default run light enough for 16 GB.
