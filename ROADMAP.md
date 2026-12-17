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

## Recovery progress
Days 1 and 2 passed locally. Day 3 segmented, DC and offline checks passed. Hosted CI is deferred. Earlier enterprise and rollback results await fresh checks. Day 4 clean archive checks passed for segmented and headless monitoring workflows on the same host. Keep the live demo and offline fallback together. Persistent incident handling and historical dashboards remain P1. See PROJECT_SPEC.md for every deferred phase.
