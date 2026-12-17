# V2 expansion register

This is the durable backlog. Each row inherits its section's existing integration points, modules and prerequisites. File names marked proposed need creating only when implementation begins. A partial result refers to v1 coverage. No row is a claim of v2 acceptance.

Read each code as priority, recommended reasoning and status. **1** is next after the release, **2** follows, **3** is exploratory. **H** means HEAVY, **S** STANDARD, **L** LIGHT. **P** means planned and **B** means a verified baseline needs extending. Use the numeric ID as the default implementation sequence within a track, satisfying explicit prerequisite IDs first. Schedule 60–64 and 79–81 as cross-cutting foundations before exposing shared state. Independent tracks can proceed separately. Each row's sequence is prerequisite → configuration and schema → adapter or API → test → acceptance. API names are proposed unless already listed in EXTENSION_GUIDE.md. A dash means no added dependency, API, configuration or migration for that field. Names in the storage column identify tables to add or extend, never destructive replacements.

## Network engineering

Requires owned Containerlab namespaces, kernel support and FRR. Extend lab/model.py, lab/zones.sh and lab/segments.py for access, lab/fleet.py and lab/bgp_lab.py for sites, lab/fabric.py for the DC and lab/incident.py for faults. Use lab/check.py assertions. Keep all impaired links isolated.

| ID and feature | Code | Purpose | Needs | API | Config | DB migration | Test and acceptance |
|---|---|---|---|---|---|---|---|
| 1 · Advanced VLAN and VRF architecture | 1HB | Isolate per-site trust domains | — | topology | site VLAN and VRF maps | — | Instantiate two sites, verify permitted flows and zero disallowed replies |
| 2 · IPv6 dual-stack expansion | 1HB | Carry IPv6 beyond access gateways | 1 | routes | IPv6 pools, OSPFv3 and AF filters | — | Verify intersite v6 failover without isolated-prefix leakage |
| 3 · Advanced routing policies | 1HB | Bound imports and exports under change | — | routes | prefix sets, communities and limits | — | Reject forbidden prefixes while preserving both valid paths |
| 4 · Advanced QoS | 2HB | Protect operational traffic under contention | 1 | telemetry | queue classes and ceilings | — | Saturate passenger class, verify operational queue budget |
| 5 · DHCP and DNS expansion | 2SB | Serve leases across multiple sites | 1 | services | per-zone pools and records | — | Renew leases on two ships, reject cross-zone DNS |
| 6 · Advanced ECMP | 1HB | Measure multipath distribution | — | fabric | flow set and hash policy | — | Vary five-tuples, confirm both paths carry data and survivor works |
| 7 · EVPN-VXLAN | 3HP | Stretch selected tenant networks | 6 | fabric | VNIs, VTEPs and route targets | — | Prove remote MAC learning, withdrawal and tenant isolation |
| 8 · Multi-site routing | 2HB | Extend controlled site transit | 3 | routes | site AS and transit policy | — | Withdraw a site and check other sites retain allowed reachability |
| 9 · Advanced redundant gateway architecture | 2HP | Survive gateway failure | 1 | topology | virtual gateway and VRRP priority | — | Stop active router, verify takeover and no duplicate gateway |
| 10 · Satellite network performance simulation | 1HP | Model maritime delay, jitter and loss | — | drills | netem profiles and seeds | — | Compare probes to configured envelopes and remove impairment on exit |

## Automation

Requires lab/automation.py and automation/preflight.yml. Use existing planned inventory, Jinja2, scoped comparison and manifests. Add external connectors under automation/ only when selected. Credentials remain outside Git.

| ID and feature | Code | Purpose | Needs | API | Config | DB migration | Test and acceptance |
|---|---|---|---|---|---|---|---|
| 11 · Advanced Ansible playbooks | 1SB | Make validated changes idempotent | — | — | playbook tags and check mode | — | Apply twice to a disposable site, second run changes nothing |
| 12 · NetBox integration | 2SP | Synchronize authorized network inventory | 13 | NetBox REST | read-only source and mapping | inventory_links | Replay a fixture twice, no duplicate device or leaked secret |
| 13 · Central IP address management | 1HB | Allocate nonoverlapping prefixes centrally | — | prefixes | pool exclusions | prefixes | Reject overlapping and concurrent duplicate allocations |
| 14 · Configuration compliance | 1SP | Enforce approved configurations | 11 | compliance | policy bundle | violations | Detect prohibited drift in a fixture and accept baseline |
| 15 · Automated drift detection | 1SB | Detect unattended deviations | 14 | changes | interval and approved exceptions | drift_events | Change one router, produce one deduplicated finding |
| 16 · Scheduled configuration backups | 1SB | Keep verified backup generations | — | backups | retention, schedule and storage cap | backup_index | Interrupt a capture, retain the last complete generation |
| 17 · Advanced rollback workflows | 1HB | Recover multi-router changes safely | 14,16 | rollback | device allowlist and canary order | change_jobs | Inject partial failure, restore all original hashes and forwarding |
| 18 · Zero-touch provisioning simulation | 2HP | Onboard isolated simulated devices | 11,13 | provision | bootstrap profile and inventory ID | provision_jobs | Reject unknown IDs and prove deterministic authorized boot |

## Monitoring and reliability

Requires lab/collect.py, lab/monitor.py, monitor/ rules and provisioning, lab/history.py and lab/diagnosis.py. Add monitoring adapters beside monitor/exporter.py. Use history migrations for durable records.

| ID and feature | Code | Purpose | Needs | API | Config | DB migration | Test and acceptance |
|---|---|---|---|---|---|---|---|
| 19 · Advanced Prometheus integration | 1SB | Scale metrics beyond the ship edge | — | Prometheus query | target labels, cardinality limits | — | Reconcile every enabled target against inventory and bound series |
| 20 · Grafana Loki | 2SP | Search correlated router logs | 19 | Loki query | local redaction and retention | — | Find a link event by run ID without sensitive text |
| 21 · Alertmanager | 1SB | Group alerts and route escalations | 19 | Alertmanager v2 | inhibition and local receiver | notifications | One grouped alert and clear reach a local test sink |
| 22 · SNMP telemetry | 2SP | Collect approved device counters | 19 | SNMPv3 adapter | allowlist and external credential reference | — | Check rollover and timeout with an isolated agent |
| 23 · Historical performance analytics | 1SB | Compare time windows | 19 | telemetry | aggregation and retention | sample_rollups | Compare percentiles with retained raw measurements, preserve gaps |
| 24 · Service-level objectives | 1SP | Track reliability objectives | 23 | objectives | target and error budget | slo_windows | Hand-check loss windows and exclude missing samples |
| 25 · Incident correlation | 1HB | Associate related outages | 20,21 | diagnoses | time window and topology key | incident_links | Link simultaneous upstream faults, separate independent failures |
| 26 · Advanced disaster recovery | 1HP | Recover monitoring and history after loss | 16,81 | recovery | restore target and checksums | restore_runs | Restore into an empty directory and measure recovery time and lost records |
| 27 · Capacity planning | 2SB | Predict safe profile sizes | 23 | capacity | memory and disk budgets | resource_samples | Compare estimates with measured fleet use and refuse unsafe starts |
| 28 · Detailed incident postmortems | 1SB | Preserve incident learning | 25 | postmortems | review template | postmortems | Reconstruct impact, actions and verified recovery for a known cut |

## Controlled AI

Requires the read-only DiagnosticProvider in lab/diagnosis.py, measured history and a proposed lab/analytics.py adapter. Keep the rule engine authoritative. No command generation path to Docker. Local CPU and RAM limits, optional GPU only. Keep inference off by default.

| ID and feature | Code | Purpose | Needs | API | Config | DB migration | Test and acceptance |
|---|---|---|---|---|---|---|---|
| 29 · Local Ollama integration | 3HP | Offer optional offline reasoning | — | Ollama local generate | model ID, timeout and memory cap | — | Remove the model, demonstrate rule fallback and no external traffic |
| 30 · Natural language network queries | 3SP | Answer bounded operational questions | 29 | queries | allowed read intents | — | Reject command requests and cite sample IDs for answers |
| 31 · AI-assisted root cause analysis | 3HP | Rank hypotheses after outages | 25,29 | diagnoses | allowed evidence fields | — | On known and unknown incidents trace claims or abstain |
| 32 · Anomaly detection | 2HP | Flag unusual telemetry changes | 23 | anomalies | baseline window and thresholds | anomalies | Score held-out normal and fault runs, report false positives |
| 33 · Predictive failure analysis | 3HP | Forecast risk only with adequate data | 32 | predictions | forecast horizon and split | model_evaluations | Compare chronological holdout to naive baseline and abstain on insufficient data |
| 34 · Incident summarization | 3SP | Condense long incident traces | 28,29 | summaries | redaction and output limit | — | Match every stated timestamp and state to the event log |
| 35 · Evidence-based recommendations | 2HB | Ground remediation in verifiable facts | 25 | diagnoses | reviewed runbooks | — | Every proposed remedy cites a measured fact and never executes itself |

## Offline cloud infrastructure

Requires Terraform CLI and a proposed cloud/ module tree linked to the ARCHITECTURE.md prefix plan. Use mock providers, validation and local tests without cloud credentials, remote state, apply, billing or paid services. API column identifies future provider contracts only.

| ID and feature | Code | Purpose | Needs | API | Config | DB migration | Test and acceptance |
|---|---|---|---|---|---|---|---|
| 36 · Terraform | 2SP | Provide reproducible offline IaC | — | Terraform CLI | provider constraints and lock | — | Run fmt, validate and mocked plan with no account |
| 37 · Google Cloud VPC | 2HP | Separate cloud address domains | 36,13 | Compute networks | regions, pools and subnet modes | — | Reject overlaps with ship, HQ and DC CIDRs |
| 38 · Cloud Router | 2HP | Exchange approved hybrid routes | 37 | Cloud Routers | private ASN and adverts | — | Assert exact exported prefixes in mocked plan |
| 39 · Cloud NAT | 2SP | Control private-service egress | 38 | Cloud NAT | source subnets and ports | — | Check only approved subnets use translation |
| 40 · VPN architecture | 2HP | Design redundant encrypted paths | 38 | HA VPN | tunnel endpoints and external key references | — | Validate paired tunnels and backup route selection offline |
| 41 · IAM | 1HP | Minimize cloud privileges | 36 | IAM | service roles and bindings | — | Policy tests reject owner grants and public principals |
| 42 · Firewall policy architecture | 1HP | Constrain east-west access | 37 | firewall rules | service tags and ports | — | Allow explicit flows only, reject universal inbound policy |
| 43 · Hybrid cloud connectivity | 2HP | Join the lab plan to the cloud design | 40,41,42 | routes | allowed hybrid prefixes | — | Simulate tunnel loss with surviving filtered route |
| 44 · Cloud monitoring | 2SP | Relate cloud metrics to operations | 19,37 | Cloud Monitoring | metric mappings | — | Ingest sanitized recorded samples and handle missing series |

## Cruise ship operations

Requires the segmented profile and existing lab/segments.py, inventory and incident records. Proposed operations/ adapters and frontend/src/Operations.tsx present isolated exercises. All identities, hotel and payment data must be synthetic. No connection to personal or ship production systems.

| ID and feature | Code | Purpose | Needs | API | Config | DB migration | Test and acceptance |
|---|---|---|---|---|---|---|---|
| 45 · Windows Server integration | 2SP | Document and validate a shore server adapter | 1 | WinRM fixture | sandbox role mapping | — | Verify reachability and permission denial using isolated fixtures |
| 46 · Active Directory | 2HP | Model directory services and groups | 45 | LDAP fixture | test domain and groups | directory_refs | Check join, group lookup and disabled account rejection |
| 47 · Linux server administration | 1SB | Operate Linux service workloads | — | service status | service allowlist | — | Detect a stopped lab daemon and verify recovery |
| 48 · User account management | 2SP | Model onboarding and offboarding | 46,60 | accounts | lifecycle roles | account_events | Disable a synthetic staff member and reject subsequent access |
| 49 · File sharing | 2SP | Protect shared department files | 46 | SMB fixture | share ACLs | — | Allow crew share and deny passenger access |
| 50 · Network printer administration simulation | 2SP | Troubleshoot peripheral outages | 1 | IPP fixture | test queues and VLAN | printer_jobs | Queue a sample job, detect offline status and recover |
| 51 · Helpdesk ticket management | 1SP | Track faults to closure | 60 | tickets | severity and assignment rules | tickets | Open from incident, assign and close only with resolution |
| 52 · Asset management | 1SB | Track equipment and ownership | 13 | assets | types and assignment rules | assets | Reconcile asset IDs against inventory, reject duplicates |
| 53 · Guest internet management | 2HP | Enforce guest access boundaries | 1,4 | guest sessions | expiry and guest pool | guest_sessions | Expire a synthetic session and prohibit management reachability |
| 54 · Bandwidth allocation | 2HB | Divide constrained WAN capacity | 4,10 | queues | class budgets | — | Measure class throughput under congestion within declared bounds |
| 55 · Hotel management integration simulation | 3SP | Demonstrate hotel system exchanges | 51 | mock PMS | event mapping and test tenant | hotel_events | Replay duplicate mock check-ins without duplicate tickets |
| 56 · Point-of-sale network isolation | 1HB | Protect billing services | 1 | policy checks | POS allowlist and deny logs | — | Permit a mock transaction only from billing and deny guest access |
| 57 · Ship-to-shore incident escalation | 2SP | Reliably relay major incidents | 21,51 | escalations | severity and retry policy | outbox | Simulate shore disconnection, deliver once to a local receiver on recovery |
| 58 · IT shift handover | 1SP | Transfer responsibility between shifts | 51 | shift reports | shift boundaries and UTC | handoffs | Open tickets, owners and unresolved faults survive handoff |
| 59 · Backup and business continuity | 1HP | Keep essential ship IT services recoverable | 26,47 | continuity | service tiers and offline copies | continuity_runs | Isolate shore, restore critical local services and record time |

## Software engineering

Requires lab/backend.py, lab/control.py, lab/history.py, frontend/src/, tests/ and .github/workflows/checks.yml. Maintain local loopback defaults and backward-compatible GET aliases. Use a separate migration for any table changes.

| ID and feature | Code | Purpose | Needs | API | Config | DB migration | Test and acceptance |
|---|---|---|---|---|---|---|---|
| 60 · Advanced role-based permissions | 1HB | Separate shared operator and auditor capabilities | — | sessions and roles | identity provider, permissions and expiry | users, grants | Exercise a deny-by-default role matrix including expired grants |
| 61 · Audit trails | 1SB | Trace every privileged change | — | audit | retention and redaction | audit_events | Correlate accepted and denied operations without storing authorization headers |
| 62 · API versioning | 1SB | Manage API evolution beyond v1 aliases | — | OpenAPI v1 and v2 | deprecation windows | — | Replay saved v1 contracts during a v2 rollout |
| 63 · Automated integration testing | 1SB | Exercise more failures on isolated runners | — | test harness | fault matrix and resource gates | — | Repeat success, refusal and teardown cases with no residual nodes |
| 64 · CI/CD improvements | 1SB | Build verifiable releases | 63 | GitHub Actions | artifact checks and approval gates | — | Prove build provenance and block unauthorized publication |
| 65 · Advanced dashboard analytics | 2SB | Explore service trends by site | 23 | analytics | time windows and filters | — | Match aggregates to measured data on selected run IDs |
| 66 · Exportable reports | 2SP | Share redacted evidence | 23 | reports | formats and excluded fields | — | Export CSV and PDF with units, scope and no sensitive content |
| 67 · Accessibility improvements | 1SB | Support keyboard and assistive navigation | — | — | focus, contrast and motion preferences | — | Complete the demo by keyboard and verify non-color status cues |
| 68 · Performance optimization | 1SB | Control latency and RAM use | 27 | healthz | budgets, paging and retention | — | Repeat fleet and viewer load tests within an explicit laptop budget |

## Career and learning

Requires verified examples from DEMO.md, TEST_RESULTS.md and ARCHITECTURE.md. Proposed docs/learning/ and docs/career/ are documentation-only, without runtime APIs, configuration or database changes. Each check includes human review against the implementation.

| ID and feature | Code | Purpose | Needs | API | Config | DB migration | Test and acceptance |
|---|---|---|---|---|---|---|---|
| 69 · 100 networking interview questions | 2LP | Practice protocol fundamentals | — | — | — | — | Count 100 unique answered questions and review routing examples |
| 70 · 50 project-specific interview questions | 2LP | Defend implementation choices | — | — | — | — | Count 50 answered questions with evidence or module references |
| 71 · 25 practical troubleshooting exercises | 2SP | Rehearse fault isolation | — | — | — | — | Run 25 scoped exercises with reproducible symptoms, resolution and cleanup |
| 72 · 20 network design questions | 2SP | Explain architecture tradeoffs | — | — | — | — | Review 20 distinct designs with constraints and alternatives |
| 73 · 10 live demonstration scenarios | 2SB | Provide repeatable demonstrations | — | — | — | — | Time 10 scenarios with setup, proof and recovery |
| 74 · 30-day practical learning roadmap | 2LP | Organize deliberate practice | 69,70,71 | — | — | — | Verify 30 days with one measurable objective per day |
| 75 · Simple English and Hinglish documentation | 2LB | Make the portfolio approachable | — | — | — | — | Cross-check both languages against identical commands and outcomes |
| 76 · Google networking interview preparation | 2SP | Practice implementation and operations interviews | 69,72 | — | — | — | Rehearse a design and incident round with a scoring rubric |
| 77 · Cruise ship IT interview preparation | 2SP | Practice ship IT escalation and continuity | 58,59 | — | — | — | Score a simulated guest outage and shift transition |
| 78 · Resume and LinkedIn project descriptions | 1LB | Describe demonstrated work accurately | — | — | — | — | Review a short CV and longer profile version against recorded evidence |

## Additional original scope retained

Requires lab/history.py, lab/backend.py, lab/fleet.py, frontend/src/ and the operations console. See PROJECT_SPEC.md for the original 0–16 gates. These IDs preserve older requirements outside the master feature list.

| ID and feature | Code | Purpose | Needs | API | Config | DB migration | Test and acceptance |
|---|---|---|---|---|---|---|---|
| 79 · Simultaneous live multi-ship monitoring | 1HB | Collect from all selected ship edges | 19 | fleet status | per-site polling budgets | sample site IDs | Match a live five-site fault to only the affected ship |
| 80 · Authenticated WebSocket event delivery | 2HP | Deliver authorized real-time events | 60 | WebSocket events | session scope and reconnect cursor | event offsets | Reconnect after a missed alert with no duplication or cross-role leak |
| 81 · PostgreSQL storage and reversible migration | 2HP | Offer a multi-user database adapter | 62 | History repository | optional PostgreSQL DSN reference | relational schema and data import | Compare incident and telemetry queries after migration and reversal |
| 82 · Tailwind and optional visual effects | 3SP | Optional styling and advanced visualization | 67 | — | Tailwind and effects flag | — | Verify parity with existing responsive layouts and reduced motion |
| 83 · Extended diagrams, captures and walkthroughs | 2SP | Preserve deeper topology and learning artifacts | 73 | — | diagram presets | — | Cross-check annotated packet journeys and captured outputs against evidence |
