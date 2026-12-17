"""Run against temporary databases. No Docker and no sample enters the real history."""
from pathlib import Path
from tempfile import TemporaryDirectory
from time import time
from unittest import TestCase

from collect import classify
from history import History, STALE_SECONDS


class HistoryTests(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name)/"history.db"
        self.history = History(self.path)
        self.run_id = self.history.start("test", {"devices": {}})

    def sample(self, alerts, age=0):
        t = time()-age
        self.history.record(self.run_id, {"measured": t, "observed": t, "alerts": alerts,
                                        "provider": "wan-b" if alerts else "wan-a",
                                        "health": "degraded" if alerts else "healthy"})

    def test_repeated_alert_and_missing_observation(self):
        self.sample(["PrimaryWanLost"])
        self.sample(["PrimaryWanLost"])
        self.sample(None)
        self.assertEqual(["open"], [r["state"] for r in self.history.incidents(10)])
        self.sample([])
        self.sample([])
        events = History(self.path).incidents(10)
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["state"], "resolved")
        self.assertEqual(events[0]["resolved_provider"], "wan-a")
        self.assertEqual(len(self.history.samples(10)), 5)
        self.sample(["PrimaryWanLost"])
        self.assertEqual(len(self.history.incidents(10)), 2)

    def test_interruption_cannot_resolve_an_incident(self):
        self.sample(["PrimaryWanLost"])
        old = self.run_id
        self.run_id = self.history.start("test", {"devices": {}})
        self.sample([])
        event, = self.history.incidents(10, old)
        self.assertEqual(event["state"], "unconfirmed")
        self.assertIsNone(event["resolved"])
        self.assertEqual(self.history.incidents(10, self.run_id), [])
        self.assertEqual(len(self.history.samples(10, self.run_id)), 1)

    def test_stale_and_offline_are_never_live(self):
        self.assertEqual(self.history.status()["health"], "starting")
        self.sample([], STALE_SECONDS+1)
        self.assertEqual(self.history.status()["health"], "stale")
        self.assertFalse(self.history.status()["live"])
        self.sample([])
        self.assertTrue(self.history.status()["live"])
        self.history.finish(self.run_id, "complete")
        self.assertEqual(self.history.status()["health"], "offline")
        self.assertFalse(self.history.status()["live"])
        with self.assertRaisesRegex(ValueError, "inactive"):
            self.sample([])

    def test_health_rules(self):
        ok = {"og_probe_success": 1, "og_loss_percent": 0}
        self.assertEqual(classify(ok, "wan-a", {"ospf": True}, []), "healthy")
        self.assertEqual(classify(ok, None, {"ospf": True}, []), "down")
        self.assertEqual(classify(ok, "wan-b", {"ospf": True}, []), "degraded")
        self.assertEqual(classify(ok, "wan-a", {"ospf": False}, []), "degraded")
        self.assertEqual(classify(ok, "wan-a", {"ospf": True}, None), "degraded")
        self.assertEqual(classify(dict(ok, og_probe_success=0), "wan-a", {}, []), "down")
