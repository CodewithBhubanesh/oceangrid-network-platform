"""Offline guardrails for generated plans, backups and drift detection."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
import json
import yaml

import automation as auto
import model


class AutomationTests(TestCase):
    def test_plans(self):
        with TemporaryDirectory() as folder, patch.object(auto, "RUN", Path(folder)):
            for tagged in (False, True):
                plan = auto.generate(tagged)
                inventory = json.loads((plan/"devices.json").read_text())
                self.assertEqual(set(inventory), set(model.NODES))
                self.assertEqual(len(inventory["ship-pc"]["ports"]), 5 if tagged else 1)
                hosts = yaml.safe_load((plan/"routers.yml").read_text())["routers"]["hosts"]
                self.assertEqual(set(hosts), set(auto.ROUTERS))
                for n in hosts:
                    self.assertEqual(hosts[n], inventory[n])
                    self.assertEqual((plan/(n+".conf")).read_text(), model.router(n, tagged))

    def test_integrity_and_drift(self):
        with TemporaryDirectory() as folder, patch.object(auto, "RUN", Path(folder)), \
                patch.object(auto, "running", side_effect=model.router):
            key = auto.backup_live("lite")
            saved = auto.load_backup(key, "lite")
            self.assertEqual(auto.comparison(saved, saved), {})
            delta = auto.comparison(saved, dict(saved, **{"wan-b": "different"}))
            self.assertEqual(set(delta), {"wan-b"})
            with self.assertRaisesRegex(AssertionError, "profile"):
                auto.load_backup(key, "segmented")
            (Path(folder)/"backups"/key/"wan-b.conf").write_text("altered")
            with self.assertRaisesRegex(AssertionError, "checksum"):
                auto.load_backup(key, "lite")
            with self.assertRaisesRegex(AssertionError, "identifier"):
                auto.load_backup("../other", "lite")

    def test_refuse_sensitive_backup_and_out_of_scope_changes(self):
        with patch.object(auto, "vty", return_value="frr version 10\nhostname wan-a\npassword\nend"):
            with self.assertRaisesRegex(AssertionError, "credentials"):
                auto.running("wan-a")
        with self.assertRaisesRegex(AssertionError, "bounds"):
            auto.apply(250)
