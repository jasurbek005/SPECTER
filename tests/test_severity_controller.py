import json
import tempfile
import unittest

from pathlib import Path
from dataclasses import FrozenInstanceError
from core.severity.controller import SeverityController


class TestSeverityController(unittest.TestCase):

    def setUp(self):
        self.controller = SeverityController()

    def test_initial_level(self):
        self.assertEqual(
            self.controller.current_profile().level, 0
        )

    def test_initial_emergency_state(self):
        self.assertFalse(
            self.controller.emergency_active
        )

    def test_all_levels(self):
        expected = [0.0, 0.05, 0.2, 0.5, 0.8, 1.0]

        for level, loss in enumerate(expected):
            with self.subTest(level=level):
                profile = self.controller.set_level(level)

                self.assertEqual(profile.level, level)
                self.assertEqual(profile.packet_loss, loss)

    def test_negative_level(self):
        with self.assertRaises(ValueError):
            self.controller.set_level(-1)

    def test_level_above_maximum(self):
        with self.assertRaises(ValueError):
            self.controller.set_level(6)

    def test_string_level(self):
        with self.assertRaises(TypeError):
            self.controller.set_level("3")

    def test_float_level(self):
        with self.assertRaises(TypeError):
            self.controller.set_level(3.0)

    def test_boolean_level(self):
        with self.assertRaises(TypeError):
            self.controller.set_level(True)

    def test_none_level(self):
        with self.assertRaises(TypeError):
            self.controller.set_level(None)

    def test_normal_stop(self):
        self.controller.set_level(3)
        self.controller.stop()

        self.assertEqual(
            self.controller.current_profile().level, 0
        )

    def test_emergency_stop(self):
        self.controller.set_level(5)
        self.controller.emergency_stop()

        self.assertTrue(self.controller.emergency_active)
        self.assertEqual(
            self.controller.current_profile().level, 0
        )

    def test_emergency_blocks_level_change(self):
        self.controller.emergency_stop()

        with self.assertRaises(RuntimeError):
            self.controller.set_level(1)

    def test_normal_stop_preserves_emergency(self):
        self.controller.emergency_stop()
        self.controller.stop()

        self.assertTrue(self.controller.emergency_active)

    def test_emergency_reset(self):
        self.controller.emergency_stop()
        self.controller.reset_emergency()

        self.assertFalse(self.controller.emergency_active)
        self.assertEqual(
            self.controller.current_profile().level, 0
        )

    def test_status_mode(self):
        self.assertEqual(
            self.controller.status()["mode"],
            "simulation"
        )

    def test_profile_immutability(self):
        profile = self.controller.current_profile()

        with self.assertRaises(FrozenInstanceError):
            profile.level = 3

    def test_invalid_input_preserves_state(self):
        self.controller.set_level(2)

        with self.assertRaises(ValueError):
            self.controller.set_level(99)

        self.assertEqual(
            self.controller.current_profile().level, 2
        )


class TestSeverityConfiguration(unittest.TestCase):

    def setUp(self):
        path = (
            Path(__file__).resolve().parents[1]
            / "configs"
            / "severity.json"
        )

        self.config = json.loads(
            path.read_text(encoding="utf-8")
        )

    def validate_config(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "severity.json"

            path.write_text(
                json.dumps(self.config),
                encoding="utf-8"
            )

            return SeverityController(path)

    def test_invalid_mode(self):
        self.config["mode"] = "invalid"

        with self.assertRaises(ValueError):
            self.validate_config()

    def test_missing_level(self):
        del self.config["levels"]["3"]

        with self.assertRaises(ValueError):
            self.validate_config()

    def test_invalid_loss(self):
        self.config["levels"]["2"]["packet_loss"] = 1.5

        with self.assertRaises(ValueError):
            self.validate_config()

    def test_negative_loss(self):
        self.config["levels"]["2"]["packet_loss"] = -0.1

        with self.assertRaises(ValueError):
            self.validate_config()

    def test_invalid_loss_type(self):
        self.config["levels"]["2"]["packet_loss"] = "0.2"

        with self.assertRaises(ValueError):
            self.validate_config()

    def test_invalid_standby(self):
        self.config["levels"]["0"]["packet_loss"] = 0.01

        with self.assertRaises(ValueError):
            self.validate_config()

    def test_invalid_maximum(self):
        self.config["levels"]["5"]["packet_loss"] = 0.9

        with self.assertRaises(ValueError):
            self.validate_config()

    def test_non_increasing_levels(self):
        self.config["levels"]["3"]["packet_loss"] = 0.1

        with self.assertRaises(ValueError):
            self.validate_config()

    def test_empty_profile_name(self):
        self.config["levels"]["1"]["name"] = ""

        with self.assertRaises(ValueError):
            self.validate_config()


if __name__ == "__main__":
    unittest.main()
