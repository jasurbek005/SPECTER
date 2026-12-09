import json
import unittest

from backend.dashboard import DashboardModel


class TestDashboardModel(unittest.TestCase):

    def setUp(self):
        self.model = DashboardModel()

    def snapshot(self):
        return self.model.snapshot()

    def test_snapshot_type(self):
        self.assertIsInstance(self.snapshot(), dict)

    def test_application_name(self):
        self.assertEqual(
            self.snapshot()["application"], "SPECTER"
        )

    def test_version(self):
        self.assertEqual(
            self.snapshot()["version"], "0.1.0"
        )

    def test_mode(self):
        self.assertEqual(
            self.snapshot()["mode"], "offline-simulation"
        )

    def test_data_type(self):
        self.assertEqual(
            self.snapshot()["data_type"], "synthetic"
        )

    def test_snapshot_schema(self):
        self.assertEqual(
            set(self.snapshot()),
            {
                "application",
                "version",
                "mode",
                "data_type",
                "severity",
                "simulation",
                "protocols",
                "scenarios",
                "defense_example",
                "timing_example",
                "defense_analytics"
            }
        )

    def test_defense_analytics_schema(self):
        analytics = self.snapshot()["defense_analytics"]

        self.assertEqual(
            set(analytics),
            {
                "application",
                "version",
                "mode",
                "data_type",
                "dataset_count",
                "datasets"
            }
        )

    def test_defense_analytics_identity(self):
        analytics = self.snapshot()["defense_analytics"]

        self.assertEqual(analytics["application"], "SPECTER")
        self.assertEqual(analytics["version"], "0.4.0")
        self.assertEqual(analytics["data_type"], "synthetic")
        self.assertEqual(
            analytics["mode"],
            "offline-synthetic-analytics"
        )

    def test_defense_analytics_datasets(self):
        analytics = self.snapshot()["defense_analytics"]

        self.assertEqual(analytics["dataset_count"], 4)

        self.assertEqual(
            [d["dataset_id"] for d in analytics["datasets"]],
            ["D01", "D02", "D03", "D04"]
        )

    def test_defense_analytics_undefined_rates(self):
        datasets = self.snapshot()["defense_analytics"]["datasets"]

        self.assertIsNone(datasets[2]["false_positive_rate"])
        self.assertIsNone(datasets[3]["false_negative_rate"])

    def test_defense_analytics_isolation(self):
        snapshot = self.snapshot()

        snapshot["defense_analytics"]["datasets"].clear()

        fresh = self.snapshot()

        self.assertEqual(
            len(fresh["defense_analytics"]["datasets"]),
            4
        )

    def test_initial_severity(self):
        self.assertEqual(
            self.snapshot()["severity"]["level"], 0
        )

    def test_initial_profile(self):
        self.assertEqual(
            self.snapshot()["severity"]["name"],
            "STANDBY"
        )

    def test_emergency_state(self):
        self.assertIs(
            self.snapshot()["severity"]["emergency_active"],
            False
        )

    def test_simulation_sample_count(self):
        self.assertEqual(
            self.snapshot()["simulation"]["samples"],
            1000
        )

    def test_expected_delivery(self):
        self.assertEqual(
            self.snapshot()["simulation"]["expected_delivered"],
            1000
        )

    def test_expected_loss(self):
        self.assertEqual(
            self.snapshot()["simulation"]["expected_lost"],
            0
        )

    def test_sample_conservation(self):
        simulation = self.snapshot()["simulation"]

        self.assertEqual(
            simulation["expected_delivered"]
            + simulation["expected_lost"],
            simulation["samples"]
        )

    def test_protocol_count(self):
        self.assertEqual(
            len(self.snapshot()["protocols"]), 8
        )

    def test_protocol_id_uniqueness(self):
        protocols = self.snapshot()["protocols"]

        ids = {
            item["protocol_id"]
            for item in protocols
        }

        self.assertEqual(len(ids), 8)

    def test_scenario_count(self):
        self.assertEqual(
            len(self.snapshot()["scenarios"]), 6
        )

    def test_scenario_id_uniqueness(self):
        scenarios = self.snapshot()["scenarios"]

        ids = {
            item["scenario_id"]
            for item in scenarios
        }

        self.assertEqual(len(ids), 6)

    def test_defense_example_identity(self):
        self.assertEqual(
            self.snapshot()["defense_example"]["scenario_id"],
            "S06"
        )

    def test_defense_example_metrics(self):
        evaluation = self.snapshot()[
            "defense_example"
        ]["evaluation"]

        for key in (
            "accuracy",
            "precision",
            "recall",
            "f1_score"
        ):
            self.assertAlmostEqual(
                evaluation[key], 0.5
            )

    def test_timing_example(self):
        timing = self.snapshot()["timing_example"]

        self.assertEqual(
            timing["detection_latency"], 3
        )
        self.assertEqual(
            timing["recovery_duration"], 5
        )
        self.assertEqual(
            timing["total_elapsed"], 8
        )

    def test_timing_conservation(self):
        timing = self.snapshot()["timing_example"]

        self.assertAlmostEqual(
            timing["detection_latency"]
            + timing["recovery_duration"],
            timing["total_elapsed"]
        )

    def test_snapshot_determinism(self):
        self.assertEqual(
            self.snapshot(),
            self.snapshot()
        )

    def test_snapshot_isolation(self):
        snapshot = self.snapshot()

        snapshot["protocols"].clear()
        snapshot["scenarios"].clear()

        fresh = self.snapshot()

        self.assertEqual(len(fresh["protocols"]), 8)
        self.assertEqual(len(fresh["scenarios"]), 6)

    def test_nested_snapshot_isolation(self):
        snapshot = self.snapshot()

        snapshot["severity"]["level"] = 99
        snapshot["protocols"][0]["name"] = "Modified"
        snapshot["timing_example"]["total_elapsed"] = -1

        fresh = self.snapshot()

        self.assertEqual(
            fresh["severity"]["level"], 0
        )
        self.assertEqual(
            fresh["protocols"][0]["name"], "Wi-Fi"
        )
        self.assertEqual(
            fresh["timing_example"]["total_elapsed"], 8
        )

    def test_json_roundtrip(self):
        snapshot = self.snapshot()

        encoded = json.dumps(
            snapshot,
            allow_nan=False
        )

        decoded = json.loads(encoded)

        self.assertEqual(decoded, snapshot)


if __name__ == "__main__":
    unittest.main()
