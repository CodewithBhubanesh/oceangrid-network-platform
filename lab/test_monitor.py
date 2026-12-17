"""Offline checks. These never deploy a network or contact a service."""
import json
import re
from unittest import TestCase
from unittest.mock import patch

from dashboard import compact, PAGE, ROOT
from monitor import ping_stats, Stack


class Probes(TestCase):
    def test_partial_probe_window(self):
        stats = ping_stats("time=1 ms\ntime=4 ms\ntime=3.1 ms\n"
                           "5 packets transmitted, 3 packets received")
        self.assertEqual(stats, {"og_loss_percent": 40, "og_probe_success": 1,
                                 "og_rtt_ms": 2.7, "og_jitter_ms": 1.95})

    def test_no_invented_delay_on_loss(self):
        self.assertEqual(ping_stats("5 packets transmitted, 0 packets received"),
                         {"og_probe_success": 0, "og_loss_percent": 100})
        self.assertNotIn("og_jitter_ms", ping_stats(
            "time=2 ms\n5 packets transmitted, 1 packets received"))

    def test_reject_truncated_window(self):
        with self.assertRaises(ValueError):
            ping_stats("5 packets transmitted, 5 packets received")

    def test_empty_datasource_is_retryable(self):
        with patch.object(Stack, "get", side_effect=[
                {"version": "test"}, {"dashboard": {"panels": [{}]*8}},
                {"data": {"result": []}}]):
            with self.assertRaisesRegex(AssertionError, "no live dashboard data"):
                Stack().dashboard()


class Replay(TestCase):
    def test_checked_in_recordings(self):
        for name in ("monitoring", "dashboard-run"):
            with self.subTest(run=name):
                report = json.loads((ROOT/f"evidence/{name}.json").read_text())
                self.assertEqual(report["remaining_containers"], 0)
                self.assertEqual(report["grafana"]["probe_via_datasource"], 1)
                data = compact(report)
                self.assert_transitions(data)

    def assert_transitions(self, data):
        last = -1
        for event, phase, tag in zip(data["events"], ("healthy", "fault", "recovery"),
                                     "aba", strict=True):
            self.assertEqual(event["key"], phase)
            self.assertEqual(event["provider"], "wan-"+tag)
            self.assertEqual("PrimaryWanLost" in event["alerts"], tag == "b")
            self.assertGreater(event["index"], last)
            last = event["index"]
            row = data["rows"][last]
            self.assertEqual(row[tag], 1)
            self.assertEqual(row["a"] + row["b"], 1)

    def test_embedded_recording(self):
        html = PAGE.read_text(encoding="utf-8")
        data = json.loads(re.search(r'id="record">(.+?)</script>', html)[1])
        self.assert_transitions(data)
        source = json.loads((ROOT/"evidence/monitoring.json").read_text())
        self.assertEqual(data, compact(source), "refresh with python3 lab/dashboard.py --export")
