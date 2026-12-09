import json
import unittest

from core.metrics.defense_analytics import (
    SyntheticDefenseAnalytics
)


class DefenseAnalyticsTests(unittest.TestCase):

    def setUp(self):
        self.analytics = SyntheticDefenseAnalytics()

    def evaluate(self, dataset="D01"):
        return self.analytics.evaluate(dataset)

    def test_01_dataset_count(self):
        self.assertEqual(
            len(self.analytics.list_datasets()), 4
        )

    def test_02_dataset_identifiers(self):
        self.assertEqual(
            [d["dataset_id"]
             for d in self.analytics.list_datasets()],
            ["D01", "D02", "D03", "D04"]
        )

    def test_03_dataset_markers(self):
        for dataset in self.analytics.list_datasets():
            self.assertEqual(
                dataset["data_type"], "synthetic"
            )

    def test_04_result_marker(self):
        self.assertEqual(
            self.evaluate()["data_type"], "synthetic"
        )

    def test_05_mode(self):
        self.assertEqual(
            self.evaluate()["mode"],
            "offline-synthetic-classification"
        )

    def test_06_dataset_identity(self):
        self.assertEqual(
            self.evaluate("D02")["dataset_id"], "D02"
        )

    def test_07_balanced_confusion_matrix(self):
        m = self.evaluate()["evaluation"]

        for key in (
            "true_positive",
            "true_negative",
            "false_positive",
            "false_negative"
        ):
            self.assertEqual(m[key], 1)

    def test_08_balanced_accuracy(self):
        self.assertEqual(
            self.evaluate()["evaluation"]["accuracy"], 0.5
        )

    def test_09_balanced_precision(self):
        self.assertEqual(
            self.evaluate()["evaluation"]["precision"], 0.5
        )

    def test_10_balanced_recall(self):
        self.assertEqual(
            self.evaluate()["evaluation"]["recall"], 0.5
        )

    def test_11_balanced_f1(self):
        self.assertEqual(
            self.evaluate()["evaluation"]["f1_score"], 0.5
        )

    def test_12_balanced_fpr(self):
        self.assertEqual(
            self.evaluate()["false_positive_rate"], 0.5
        )

    def test_13_balanced_fnr(self):
        self.assertEqual(
            self.evaluate()["false_negative_rate"], 0.5
        )

    def test_14_perfect_metrics(self):
        result = self.evaluate("D02")
        metrics = result["evaluation"]

        for key in (
            "accuracy", "precision", "recall", "f1_score"
        ):
            self.assertEqual(metrics[key], 1.0)

    def test_15_perfect_error_rates(self):
        result = self.evaluate("D02")
        self.assertEqual(result["false_positive_rate"], 0)
        self.assertEqual(result["false_negative_rate"], 0)

    def test_16_positive_only_undefined_fpr(self):
        self.assertIsNone(
            self.evaluate("D03")["false_positive_rate"]
        )

    def test_17_positive_only_f1(self):
        self.assertAlmostEqual(
            self.evaluate("D03")["evaluation"]["f1_score"],
            2 / 3
        )

    def test_18_negative_only_undefined_fnr(self):
        self.assertIsNone(
            self.evaluate("D04")["false_negative_rate"]
        )

    def test_19_negative_only_fpr(self):
        self.assertEqual(
            self.evaluate("D04")["false_positive_rate"],
            0.25
        )

    def test_20_observation_conservation(self):
        for dataset in self.analytics.list_datasets():
            with self.subTest(dataset=dataset["dataset_id"]):
                m = self.evaluate(
                    dataset["dataset_id"]
                )["evaluation"]

                self.assertEqual(
                    m["samples"],
                    m["true_positive"]
                    + m["true_negative"]
                    + m["false_positive"]
                    + m["false_negative"]
                )

    def test_21_unknown_identifier(self):
        with self.assertRaises(ValueError):
            self.evaluate("UNKNOWN")

    def test_22_invalid_identifier_types(self):
        for value in (None, 1, True, [], {}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    self.evaluate(value)

    def test_23_deterministic_results(self):
        for dataset in self.analytics.list_datasets():
            key = dataset["dataset_id"]
            self.assertEqual(
                self.evaluate(key),
                self.evaluate(key)
            )

    def test_24_json_serialization(self):
        for dataset in self.analytics.list_datasets():
            result = self.evaluate(dataset["dataset_id"])

            encoded = json.dumps(
                result,
                allow_nan=False
            )

            self.assertEqual(
                json.loads(encoded), result
            )

    def test_25_result_isolation(self):
        result = self.evaluate()

        result["evaluation"]["accuracy"] = 999

        self.assertEqual(
            self.evaluate()["evaluation"]["accuracy"],
            0.5
        )


if __name__ == "__main__":
    unittest.main()
