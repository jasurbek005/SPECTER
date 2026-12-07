import json
import unittest

from dataclasses import FrozenInstanceError

from core.scenarios.runner import (
    ScenarioRunner,
    ScenarioResult
)

from core.metrics.evaluation import EvaluationResult


class TestScenarioRunner(unittest.TestCase):

    def setUp(self):
        self.runner = ScenarioRunner()
        self.expected = [True, True, False, False]
        self.detected = [True, False, True, False]

    def evaluate(self, scenario_id="S06"):
        return self.runner.evaluate_observations(
            scenario_id,
            self.expected,
            self.detected
        )

    def test_scenario_count(self):
        self.assertEqual(
            len(self.runner.list_scenarios()), 6
        )

    def test_scenario_list_type(self):
        self.assertIsInstance(
            self.runner.list_scenarios(), tuple
        )

    def test_result_type(self):
        self.assertIsInstance(
            self.evaluate(), ScenarioResult
        )

    def test_evaluation_type(self):
        self.assertIsInstance(
            self.evaluate().evaluation,
            EvaluationResult
        )

    def test_result_mode(self):
        self.assertEqual(
            self.evaluate().mode,
            "offline-synthetic-evaluation"
        )

    def test_scenario_identity(self):
        result = self.evaluate()

        self.assertEqual(result.scenario_id, "S06")
        self.assertEqual(
            result.scenario_name,
            "Defense Evaluation"
        )

    def test_all_scenario_ids(self):
        for scenario in self.runner.list_scenarios():
            with self.subTest(
                scenario=scenario.scenario_id
            ):
                result = self.evaluate(
                    scenario.scenario_id
                )

                self.assertEqual(
                    result.scenario_id,
                    scenario.scenario_id
                )

    def test_sample_count(self):
        self.assertEqual(
            self.evaluate().evaluation.samples, 4
        )

    def test_confusion_matrix(self):
        result = self.evaluate().evaluation

        self.assertEqual(result.true_positive, 1)
        self.assertEqual(result.true_negative, 1)
        self.assertEqual(result.false_positive, 1)
        self.assertEqual(result.false_negative, 1)

    def test_metric_values(self):
        result = self.evaluate().evaluation

        self.assertAlmostEqual(result.accuracy, 0.5)
        self.assertAlmostEqual(result.precision, 0.5)
        self.assertAlmostEqual(result.recall, 0.5)
        self.assertAlmostEqual(result.f1_score, 0.5)

    def test_determinism(self):
        self.assertEqual(
            self.evaluate(),
            self.evaluate()
        )

    def test_unknown_scenario(self):
        with self.assertRaises(ValueError):
            self.evaluate("S99")

    def test_empty_scenario_id(self):
        with self.assertRaises(ValueError):
            self.evaluate("")

    def test_invalid_scenario_type(self):
        for value in (None, True, 1, [], {}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    self.evaluate(value)

    def test_empty_observations(self):
        with self.assertRaises(ValueError):
            self.runner.evaluate_observations(
                "S06", [], []
            )

    def test_observation_length_mismatch(self):
        with self.assertRaises(ValueError):
            self.runner.evaluate_observations(
                "S06", [True], [True, False]
            )

    def test_invalid_observation_value(self):
        with self.assertRaises(TypeError):
            self.runner.evaluate_observations(
                "S06", [1], [True]
            )

    def test_result_immutability(self):
        result = self.evaluate()

        with self.assertRaises(FrozenInstanceError):
            result.scenario_id = "S01"

    def test_nested_result_immutability(self):
        result = self.evaluate()

        with self.assertRaises(FrozenInstanceError):
            result.evaluation.samples = 100

    def test_json_serialization(self):
        result = self.evaluate()

        decoded = json.loads(
            json.dumps(result.to_dict())
        )

        self.assertEqual(decoded["scenario_id"], "S06")
        self.assertEqual(
            decoded["evaluation"]["samples"], 4
        )
        self.assertEqual(
            decoded["evaluation"]["accuracy"], 0.5
        )


if __name__ == "__main__":
    unittest.main()
