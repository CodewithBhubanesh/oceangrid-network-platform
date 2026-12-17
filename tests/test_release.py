"""Offline release contracts, no lab permissions needed."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import IsolatedAsyncioTestCase, TestCase
from unittest.mock import patch
import json
import secrets
import sqlite3

import httpx

from backend import create_app
from diagnosis import Rules
from history import History
from model import ROOT


class Policy(IsolatedAsyncioTestCase):
    async def test_permissions(self):
        url = "/api/v1/drills"
        body = {"confirm": "ship-wan-a-drill"}
        key = secrets.token_urlsafe(24)
        with TemporaryDirectory() as tmp:
            history = History(Path(tmp)/"db")
            for secret in (None, key):
                transport = httpx.ASGITransport(app=create_app(history, secret))
                async with httpx.AsyncClient(transport=transport, base_url="http://localhost") as c:
                    self.assertEqual((await c.get("/api/v1/status")).json(), (await c.get("/api/status")).json())
                    self.assertEqual((await c.post(url, json=body)).status_code, 401 if secret else 403)
                    if secret is None:
                        continue
                    c.headers["authorization"] = "Bearer "+key
                    self.assertEqual((await c.post(url, json=dict(body, target="other"))).status_code, 422)
                    self.assertEqual((await c.post(url, json=body, headers={"origin":"http://outside.invalid"})).status_code, 403)
                    with patch("control.call", return_value="active"), patch("control.subprocess.Popen") as start:
                        self.assertEqual((await c.post(url, json=body)).status_code, 409)
                        start.assert_not_called()
                    with patch("control.call", return_value=""), patch("control.subprocess.Popen") as start:
                        start.return_value.poll.return_value = None
                        self.assertEqual((await c.post(url, json=body)).status_code, 202)
                        self.assertEqual((await c.post(url, json=body)).status_code, 403)
                        start.assert_called_once()


class Diagnosis(TestCase):
    def test_separate_alert_clear_and_recovery(self):
        run = json.loads((ROOT/"evidence/day3-console.json").read_text())
        e, = run["incidents"]
        rows = run["samples"]
        self.assertIsNone(Rules().explain(e, rows[:-1])["verified_at"])
        self.assertEqual(Rules().explain(e, rows)["verified_at"], rows[-1]["observed"])
        self.assertIsNone(Rules().explain(e, [])["verified_at"])
        self.assertIsNone(Rules().explain(dict(e, run_id=-1), rows)["verified_at"])

    def test_schema_upgrade_keeps_history_and_refuses_newer_versions(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/"history"
            h = History(path)
            n = h.start("test", {})
            with h.connect() as db:
                db.execute("PRAGMA user_version=0")
            self.assertEqual(History(path).status()["run_id"], n)
            with h.connect() as db:
                self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 1)
                db.execute("PRAGMA user_version=2")
            with self.assertRaises(RuntimeError):
                History(path)
