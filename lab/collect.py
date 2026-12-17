"""Run a disposable monitored network. Only --drill deliberately cuts a link."""
import argparse
import signal
import subprocess
import time

from automation import checksums, devices, ROUTERS, running
from check import expect, metadata, ospf, parallel, snapshot, wait_for, wiring
from history import History
from incident import CUT, interrupt
from model import NODES, PROVIDERS
from monitor import managed, monitors, sample
from og import inventory, on, require_lab


def describe(stack):
    planned = devices()
    actual = wait_for(lambda: parallel(NODES, wiring))
    expect(all(actual[n] == planned[n]["ports"] for n in planned), "device plan mismatch")
    return {"runtime": metadata(), "profile": "lite", "devices": planned,
            "config_sha256": checksums(parallel(ROUTERS, running)),
            "grafana": wait_for(stack.dashboard, timeout=60)}


def read_optional(fn):
    try:
        return fn()
    except (RuntimeError, AssertionError, KeyError, ValueError, subprocess.TimeoutExpired):
        return None


def classify(metrics, provider, checks, alerts):
    if not metrics["og_probe_success"] or not provider:
        return "down"
    if (metrics["og_loss_percent"] or provider != "wan-a" or alerts != []
            or not all(checks.values())):
        return "degraded"
    return "healthy"


def collect(stack):
    require_lab()
    metrics = sample()
    selected = [w for w in PROVIDERS if metrics['og_provider_in_use{provider="'+w+'"}']]
    provider = selected[0] if len(selected) == 1 else None
    queries = {
        "ship-edge": lambda: ospf("ship-edge"),
        "hq-edge": lambda: ospf("hq-edge"),
        "prometheus": stack.providers,
        "grafana": lambda: stack.get(3000, "/api/health")["database"],
        "alerts": stack.alerts,
    }
    results = parallel(queries, lambda key: read_optional(queries[key]))
    alerts = results["alerts"]
    checks = {"grafana": results["grafana"] == "ok", "alertmanager": alerts is not None,
              "prometheus_matches_fib": provider is not None and results["prometheus"] == [provider],
              "ship_ospf": bool(results["ship-edge"]), "hq_ospf": bool(results["hq-edge"])}
    for w in PROVIDERS:
        checks[w+"_bgp"] = bool(metrics['og_bgp_established{provider="'+w+'"}'])
    return {"measured": metrics["og_sample_timestamp_seconds"], "observed": time.time(),
            "metrics": metrics, "provider": provider, "alerts": alerts, "checks": checks,
            "prometheus_providers": results["prometheus"],
            "health": classify(metrics, provider, checks, alerts)}


def reached(row, phase):
    if phase == "fault":
        return (row["provider"] == "wan-b" and row["checks"]["prometheus_matches_fib"]
                and not row["checks"]["wan-a_bgp"] and row["checks"]["wan-b_bgp"]
                and row["health"] == "degraded" and "PrimaryWanLost" in (row["alerts"] or []))
    return row["health"] == "healthy"


def run(history, mode, checkpoint=lambda *args: None):
    run_id = None
    outcome = "failed"
    try:
        with managed() as stack:
            run_id = history.start(mode, describe(stack))
            print(f"Monitoring run {run_id} ({mode})", flush=True)

            def tick():
                row = collect(stack)
                history.record(run_id, row)
                return row

            def verify(phase):
                deadline = time.monotonic()+75
                while time.monotonic() < deadline:
                    row = tick()
                    if reached(row, phase):
                        print(phase, row["provider"], row["health"], row["alerts"], flush=True)
                        checkpoint(phase, run_id, row)
                        return
                    time.sleep(.5)
                raise RuntimeError("timed out verifying "+phase)

            if mode == "watch":
                while True:
                    row = tick()
                    print(row["health"], row["provider"], row["alerts"], flush=True)
                    time.sleep(3)
            elif mode == "drill":
                verify("healthy")
                require_lab()
                try:
                    on(*CUT, "down")
                    verify("fault")
                    wait_for(lambda: snapshot(True))
                finally:
                    on(*CUT, "up")
                verify("recovery")
                wait_for(snapshot)
            else:
                raise ValueError("unknown collector mode")
        expect(not inventory() and not monitors(), "incomplete teardown")
        outcome = "complete"
        return run_id
    except KeyboardInterrupt:
        outcome = "stopped"
        raise
    finally:
        if run_id is not None:
            history.finish(run_id, outcome)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--watch", action="store_true", help="sample until Ctrl+C")
    mode.add_argument("--drill", action="store_true", help="one guarded failover and recovery")
    args = parser.parse_args()
    signal.signal(signal.SIGTERM, interrupt)
    try:
        run(History(), "drill" if args.drill else "watch")
    except KeyboardInterrupt:
        print("Collection interrupted. Check the owned lab inventory.")
