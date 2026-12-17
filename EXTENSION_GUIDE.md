# Extending OceanGrid

Start with [the register](FUTURE_FEATURES.md). Record the ID, prerequisite IDs, data source, risk and acceptance test. Keep new components in this repository until a real deployment boundary requires separation. Use a branch under codex/. Never reset local work. Retain the small, offline-capable profile.

## Contracts and ownership

| Boundary | Existing code | How to extend |
|---|---|---|
| Addressing and topology | lab/model.py, lab/bgp_lab.py, lab/fleet.py | Generate sites from validated pools before rendering. The lite model has two sites and two carriers by design. Use Fleet for variable ship counts. Never attach host interfaces. |
| Routing | model.router, Fabric.config, Fleet.config, lab/boot.sh | Put per-neighbor policy in generators. Keep exact import and export lists. Verify syntax, FRR RIB and Linux FIB separately. |
| Access | model.ZONES, lab/zones.sh, lab/probe.py, lab/segments.py | Change VLAN ID, prefix, VRF, ingress policy, probe matrix, counters and queue expectations together. Include denied paths. |
| Inventory and change | lab/automation.py, automation/ | Generate plans separately from live bind mounts. Use strict Jinja2, Ansible preflight and explicit scope. Never send raw config to browsers. |
| Measurement | lab/monitor.py, lab/collect.py, monitor/ | Return named measurements, timestamps, units and provenance. Preserve missing data as unknown. No default zero latency. Keep Prometheus and Grafana isolated. |
| Persistence and diagnosis | lab/history.py, lab/diagnosis.py | Keep SQL inside History. Use the DiagnosticProvider contract below. Correlate one run at a time. |
| HTTP and authority | lab/backend.py, lab/control.py | Viewer GET routes are loopback-only. Only the fixed drill has an operator POST. Never pass HTTP input to a shell, image selector or arbitrary device command. |
| Product | frontend/src/data.ts, Fleet.tsx, Operations.tsx, Release.tsx, ui.tsx | Use typed adapters. Label samples by source and age. Keep replay independent of live controls. Maintain keyboard and narrow-screen access. |
| Future integrations | New modules only when needed | Use an adapter with recorded fixtures, explicit timeout and opt-in configuration. Keep cloud plans offline. Disable AI and external connectors by default. |
| Validation | lab/test_*.py, tests/, frontend/test-console.mjs, lab/verify_release.py | Run offline, HTTP, isolated live and browser checks as appropriate. Preserve earlier records. |

## Add a measurement and expose it

1. Read the field in monitor.sample from an owned node. For example, og_interface_up uses kernel operstate and a provider label. Declare units in the name and keep labels bounded. Make collection failure distinguishable from a measured down state.
2. Add status interpretation to collect.collect. Reuse read_optional for a nonessential integration and report missing sources. Keep measured and observed timestamps distinct, in UTC epoch seconds. Extend monitor/rules.yml only with tested alert semantics.
3. Preserve the existing JSON body stored by History.record. For an additive field, clients must tolerate old rows without that field. Add fixtures for present, missing, stale, stopped and transition states.
4. Use a typed FastAPI handler on the service router for a backward-compatible read. It is mounted under /api/v1 and legacy /api. Current resources are status, devices, runs, telemetry, incidents, diagnoses and backups. GET /api/v1/drills is versioned only. Use the OpenAPI schema at /openapi.json. Maintain existing units, IDs, nullability and bounded queries.
5. Update data.ts and the appropriate view. Show the measurement source and sample time. Never infer network recovery from an alert clear alone. Rebuild and verify the guide still works with an empty database.

## State changes

History initializes and upgrades unversioned data inside a transaction using SQLite PRAGMA user_version. Stop the API and collector and take a consistent local backup with sqlite3.Connection.backup before a migration. For schema N+1, add an ordered transactional migration, update the maximum version and commit the new version only after validation. Test a retained old fixture, empty DB, repeat launch, newer-version refusal, rollback and row counts. Restore from a verified copy on failure. Never commit databases or private manifests. For PostgreSQL implement a repository with identical ordering, UTC and atomic incident transitions before switching adapters.

Any new control needs a closed request schema, explicit role and fresh authorization, ownership and conflict checks, bounded subprocess behavior, cleanup on interruption, redacted event logs, and positive and negative tests. The existing viewer can read simulated lab metadata without a login on the trusted single-user host. It must not be exposed to the LAN. OCEANGRID_PORT and OCEANGRID_PYTHON configure the launcher. Use an explicit opt-in flag like --operator for new capabilities. Do not persist secrets.

## Add a ship, integration or diagnosis

- Use `python3 lab/fleet.py --ships 3 --enterprise --mode plan` first. For counts above five change the budget, address pools, session and test expectations, CLI bounds and geometry together. The current replay has five fixed illustrative positions. Keep any new fleet data separate from the live one-ship source.
- Register a provider object with `create_app(history, diagnosis=provider)`. Its `explain(event, samples)` must return incident_id, run_id, incident, cause, affected, evidence, recommendation, verified_at and source. Unverified recovery is null. Use the specific opening sample and require a later measured good state. Do not cross run boundaries. Unsupported evidence must yield uncertainty.
- An optional model can summarize sanitized facts only. Require local execution, output validation and a resource limit. Fall back to Rules on timeout. Keep all models out of control execution. Ticket, SNMP and cloud integrations require a mock adapter and explicit enablement.

## Finish

Run `bash scripts/oceangrid.sh test`, rebuild, and run the browser check in DEMO.md. For routing changes use the relevant commands in README.md from a clean archive. Verify empty scoped inventories before and after. Store redacted evidence with command, commit, version, date and caveats. Update PROJECT_STATUS, NEXT_SESSION, TEST_RESULTS, CHANGELOG, HANDOVER and the register. Commit scoped files locally. Never publish without permission.
