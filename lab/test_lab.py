"""Offline invariants. No Docker daemon or privileged operations required."""
import json
from unittest import TestCase
from unittest.mock import call, patch
import fabric
import incident
import model
from segments import drop_stats
from fleet import Fleet, budget, memory_mib


class FabricTests(TestCase):
    def test_both_links_restored_even_if_verification_fails(self):
        for spine, dev in (("spine1", "eth2"), ("spine2", "eth3")):
            dc = fabric.build()
            with self.subTest(spine=spine), patch.object(dc, "run") as run, \
                    patch.object(fabric, "wait_for", side_effect=RuntimeError("timeout")):
                with self.assertRaisesRegex(RuntimeError, "timeout"):
                    fabric.exercise_link(dc, spine)
                self.assertEqual(run.call_args_list, [
                    call("leaf1", "ip", "link", "set", dev, state) for state in ("down", "up")])


class FleetTests(TestCase):
    def test_all_profiles(self):
        for count in range(1, 6):
            for dc in (False, True):
                with self.subTest(count=count, dc=dc):
                    f = Fleet(count, dc)
                    self.assertEqual(len(f.ports), 3*count+5+6*dc)
                    self.assertEqual(len(f.links), 4*(count+1)+8*dc)
                    self.assertEqual(len(f.ids), len(set(f.ids.values())))
                    for s in f.ships:
                        self.assertEqual(len(f.sessions[s]), 2)
                        for peer, imports, exports, _ in f.sessions[s]:
                            self.assertEqual(exports, [f.origins[s]])
                            self.assertIn(f.origins["hq"], imports)
                            self.assertFalse(set(imports) & {f.origins[t] for t in f.ships})
                            self.assertIn(f"neighbor {peer.ip} route-map", f.config(s))

    def test_size_and_resource_gates(self):
        for n in (0, 6):
            with self.assertRaises(ValueError):
                Fleet(n)
        for mem, disk in ((4031, 9999), (8192, 2047)):
            with self.assertRaises(RuntimeError):
                budget(26, mem, disk)
        self.assertEqual(budget(26, 4032, 2048)["nodes"], 26)
        self.assertEqual(memory_mib("512KiB / 7GiB"), 0.5)
        self.assertEqual(memory_mib("1GiB / 7GiB"), 1024)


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


class CounterTests(TestCase):
    def test_ipv6_control_packets_count_separately_from_echo(self):
        def rule(protocol, priority, count):
            action = {"control_action": {"type": "drop"}, "stats": {"drops": count}}
            return {"protocol": protocol, "pref": priority, "options": {"actions": [action]}}

        rules = [rule("ip", 20, 5), rule("ipv6", 42, 4), rule("ipv6", 43, 1),
                 rule("ipv6", 44, 0), rule("ipv6", 50, 0)]
        it = [rule("ip", 10, 4), rule("ipv6", 20, 4)]
        rows = [json.dumps(rules)]*4 + [json.dumps(it)]
        totals = drop_stats("lan", rows)
        self.assertEqual(totals["ipv6/10"], 5)
        self.assertEqual(totals["ipv6/10/echo_request"], 4)
        self.assertEqual(totals["ipv6/10/router_solicitation"], 1)
        rows[0] = json.dumps(rules[:1] + rules[2:])
        with self.assertRaisesRegex(AssertionError, "IPv6 counters"):
            drop_stats("lan", rows)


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
