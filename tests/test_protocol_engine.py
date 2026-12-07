import json
import unittest

from dataclasses import FrozenInstanceError
from core.protocols.registry import ProtocolRegistry
from core.protocols.engine import MultiProtocolEngine
from core.simulation.engine import SimulationEngine
from core.severity.controller import SeverityController


class TestProtocolRegistry(unittest.TestCase):

    def setUp(self):
        self.registry = ProtocolRegistry()

    def test_profile_count(self):
        self.assertEqual(self.registry.count(), 8)

    def test_list_type(self):
        self.assertIsInstance(
            self.registry.list_profiles(), tuple
        )

    def test_unique_ids(self):
        profiles = self.registry.list_profiles()
        ids = {p.protocol_id for p in profiles}
        self.assertEqual(len(ids), 8)

    def test_unique_names(self):
        profiles = self.registry.list_profiles()
        names = {p.name for p in profiles}
        self.assertEqual(len(names), 8)

    def test_valid_lookup(self):
        profile = self.registry.get("P01")
        self.assertEqual(profile.name, "Wi-Fi")

    def test_all_profile_lookups(self):
        for profile in self.registry.list_profiles():
            with self.subTest(profile=profile.protocol_id):
                self.assertEqual(
                    self.registry.get(profile.protocol_id),
                    profile
                )

    def test_unknown_id(self):
        with self.assertRaises(ValueError):
            self.registry.get("P99")

    def test_empty_id(self):
        with self.assertRaises(ValueError):
            self.registry.get("")

    def test_invalid_id_type(self):
        for value in (None, 1, True, [], {}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    self.registry.get(value)

    def test_profile_immutability(self):
        profile = self.registry.get("P01")

        with self.assertRaises(FrozenInstanceError):
            profile.name = "Modified"


class TestMultiProtocolEngine(unittest.TestCase):

    def setUp(self):
        self.controller = SeverityController()
        self.simulation = SimulationEngine(self.controller)
        self.engine = MultiProtocolEngine(self.simulation)

    def test_default_engine(self):
        result = MultiProtocolEngine().report("P01")
        self.assertEqual(result.level, 0)

    def test_invalid_engine(self):
        with self.assertRaises(TypeError):
            MultiProtocolEngine("invalid")

    def test_profile_listing(self):
        self.assertEqual(
            len(self.engine.list_profiles()), 8
        )

    def test_report_mode(self):
        result = self.engine.report("P01")
        self.assertEqual(
            result.mode,
            "offline-statistical-report"
        )

    def test_report_identity(self):
        result = self.engine.report("P01")
        self.assertEqual(result.protocol_id, "P01")
        self.assertEqual(result.protocol_name, "Wi-Fi")

    def test_all_baseline_reports(self):
        for profile in self.engine.list_profiles():
            with self.subTest(profile=profile.protocol_id):
                result = self.engine.report(
                    profile.protocol_id
                )
                self.assertEqual(result.samples, 1000)
                self.assertEqual(
                    result.expected_delivered, 1000
                )
                self.assertEqual(result.expected_lost, 0)

    def test_custom_sample_count(self):
        result = self.engine.report("P01", 500)
        self.assertEqual(result.samples, 500)

    def test_invalid_sample_count(self):
        with self.assertRaises(ValueError):
            self.engine.report("P01", 0)

    def test_invalid_sample_type(self):
        with self.assertRaises(TypeError):
            self.engine.report("P01", "1000")

    def test_unknown_protocol(self):
        with self.assertRaises(ValueError):
            self.engine.report("P99")

    def test_report_immutability(self):
        result = self.engine.report("P01")

        with self.assertRaises(FrozenInstanceError):
            result.samples = 500

    def test_json_serialization(self):
        result = self.engine.report("P01")
        decoded = json.loads(
            json.dumps(result.to_dict())
        )

        self.assertEqual(decoded["protocol_id"], "P01")
        self.assertEqual(decoded["samples"], 1000)

    def test_deterministic_report(self):
        first = self.engine.report("P01")
        second = self.engine.report("P01")
        self.assertEqual(first, second)

    def test_emergency_guard(self):
        self.controller.emergency_stop()

        for profile in self.engine.list_profiles():
            with self.subTest(profile=profile.protocol_id):
                with self.assertRaises(RuntimeError):
                    self.engine.report(profile.protocol_id)

    def test_emergency_reset(self):
        self.controller.emergency_stop()
        self.controller.reset_emergency()

        result = self.engine.report("P01")
        self.assertEqual(result.level, 0)
        self.assertEqual(result.expected_delivery_ratio, 1.0)


if __name__ == "__main__":
    unittest.main()
