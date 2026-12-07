import json
import unittest

from dataclasses import FrozenInstanceError

from core.metrics.timing import (
    TimingEvaluator,
    TimingResult
)


class TestTimingEvaluator(unittest.TestCase):

    def setUp(self):
        self.evaluator = TimingEvaluator()

    def evaluate(self):
        return self.evaluator.evaluate(10, 13, 18)

    def test_result_type(self):
        self.assertIsInstance(
            self.evaluate(), TimingResult
        )

    def test_mode(self):
        self.assertEqual(
            self.evaluate().mode,
            "offline-synthetic-timing"
        )

    def test_unit(self):
        self.assertEqual(
            self.evaluate().unit, "seconds"
        )

    def test_event_time(self):
        self.assertEqual(
            self.evaluate().event_time, 10.0
        )

    def test_detection_time(self):
        self.assertEqual(
            self.evaluate().detection_time, 13.0
        )

    def test_recovery_time(self):
        self.assertEqual(
            self.evaluate().recovery_time, 18.0
        )

    def test_detection_latency(self):
        self.assertEqual(
            self.evaluate().detection_latency, 3.0
        )

    def test_recovery_duration(self):
        self.assertEqual(
            self.evaluate().recovery_duration, 5.0
        )

    def test_total_elapsed(self):
        self.assertEqual(
            self.evaluate().total_elapsed, 8.0
        )

    def test_duration_conservation(self):
        result = self.evaluate()

        self.assertAlmostEqual(
            result.detection_latency
            + result.recovery_duration,
            result.total_elapsed
        )

    def test_zero_duration(self):
        result = self.evaluator.evaluate(10, 10, 10)

        self.assertEqual(result.detection_latency, 0)
        self.assertEqual(result.recovery_duration, 0)
        self.assertEqual(result.total_elapsed, 0)

    def test_zero_detection_latency(self):
        result = self.evaluator.evaluate(10, 10, 15)

        self.assertEqual(result.detection_latency, 0)
        self.assertEqual(result.recovery_duration, 5)

    def test_zero_recovery_duration(self):
        result = self.evaluator.evaluate(10, 15, 15)

        self.assertEqual(result.detection_latency, 5)
        self.assertEqual(result.recovery_duration, 0)

    def test_fractional_timestamps(self):
        result = self.evaluator.evaluate(
            1.5, 2.25, 4.75
        )

        self.assertAlmostEqual(
            result.detection_latency, 0.75
        )
        self.assertAlmostEqual(
            result.recovery_duration, 2.5
        )
        self.assertAlmostEqual(
            result.total_elapsed, 3.25
        )

    def test_minimum_timestamp(self):
        result = self.evaluator.evaluate(0, 0, 0)

        self.assertEqual(result.total_elapsed, 0)

    def test_maximum_timestamp(self):
        maximum = self.evaluator.MAX_TIMESTAMP

        result = self.evaluator.evaluate(
            maximum, maximum, maximum
        )

        self.assertEqual(result.event_time, maximum)

    def test_negative_timestamp(self):
        with self.assertRaises(ValueError):
            self.evaluator.evaluate(-1, 2, 3)

    def test_timestamp_above_limit(self):
        with self.assertRaises(ValueError):
            self.evaluator.evaluate(
                0, 1, 1_000_000_001
            )

    def test_detection_before_event(self):
        with self.assertRaises(ValueError):
            self.evaluator.evaluate(10, 9, 15)

    def test_recovery_before_detection(self):
        with self.assertRaises(ValueError):
            self.evaluator.evaluate(10, 13, 12)

    def test_nan_timestamp(self):
        for index in range(3):
            values = [10, 13, 18]
            values[index] = float("nan")

            with self.subTest(index=index):
                with self.assertRaises(ValueError):
                    self.evaluator.evaluate(*values)

    def test_positive_infinity(self):
        with self.assertRaises(ValueError):
            self.evaluator.evaluate(
                10, 13, float("inf")
            )

    def test_negative_infinity(self):
        with self.assertRaises(ValueError):
            self.evaluator.evaluate(
                float("-inf"), 13, 18
            )

    def test_boolean_timestamp(self):
        for index in range(3):
            values = [10, 13, 18]
            values[index] = True

            with self.subTest(index=index):
                with self.assertRaises(TypeError):
                    self.evaluator.evaluate(*values)

    def test_string_timestamp(self):
        with self.assertRaises(TypeError):
            self.evaluator.evaluate("10", 13, 18)

    def test_none_timestamp(self):
        with self.assertRaises(TypeError):
            self.evaluator.evaluate(10, None, 18)

    def test_invalid_container_timestamp(self):
        for value in ([], {}, (), set()):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    self.evaluator.evaluate(
                        value, 13, 18
                    )

    def test_determinism(self):
        self.assertEqual(
            self.evaluate(),
            self.evaluate()
        )

    def test_result_immutability(self):
        result = self.evaluate()

        with self.assertRaises(FrozenInstanceError):
            result.total_elapsed = 100

    def test_json_serialization(self):
        result = self.evaluate()

        decoded = json.loads(
            json.dumps(
                result.to_dict(),
                allow_nan=False
            )
        )

        self.assertEqual(
            decoded["detection_latency"], 3.0
        )
        self.assertEqual(
            decoded["recovery_duration"], 5.0
        )
        self.assertEqual(
            decoded["total_elapsed"], 8.0
        )


if __name__ == "__main__":
    unittest.main()
