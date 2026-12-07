import json
import unittest

from dataclasses import FrozenInstanceError
from core.scenarios.registry import ScenarioRegistry
from core.metrics.evaluation import DefenseEvaluator


class TestScenarioRegistry(unittest.TestCase):

    def setUp(self):
        self.registry = ScenarioRegistry()

    def test_count(self):
        self.assertEqual(self.registry.count(), 6)

    def test_list_type(self):
        self.assertIsInstance(
            self.registry.list_scenarios(), tuple
        )

    def test_unique_ids(self):
        ids = {
            s.scenario_id
            for s in self.registry.list_scenarios()
        }
        self.assertEqual(len(ids), 6)

    def test_unique_names(self):
        names = {
            s.name
            for s in self.registry.list_scenarios()
        }
        self.assertEqual(len(names), 6)

    def test_valid_lookup(self):
        self.assertEqual(
            self.registry.get("S01").name,
            "Normal Operation"
        )

    def test_all_lookups(self):
        for scenario in self.registry.list_scenarios():
            self.assertEqual(
                self.registry.get(scenario.scenario_id),
                scenario
            )

    def test_unknown_id(self):
        with self.assertRaises(ValueError):
            self.registry.get("S99")

    def test_empty_id(self):
        with self.assertRaises(ValueError):
            self.registry.get("")

    def test_invalid_type(self):
        for value in (None, 1, True, [], {}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    self.registry.get(value)

    def test_immutability(self):
        scenario = self.registry.get("S01")

        with self.assertRaises(FrozenInstanceError):
            scenario.name = "Modified"


class TestDefenseEvaluator(unittest.TestCase):

    def setUp(self):
        self.evaluator = DefenseEvaluator()

    def test_perfect_detection(self):
        result = self.evaluator.evaluate(
            [True, False],
            [True, False]
        )

        self.assertEqual(result.accuracy, 1.0)
        self.assertEqual(result.precision, 1.0)
        self.assertEqual(result.recall, 1.0)
        self.assertEqual(result.f1_score, 1.0)

    def test_all_incorrect(self):
        result = self.evaluator.evaluate(
            [True, False],
            [False, True]
        )
        self.assertEqual(result.accuracy, 0.0)

    def test_true_positive(self):
        result = self.evaluator.evaluate([True], [True])
        self.assertEqual(result.true_positive, 1)

    def test_true_negative(self):
        result = self.evaluator.evaluate([False], [False])
        self.assertEqual(result.true_negative, 1)

    def test_false_positive(self):
        result = self.evaluator.evaluate([False], [True])
        self.assertEqual(result.false_positive, 1)

    def test_false_negative(self):
        result = self.evaluator.evaluate([True], [False])
        self.assertEqual(result.false_negative, 1)

    def test_mixed_observations(self):
        result = self.evaluator.evaluate(
            [True, True, False, False],
            [True, False, True, False]
        )

        self.assertEqual(result.true_positive, 1)
        self.assertEqual(result.true_negative, 1)
        self.assertEqual(result.false_positive, 1)
        self.assertEqual(result.false_negative, 1)
        self.assertAlmostEqual(result.accuracy, 0.5)

    def test_precision(self):
        result = self.evaluator.evaluate(
            [True, False, False],
            [True, True, True]
        )
        self.assertAlmostEqual(result.precision, 1 / 3)

    def test_recall(self):
        result = self.evaluator.evaluate(
            [True, True, True],
            [True, False, False]
        )
        self.assertAlmostEqual(result.recall, 1 / 3)

    def test_f1_score(self):
        result = self.evaluator.evaluate(
            [True, True, False],
            [True, False, True]
        )
        self.assertAlmostEqual(result.f1_score, 0.5)

    def test_zero_denominator(self):
        result = self.evaluator.evaluate(
            [False, False],
            [False, False]
        )

        self.assertEqual(result.accuracy, 1.0)
        self.assertEqual(result.precision, 0.0)
        self.assertEqual(result.recall, 0.0)
        self.assertEqual(result.f1_score, 0.0)

    def test_empty_observations(self):
        with self.assertRaises(ValueError):
            self.evaluator.evaluate([], [])

    def test_length_mismatch(self):
        with self.assertRaises(ValueError):
            self.evaluator.evaluate([True], [True, False])

    def test_invalid_expected_container(self):
        with self.assertRaises(TypeError):
            self.evaluator.evaluate("invalid", [True])

    def test_invalid_detected_container(self):
        with self.assertRaises(TypeError):
            self.evaluator.evaluate([True], "invalid")

    def test_invalid_expected_value(self):
        with self.assertRaises(TypeError):
            self.evaluator.evaluate([1], [True])

    def test_invalid_detected_value(self):
        with self.assertRaises(TypeError):
            self.evaluator.evaluate([True], [1])

    def test_sample_limit(self):
        observations = [False] * 100001

        with self.assertRaises(ValueError):
            self.evaluator.evaluate(
                observations, observations
            )

    def test_tuple_support(self):
        result = self.evaluator.evaluate(
            (True, False),
            (True, False)
        )
        self.assertEqual(result.accuracy, 1.0)

    def test_json_serialization(self):
        result = self.evaluator.evaluate(
            [True, False],
            [True, False]
        )

        decoded = json.loads(
            json.dumps(result.to_dict())
        )

        self.assertEqual(decoded["samples"], 2)
        self.assertEqual(decoded["accuracy"], 1.0)


if __name__ == "__main__":
    unittest.main()
