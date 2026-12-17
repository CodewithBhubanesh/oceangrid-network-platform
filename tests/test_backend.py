"""HTTP contract tests using a temporary SQLite database and no Docker."""
from pathlib import Path
from tempfile import TemporaryDirectory
from time import time
from unittest import IsolatedAsyncioTestCase

import httpx

from backend import CONSOLE, create_app
from history import History, STALE_SECONDS


class APIContract(IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.history = History(Path(folder.name)/"api.sqlite3")
        self.client = httpx.AsyncClient(base_url="http://127.0.0.1", trust_env=False,
                                        transport=httpx.ASGITransport(app=create_app(self.history)))
        self.addAsyncCleanup(self.client.aclose)

    async def test_empty_history_and_status(self):
        get = self.client.get
        self.assertEqual((await get("/healthz")).status_code, 200)
        self.assertEqual((await get("/readyz")).status_code, 503)
        self.assertIsNone((await get("/api/status")).json()["last_sample"])
        for endpoint in ("runs", "incidents", "telemetry"):
            self.assertEqual((await get("/api/"+endpoint)).json(), [])
        self.assertEqual((await get("/api/devices")).json()["devices"], {})

    async def test_console_boundary(self):
        get = self.client.get
        index = await get("/")
        if (CONSOLE/"index.html").exists():
            self.assertEqual(index.status_code, 200)
            self.assertIn("OceanGrid", index.text)
            for asset in (CONSOLE/"assets").iterdir():
                response = await get("/assets/"+asset.name)
                self.assertEqual(response.status_code, 200)
                self.assertIn("immutable", response.headers["cache-control"])
        else:
            self.assertEqual(index.status_code, 404)
        for path in ("/.run/history.sqlite3", "/lab/backend.py", "/api/unknown"):
            self.assertEqual((await get(path)).status_code, 404)

    async def test_read_only_and_bounded(self):
        get = self.client.get
        self.assertEqual((await get("/api/status", headers={"Host": "other.invalid"})).status_code, 400)
        self.assertEqual((await self.client.post("/api/status")).status_code, 405)
        self.assertEqual((await self.client.delete("/api/incidents")).status_code, 405)
        self.assertEqual((await get("/api/status")).headers["cache-control"], "no-store")
        for path in ("telemetry?limit=201", "runs?limit=0", "incidents?run_id=-1"):
            self.assertEqual((await get("/api/"+path)).status_code, 422)

    async def test_current_history_and_staleness(self):
        get = self.client.get
        devices = {"test": {"role": "fixture"}}
        run = self.history.start("test", {"devices": devices})
        self.assertEqual((await get("/api/devices")).json()["devices"], devices)
        for age, ready in [(STALE_SECONDS+10, 503), (0, 200)]:
            self.history.record(run, {"observed": time(), "measured": time()-age,
                                      "provider": "wan-a", "health": "healthy", "alerts": []})
            self.assertEqual((await get("/readyz")).status_code, ready)
        self.assertEqual(len((await get(f"/api/telemetry?run_id={run}&limit=1")).json()), 1)
        self.assertEqual((await get(f"/api/telemetry?run_id={run+1}")).json(), [])
        self.history.finish(run, "complete")
        self.assertFalse((await get("/api/status")).json()["live"])
        self.assertEqual((await get("/readyz")).status_code, 503)
