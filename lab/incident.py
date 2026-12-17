"""Exercise a real ship uplink loss. The test never installs a replacement route."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import re
import signal
from time import monotonic, sleep

from check import bgp, edges, expect, metadata, parallel, save, snapshot, stamp, wait_for
from model import CLIENT, PROVIDERS, SITES, other
from og import PREFIX, call, on, require_lab
from segments import verify_zones

CUT = ("ship-edge", "ip", "link", "set", "eth2")
COUNT = 100
INTERVAL = 0.10


def summarize(text):
    summary = re.search(r"(\d+) packets transmitted, (\d+) packets received", text)
    replies = re.findall(r"seq=(\d+) ttl=(\d+) time=([0-9.]+) ms", text)
    expect(summary and int(summary[1]) == COUNT, "short probe train")
    seq = [int(seq) for seq, _, _ in replies]
    expect(len(set(seq)) == len(seq) == int(summary[2]), "inconsistent ICMP counters")
    expect(0 in seq and COUNT-1 in seq, "probe did not span transition")
    missing = sorted(set(range(COUNT)) - set(seq))
    return {"sent": COUNT, "received": len(seq), "lost_sequences": missing,
            "loss_pct": round(100*len(missing)/COUNT, 3), "interval_requested_ms": 1000*INTERVAL,
            "ttl_values": sorted({int(x[1]) for x in replies}),
            "rtt_summary": text.splitlines()[-1], "summary": summary[0]}


def flow(site, start):
    t = monotonic()
    output = on(site+"-pc", "ping", "-c", str(COUNT), "-i", str(INTERVAL), "-W", "1",
                CLIENT[other(site)], timeout=25)
    end = monotonic()
    return dict(summarize(output), launched_s=round(t-start, 3), ended_s=round(end-start, 3))


def timed_check(trigger, check):
    result = wait_for(check, timeout=25)
    return round((monotonic()-trigger)*1000, 1), result


def transition(state, expected):
    start = monotonic()
    with ThreadPoolExecutor(max_workers=4) as pool:
        probes = {s: pool.submit(flow, s, start) for s in SITES}
        sleep(1.4)
        expect(not any(p.done() for p in probes.values()), "probes ended too early")
        trigger = monotonic()
        on(*CUT, state)
        link_returned = monotonic()
        # Independently observe installed forwarding and FRR's valid paths on both edges.
        fib = pool.submit(timed_check, trigger, lambda: edges(expected))
        rib = pool.submit(timed_check, trigger, lambda: parallel(
            SITES, lambda site: bgp(site+"-edge", state == "down")))
        flags = on("ship-edge", "cat", "/sys/class/net/eth2/operstate")
        expect(flags == state, "link state does not match requested state")
        fib_ms, observed = fib.result()
        bgp_ms, bgp_state = rib.result()
        expect(not any(p.done() for p in probes.values()), "transition exceeded probe window")
        samples = {s: p.result() for s, p in probes.items()}
    return {"link": "ship-edge:eth2", "operstate": flags, "trigger_s": round(trigger-start, 3),
            "link_command_ms": round((link_returned-trigger)*1000, 1),
            "both_fibs_observed_ms": fib_ms, "both_bgp_tables_observed_ms": bgp_ms,
            "edge_bgp": bgp_state,
            "edge_fib": observed, "flows": samples}


def counters(wan):
    # Both links on the selected provider must actually receive traffic.
    return [int(i) for i in on(wan, "cat", "/sys/class/net/eth1/statistics/rx_packets",
                               "/sys/class/net/eth2/statistics/rx_packets").split()]


def prove_path(selected):
    before = parallel(PROVIDERS, counters)
    packets = 25
    output = on("ship-pc", "ping", "-q", "-c", str(packets), "-i", "0.04", "-W", "1", CLIENT["hq"])
    after = parallel(PROVIDERS, counters)
    expect(f"{packets} packets received" in output, "loss during stable forwarding")
    delta = {p: [x-y for x, y in zip(after[p], before[p])] for p in PROVIDERS}
    expect(min(delta[selected]) >= packets, f"selected WAN did not carry burst {delta}")
    expect(all(max(delta[p]) < packets for p in PROVIDERS if p != selected),
           f"unexpected traffic on standby {delta}")
    return {"rx_delta_by_provider_ship_and_hq": delta, "burst": output.splitlines()[-2]}


def phase(failed, segmented):
    data = wait_for(lambda: snapshot(failed))
    data["forwarding"] = prove_path(data["selected"])
    if segmented:
        data["segments"] = verify_zones()
    return data


def interrupt(*_):
    raise KeyboardInterrupt


def exercise(name="incident"):
    require_lab()
    profile = call("docker", "inspect", "-f", '{{index .Config.Labels "oceangrid.profile"}}',
                   PREFIX+"ship-pc")
    segmented = profile == "segmented"
    if segmented:
        name = "segmented-" + name
    result = {"runtime": metadata(), "profile": profile, "before": phase(False, segmented)}
    print("Primary path and standby confirmed", flush=True)
    try:
        result["cut"] = transition("down", "wan-b")
        result["backup"] = phase(True, segmented)
        print("Ship A down, verified B in both directions", flush=True)
        result["restore"] = transition("up", "wan-a")
    finally:
        on(*CUT, "up")
    result["after"] = phase(False, segmented)
    result["completed_utc"] = stamp()
    save(name, result)
    for key in ("cut", "restore"):
        event = result[key]
        print(key, event["both_fibs_observed_ms"], "ms FIBs,",
              event["both_bgp_tables_observed_ms"], "ms BGP tables, lost",
              {s: flow["lost_sequences"] for s, flow in event["flows"].items()})


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, interrupt)
    parser = argparse.ArgumentParser()
    parser.add_argument("--name", choices=("incident", "regression"), default="incident")
    exercise(parser.parse_args().name)
