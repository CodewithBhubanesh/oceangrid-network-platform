"""Deterministic, read-only findings. Providers never execute a remedy."""
from typing import Protocol


class DiagnosticProvider(Protocol):
    def explain(self, event: dict, samples: list[dict]) -> dict: ...


class Rules:
    def explain(self, event, samples):
        name, opened = event["name"], event["opened"]
        rows = sorted((s for s in samples if s["run_id"] == event["run_id"]
                       and s["observed"] >= opened), key=lambda r: r["observed"])
        initial = next((r for r in rows if r["observed"] == opened and
                        name in (r["alerts"] or [])), None)
        facts = [f"Alertmanager observed {name}"]
        cause = "Insufficient evidence to identify a cause."
        affected = ["Unknown"]
        action = "Review the raw alert and collect a fresh route and probe sample."
        if initial:
            checks, metrics = initial["checks"], initial["metrics"]
            facts.append("Selected path: "+str(initial["provider"]))
            loss = metrics.get("og_loss_percent")
            if loss is not None:
                facts.append(f"Ship to HQ probe loss: {loss}%")
            if name == "PrimaryWanLost" and checks.get("wan-a_bgp") is False:
                facts.append("WAN A eBGP not established")
                cause = "Ship edge lost its primary eBGP adjacency."
                link = metrics.get('og_interface_up{provider="wan-a"}')
                if link == 0:
                    facts.append("Ship edge primary interface reported down")
                    cause = "The ship's primary uplink is down, interrupting BGP peering."
                affected = ["Primary ship-to-shore path", "WAN redundancy"]
                if initial["provider"] == "wan-b" and metrics.get("og_probe_success") == 1:
                    facts.append("HQ remained reachable via WAN B")
                action = ("Inspect ship-edge eth2 and its WAN A neighbor. Let the drill restore the link. "
                          "Confirm both peers, primary selection and successful HQ probes.")
            elif name == "ShipUnreachable":
                affected = ["Ship IT to HQ"]
                cause = ("No installed WAN next hop." if not initial["provider"] else
                         "Forwarding or endpoint failure despite an installed route.")
                action = "Check both edge routes, OSPF neighbors, access policy and endpoint state."
            elif name == "CollectorStale":
                cause = "Telemetry stopped refreshing."
                affected = ["Visibility and alerting"]
                action = "Check the collector, exporter and Prometheus target before interpreting traffic."
        recovery = None
        for row in rows:
            if not event["resolved"] or row["observed"] < event["resolved"]:
                continue
            if name in (row["alerts"] or []):
                break  # A subsequent incident cannot prove recovery of this one.
            if (initial and row["alerts"] == [] and row["health"] == "healthy"
                    and row["provider"] == "wan-a" and row["metrics"].get("og_loss_percent") == 0
                    and row["metrics"].get("og_probe_success") == 1
                    and all(row["checks"].get(k) for k in
                            ("wan-a_bgp", "wan-b_bgp", "ship_ospf", "hq_ospf", "prometheus_matches_fib"))):
                recovery = row["observed"]
                facts.append("After clearance: both peers up, WAN A selected, 0% sampled loss")
                break
        return {"incident_id": event["id"], "run_id": event["run_id"], "incident": name,
                "cause": cause, "affected": affected, "evidence": facts, "recommendation": action,
                "verified_at": recovery, "source": "rules-v1"}
