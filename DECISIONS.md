# Decision log

1. Isolate every namespace with Docker network mode none. Use explicit veth links and local Docker exec. Skip unused management networking. No host route, physical interface, published port or cloud dependency.
2. Use two access routers so OSPF actually carries LAN routes. Use independent provider ASes and mirrored policy to make return-path failures observable. Prefer primary by local preference on both sides.
3. Reuse one immutable FRR image for routers and tool-only endpoints. Run only the needed daemons. No extra appliance image or Docker Desktop. Keep generated files outside Git.
4. Record actual route and traffic samples with monotonic times. Local timing includes Docker and host scheduling. A link cut tests carrier loss, not satellite impairment or provider blackholing.
5. The four-day gate prioritizes live telemetry, reliability and a reproducible operator view. Preserve all earlier network work and defer optional expansion.
6. Use a standalone HTML replay and a local read-only HTTP view to demonstrate measurements without exposing Grafana or Docker. Retain the richer application platform in the backlog. Preserve the original monitoring baseline when rerunning headless drills.
7. For the 16 GB single-user machine use SQLite and a separate read-only FastAPI process. Avoid an extra database service during the demo. Preserve the later PostgreSQL and authenticated streaming scope.
8. The v1 foundation keeps loopback viewer access and opts into a single predefined operator action through a temporary interactive passphrase. Keep local diagnosis deterministic and read-only. A reported recovery requires primary forwarding, healthy peers and a successful probe after alert clearance.
