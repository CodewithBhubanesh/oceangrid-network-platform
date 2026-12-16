"""Offline invariants. No Docker daemon or privileged operations required."""
from unittest import TestCase
from unittest.mock import patch
import incident
import model


class ModelTests(TestCase):
    def test_address_plan(self):
        model.validate()
        self.assertEqual(len(model.NODES), 8)
        self.assertEqual(len(model.LINKS), 8)
        self.assertEqual(len(set(model.RID.values())), 8)

    def test_duplicate_is_rejected(self):
        with patch.object(model, "LINKS", model.LINKS + model.LINKS[:1]):
            with self.assertRaises(ValueError):
                model.validate()

    def test_explicit_ebgp_filters(self):
        for n in model.AS:
            cfg = model.router(n)
            for _, peer in model.peers(n):
                if peer.node in model.AS:
                    self.assertIn(f"neighbor {peer.ip} route-map FROM-{peer.node} in", cfg)
                    self.assertIn(f"neighbor {peer.ip} route-map TO-{peer.node} out", cfg)
            self.assertNotIn("permit 0.0.0.0/0", cfg)

    def test_tagged_it_only_enters_ospf(self):
        for s in model.SITES:
            cfg = model.router(s+"-lan", True)
            self.assertIn("interface eth1.50\n", cfg)
            self.assertNotIn("interface eth1\n", cfg)
            self.assertEqual(cfg.count(" ip ospf area "), 2)


class IncidentTests(TestCase):
    def test_gap_accounting(self):
        sample = "seq=0 ttl=59 time=0.100 ms\nseq=2 ttl=59 time=0.100 ms\n3 packets transmitted, 2 packets received"
        with patch.object(incident, "COUNT", 3):
            self.assertEqual(incident.summarize(sample)["lost_sequences"], [1])
            with self.assertRaises(AssertionError):
                incident.summarize(sample.replace("seq=2", "seq=0"))

    def test_link_restoration_even_on_failed_verification(self):
        with patch.object(incident, "require_lab"), patch.object(incident, "metadata"), \
                patch.object(incident, "call", return_value="lite"), \
                patch.object(incident, "phase", side_effect=[{}, AssertionError("fault")]), \
                patch.object(incident, "transition"), patch.object(incident, "on") as invoke:
            with self.assertRaisesRegex(AssertionError, "fault"):
                incident.exercise()
            invoke.assert_called_once_with(*incident.CUT, "up")
