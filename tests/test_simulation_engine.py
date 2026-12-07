import json
import unittest

from dataclasses import FrozenInstanceError
from core.severity.controller import SeverityController
from core.simulation.engine import SimulationEngine


class TestSimulationEngine(unittest.TestCase):

    def setUp(self):
        self.controller = SeverityController()
        self.engine = SimulationEngine(self.controller)

    def test_default_controller(self):
        result = SimulationEngine().run()
        self.assertEqual(result.level, 0)

    def test_invalid_controller(self):
        with self.assertRaises(TypeError):
            SimulationEngine("invalid")

    def test_default_samples(self):
        self.assertEqual(self.engine.run().samples, 1000)

    def test_standby(self):
        result = self.engine.run(1000)
        self.assertEqual(result.expected_delivered, 1000)
        self.assertEqual(result.expected_lost, 0)

    def test_level_one(self):
        self.controller.set_level(1)
        self.assertEqual(self.engine.run().expected_lost, 50)

    def test_level_two(self):
        self.controller.set_level(2)
        self.assertEqual(self.engine.run().expected_lost, 200)

    def test_level_three(self):
        self.controller.set_level(3)
        self.assertEqual(self.engine.run().expected_lost, 500)

    def test_level_four(self):
        self.controller.set_level(4)
        self.assertEqual(self.engine.run().expected_lost, 800)

    def test_level_five(self):
        self.controller.set_level(5)
        result = self.engine.run()
        self.assertEqual(result.expected_delivered, 0)
        self.assertEqual(result.expected_lost, 1000)

    def test_zero_samples(self):
        with self.assertRaises(ValueError):
            self.engine.run(0)

    def test_negative_samples(self):
        with self.assertRaises(ValueError):
            self.engine.run(-1)

    def test_excessive_samples(self):
        with self.assertRaises(ValueError):
            self.engine.run(100001)

    def test_string_samples(self):
        with self.assertRaises(TypeError):
            self.engine.run("1000")

    def test_float_samples(self):
        with self.assertRaises(TypeError):
            self.engine.run(1000.0)

    def test_boolean_samples(self):
        with self.assertRaises(TypeError):
            self.engine.run(True)

    def test_minimum_samples(self):
        result = self.engine.run(1)
        self.assertEqual(result.samples, 1)

    def test_maximum_samples(self):
        result = self.engine.run(100000)
        self.assertEqual(result.samples, 100000)

    def test_sample_conservation(self):
        for level in range(6):
            self.controller.set_level(level)

            for samples in (1, 7, 1000, 100000):
                with self.subTest(level=level, samples=samples):
                    result = self.engine.run(samples)

                    self.assertEqual(
                        result.expected_delivered +
                        result.expected_lost,
                        samples
                    )

    def test_ratio_conservation(self):
        for level in range(6):
            self.controller.set_level(level)
            result = self.engine.run(333)

            self.assertAlmostEqual(
                result.expected_delivery_ratio +
                result.expected_loss_ratio,
                1.0
            )

    def test_deterministic_results(self):
        self.controller.set_level(3)
        self.assertEqual(
            self.engine.run(777),
            self.engine.run(777)
        )

    def test_emergency_guard(self):
        self.controller.emergency_stop()

        with self.assertRaises(RuntimeError):
            self.engine.run()

    def test_emergency_reset(self):
        self.controller.emergency_stop()
        self.controller.reset_emergency()

        self.assertEqual(self.engine.run().level, 0)

    def test_result_immutability(self):
        result = self.engine.run()

        with self.assertRaises(FrozenInstanceError):
            result.samples = 999

    def test_json_serialization(self):
        result = self.engine.run()
        encoded = json.dumps(result.to_dict())
        decoded = json.loads(encoded)

        self.assertEqual(decoded["samples"], 1000)
        self.assertEqual(
            decoded["mode"],
            "offline-statistical-model"
        )


if __name__ == "__main__":
    unittest.main()
