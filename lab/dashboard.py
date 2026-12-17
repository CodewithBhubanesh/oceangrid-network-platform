"""Export an offline replay or serve the local read-only WAN console."""
import argparse
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import threading

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "dashboard.html"
EVENTS = ("healthy", "fault", "recovery")


def compact(report):
    rows = []
    for m in report["samples"]:
        row = {k: m.get("og_"+k) for k in ("rtt_ms", "jitter_ms", "loss_percent", "probe_success")}
        row["ts"] = m["og_sample_timestamp_seconds"]
        for tag in "ab":
            label = '{provider="wan-'+tag+'"}'
            row[tag] = m["og_provider_in_use"+label]
            row[tag+"_peer"] = m["og_bgp_established"+label]
            row[tag+"_tx"] = m["og_wan_tx_bytes_total"+label]
        rows.append(row)
    events = []
    for key in EVENTS:
        if key in report:
            event = report[key]
            ts = datetime.fromisoformat(event["utc"]).timestamp()
            index = max((i for i, row in enumerate(rows) if row["ts"] <= ts), default=0)
            events.append(dict(event, key=key, index=index))
    return {"rows": rows, "events": events}


def export():
    report = json.loads((ROOT/"evidence/monitoring.json").read_text())
    data = json.dumps(compact(report), separators=(",", ":"), allow_nan=False).replace("<", "\\u003c")
    page = PAGE.read_text(encoding="utf-8")
    html, count = re.subn(r'(?<=id="record">).*?(?=</script>)', lambda _: data, page, count=1)
    if count != 1:
        raise ValueError("missing recording slot")
    PAGE.write_text(html, encoding="utf-8")


class View(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            body, kind = PAGE.read_bytes(), "text/html; charset=utf-8"
        elif self.path == "/api/state":
            body, kind = self.server.state, "application/json"
        else:
            return self.send_error(404)
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def serve(live=False, port=8765):
    with ThreadingHTTPServer(("127.0.0.1", port), View) as http:
        def update(mode, data=None):
            http.state = json.dumps({"mode": mode, "data": compact(data) if data else None},
                                    allow_nan=False).encode()
        update("starting" if live else "replay")
        threading.Thread(target=http.serve_forever, daemon=True).start()
        print(f"OceanGrid at http://127.0.0.1:{http.server_port}/ (Ctrl+C stops)", flush=True)
        try:
            if live:
                import monitor
                result = monitor.main(lambda d: update("live", d), "dashboard-run")
                update("complete", result)
            threading.Event().wait()
        except KeyboardInterrupt:
            print("Operator view stopped")
        finally:
            http.shutdown()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--live", action="store_true", help="deploy and run one guarded WAN failure")
    mode.add_argument("--export", action="store_true", help="embed the committed monitoring record")
    args = parser.parse_args()
    if args.export:
        export()
    else:
        serve(args.live)
