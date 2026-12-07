import csv
import io
import json
import unittest

from dataclasses import replace

from core.scenarios.runner import ScenarioRunner
from core.reporting.generator import ReportGenerator


class TestReportGenerator(unittest.TestCase):

    def setUp(self):
        self.runner = ScenarioRunner()
        self.generator = ReportGenerator()

        self.result = self.runner.evaluate_observations(
            "S06",
            [True, True, False, False],
            [True, False, True, False]
        )

    def json_data(self):
        return json.loads(
            self.generator.to_json(self.result)
        )

    def csv_rows(self):
        return list(csv.DictReader(io.StringIO(
            self.generator.to_csv(self.result)
        )))

    def test_json_string_type(self):
        self.assertIsInstance(
            self.generator.to_json(self.result), str
        )

    def test_json_schema_version(self):
        self.assertEqual(
            self.json_data()["schema_version"], "0.1.0"
        )

    def test_json_source(self):
        self.assertEqual(
            self.json_data()["source"], "SPECTER"
        )

    def test_json_data_type(self):
        self.assertEqual(
            self.json_data()["data_type"], "synthetic"
        )

    def test_json_mode(self):
        self.assertEqual(
            self.json_data()["result"]["mode"],
            "offline-synthetic-evaluation"
        )

    def test_json_scenario_id(self):
        self.assertEqual(
            self.json_data()["result"]["scenario_id"],
            "S06"
        )

    def test_json_scenario_name(self):
        self.assertEqual(
            self.json_data()["result"]["scenario_name"],
            "Defense Evaluation"
        )

    def test_json_sample_count(self):
        self.assertEqual(
            self.json_data()["result"]["evaluation"]["samples"],
            4
        )

    def test_json_confusion_matrix(self):
        evaluation = self.json_data()["result"]["evaluation"]

        for key in (
            "true_positive",
            "true_negative",
            "false_positive",
            "false_negative"
        ):
            self.assertEqual(evaluation[key], 1)

    def test_json_metrics(self):
        evaluation = self.json_data()["result"]["evaluation"]

        for key in (
            "accuracy",
            "precision",
            "recall",
            "f1_score"
        ):
            self.assertAlmostEqual(evaluation[key], 0.5)

    def test_json_determinism(self):
        self.assertEqual(
            self.generator.to_json(self.result),
            self.generator.to_json(self.result)
        )

    def test_csv_string_type(self):
        self.assertIsInstance(
            self.generator.to_csv(self.result), str
        )

    def test_csv_row_count(self):
        self.assertEqual(len(self.csv_rows()), 1)

    def test_csv_schema_version(self):
        self.assertEqual(
            self.csv_rows()[0]["schema_version"], "0.1.0"
        )

    def test_csv_source(self):
        self.assertEqual(
            self.csv_rows()[0]["source"], "SPECTER"
        )

    def test_csv_data_type(self):
        self.assertEqual(
            self.csv_rows()[0]["data_type"], "synthetic"
        )

    def test_csv_scenario_id(self):
        self.assertEqual(
            self.csv_rows()[0]["scenario_id"], "S06"
        )

    def test_csv_sample_count(self):
        self.assertEqual(
            int(self.csv_rows()[0]["samples"]), 4
        )

    def test_csv_metrics(self):
        row = self.csv_rows()[0]

        for key in (
            "accuracy",
            "precision",
            "recall",
            "f1_score"
        ):
            self.assertAlmostEqual(float(row[key]), 0.5)

    def test_csv_determinism(self):
        self.assertEqual(
            self.generator.to_csv(self.result),
            self.generator.to_csv(self.result)
        )

    def test_invalid_json_input(self):
        for value in (None, True, 1, [], {}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    self.generator.to_json(value)

    def test_invalid_csv_input(self):
        for value in (None, True, 1, [], {}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    self.generator.to_csv(value)

    def test_invalid_json_mode(self):
        invalid = replace(self.result, mode="invalid")

        with self.assertRaises(ValueError):
            self.generator.to_json(invalid)

    def test_invalid_csv_mode(self):
        invalid = replace(self.result, mode="invalid")

        with self.assertRaises(ValueError):
            self.generator.to_csv(invalid)

    def test_cross_format_consistency(self):
        json_result = self.json_data()["result"]
        csv_result = self.csv_rows()[0]

        self.assertEqual(
            json_result["scenario_id"],
            csv_result["scenario_id"]
        )

        for key, value in json_result["evaluation"].items():
            self.assertEqual(
                float(value),
                float(csv_result[key])
            )


if __name__ == "__main__":
    unittest.main()
