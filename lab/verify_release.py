"""Verify the real protected operator route from an empty lab without printing credentials."""
import secrets
import time

from check import expect, save, stamp
from monitor import monitors
from og import inventory
from verify_api import local_api


def verify():
    phrase = secrets.token_urlsafe(32)
    headers = {"Authorization": "Bearer "+phrase}
    endpoint = "/api/v1/drills"
    body = {"confirm": "ship-wan-a-drill"}
    evidence = {"utc": stamp()}
    with local_api(phrase) as client:
        expect(client.post(endpoint, json=body).status_code == 401, "missing operator guard")
        expect(client.post(endpoint, json=body, headers=headers).status_code == 202, "launch rejected")
        expect(client.post(endpoint, json=body, headers=headers).status_code == 403, "one-shot reuse")
        deadline = time.monotonic()+360
        while time.monotonic() < deadline:
            state = client.get(endpoint).raise_for_status().json()["state"]
            if state != "running":
                break
            time.sleep(1)
        expect(state == "complete", "drill did not complete")
        run = client.get("/api/v1/runs?limit=1").raise_for_status().json()[0]
        expect(run["state"] == "complete" and run["mode"] == "drill", "no completed run")
        diagnosis = next(d for d in client.get("/api/v1/diagnoses").json()
                         if d["run_id"] == run["id"] and d["incident"] == "PrimaryWanLost")
        expect(diagnosis["verified_at"] and "down" in diagnosis["cause"], "unsupported diagnosis")
        rows = client.get("/api/v1/telemetry", params={"run_id":run["id"]}).json()[::-1]
        link = 'og_interface_up{provider="wan-a"}'
        states = [r["metrics"][link] for r in rows]
        expect(states[0] == states[-1] == 1 and 0 in states, "interface never transitioned")
        expect(not inventory() and not monitors(), "incomplete teardown")
        evidence.update(authorization=[401,202,403], diagnosis=diagnosis, interface_up=states,
                        samples=rows, grafana=run["metadata"]["grafana"], remaining_containers=0)
    save("release-drill", evidence)


if __name__ == "__main__":
    verify()
