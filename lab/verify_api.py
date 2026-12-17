"""Live acceptance check using real loopback HTTP and an isolated WAN cut."""
from contextlib import contextmanager
from importlib.metadata import version
import signal
import socket
import threading
import time

import httpx
import uvicorn

from backend import create_app
from check import expect, save, stamp
from collect import run
from history import History
from incident import interrupt
from og import inventory
from monitor import monitors


@contextmanager
def local_api(operator=None):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
        server = uvicorn.Server(uvicorn.Config(create_app(History(), operator), access_log=False,
                                               log_level="warning", loop="asyncio"))
        thread = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
        thread.start()
        try:
            deadline = time.monotonic()+8
            while not server.started and thread.is_alive() and time.monotonic() < deadline:
                time.sleep(.05)
            expect(server.started, "API failed to start")
            with httpx.Client(base_url=f"http://127.0.0.1:{port}", trust_env=False) as client:
                yield client
        finally:
            server.should_exit = True
            thread.join(timeout=8)
            expect(not thread.is_alive(), "API failed to stop")


def verify():
    history = History()
    result = {"started": stamp(), "fastapi": version("fastapi"), "uvicorn": version("uvicorn")}
    with local_api() as client:
        expect(client.get("/healthz").status_code == 200, "storage check")
        expect(client.post("/api/status").status_code == 405, "unexpected write operation")

        def check(phase, run_id, row):
            status = client.get("/api/status").raise_for_status().json()
            expect(status["run_id"] == run_id and status["live"] and status["last_sample"] == row,
                   "API did not return the measured sample")
            code = client.get("/readyz").status_code
            expect(code == (503 if phase == "fault" else 200), "readiness disagrees")
            events = client.get(f"/api/incidents?run_id={run_id}").raise_for_status().json()
            primary = [e for e in events if e["name"] == "PrimaryWanLost"]
            target = {"healthy": [], "fault": ["open"], "recovery": ["resolved"]}[phase]
            expect([e["state"] for e in primary] == target, "unexpected incident history")
            result[phase] = {"http_ready": code, "sample": row, "primary_incidents": primary}

        run_id = run(history, "drill", check)
        run_info = client.get("/api/runs?limit=1").raise_for_status().json()[0]
        expect(run_info["id"] == run_id and run_info["state"] == "complete", "run state")
        devices = client.get("/api/devices").raise_for_status().json()["devices"]
        expect(len(devices) == 8 and devices == run_info["metadata"]["devices"], "inventory mismatch")
        result["run"] = run_info
        events = client.get(f"/api/incidents?run_id={run_id}").raise_for_status().json()
        samples = client.get(f"/api/telemetry?run_id={run_id}&limit=200").raise_for_status().json()
        expect(len(samples) >= 3, "missing history")
        result["samples_recorded"] = len(samples)

    with local_api() as restarted:
        expect(restarted.get(f"/api/incidents?run_id={run_id}").json() == events,
               "incident history missing after restart")
        expect(restarted.get(f"/api/telemetry?run_id={run_id}&limit=200").json() == samples,
               "telemetry missing after restart")
        status = restarted.get("/api/status").json()
        expect(not status["live"] and status["health"] == "offline", "stale live state")
        expect(restarted.get("/readyz").status_code == 503, "inactive collector marked ready")
    expect(not inventory() and not monitors(), "leftover containers")
    result.update(restart_history_verified=True, after_shutdown=status["health"],
                  remaining_containers=0, completed=stamp())
    save("api-rerun", result)


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, interrupt)
    verify()
