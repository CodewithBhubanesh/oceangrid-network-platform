# Delivery map

PROJECT_SPEC.md contains the authoritative sixteen-phase roadmap following phase 0. NEXT_SESSION.md tracks the actionable queue. PROJECT_STATUS.md identifies verified gates.

- Foundation and real packets, phases 0–3.
- Isolated services, change safety, fabric and fleet scale, phases 4–7.
- Observability, API, diagnosis and dashboard, phases 8–11.
- Operations, offline cloud, hardening, release and interviews, phases 12–16.

Do not advance a dependent gate on a diagram or fabricated measurement.

## Four-day delivery sequence
1. Recover state, validate evidence, close the live telemetry and WAN alert gap.
2. Complete browser-accessible dashboard, controlled incident playback and clean lifecycle.
3. Repeat segmented failover and P1 fabric/fleet/change checks, add local CI tests and capture limits.
4. Rehearse from a fresh checkout, verify cleanup, freeze genuine release evidence, README and demo walkthrough.
Advance early if a gate passes. P2 waits for release acceptance. No cloud apply or publication.

## Release tracks

- **v1.0.0 foundation** covers the reproducible local scenarios, authenticated one-shot drill, persistent history, rule-based diagnosis and operator console. Days 1–4 have local acceptance records in TEST_RESULTS.md. Preserve the offline replay and scoped automation. New hosts still require validation.
- **v2.0 enterprise** begins with role and audit boundaries, measured multi-site telemetry and controlled automation. See [all 83 remaining and extended requirements](FUTURE_FEATURES.md). Keep the 0–16 phase goals in PROJECT_SPEC.md. Follow [extension contracts](EXTENSION_GUIDE.md). No paid infrastructure activation, remote release or identity changes without authorization.
