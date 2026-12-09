import json
import threading
import unittest

from urllib.request import urlopen

from backend.server import create_server


class TestDefenseIntegration(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.server = create_server(port=0)

        cls.thread = threading.Thread(
            target=cls.server.serve_forever,
            daemon=True
        )

        cls.thread.start()

        cls.base_url = (
            f"http://127.0.0.1:"
            f"{cls.server.server_address[1]}"
        )

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.thread.join(timeout=5)
        cls.server.server_close()

    def fetch(self, path):
        with urlopen(
            self.base_url + path,
            timeout=5
        ) as response:
            return (
                response.status,
                response.headers,
                response.read()
            )

    def dashboard(self):
        status, _, body = self.fetch("/api/dashboard")
        self.assertEqual(status, 200)
        return json.loads(body)

    def analytics(self):
        return self.dashboard()["defense_analytics"]

    def test_01_loopback_binding(self):
        self.assertEqual(
            self.server.server_address[0],
            "127.0.0.1"
        )

    def test_02_dashboard_available(self):
        self.assertEqual(
            self.fetch("/api/dashboard")[0],
            200
        )

    def test_03_synthetic_marker(self):
        self.assertEqual(
            self.analytics()["data_type"],
            "synthetic"
        )

    def test_04_dataset_count(self):
        self.assertEqual(
            self.analytics()["dataset_count"],
            4
        )

    def test_05_dataset_identifiers(self):
        self.assertEqual(
            [
                d["dataset_id"]
                for d in self.analytics()["datasets"]
            ],
            ["D01", "D02", "D03", "D04"]
        )

    def test_06_sample_conservation(self):
        for dataset in self.analytics()["datasets"]:
            e = dataset["evaluation"]

            self.assertEqual(
                e["samples"],
                e["true_positive"]
                + e["true_negative"]
                + e["false_positive"]
                + e["false_negative"]
            )

    def test_07_undefined_positive_rate(self):
        self.assertIsNone(
            self.analytics()["datasets"][2]
            ["false_positive_rate"]
        )

    def test_08_undefined_negative_rate(self):
        self.assertIsNone(
            self.analytics()["datasets"][3]
            ["false_negative_rate"]
        )

    def test_09_deterministic_response(self):
        self.assertEqual(
            self.analytics(),
            self.analytics()
        )

    def test_10_existing_api_compatibility(self):
        data = self.dashboard()

        for key in (
            "severity",
            "simulation",
            "protocols",
            "scenarios",
            "defense_example",
            "timing_example"
        ):
            self.assertIn(key, data)

    def test_11_html_panel(self):
        _, _, body = self.fetch("/")

        self.assertIn(
            b'id="defense-analytics-panel"',
            body
        )

    def test_12_html_selector(self):
        _, _, body = self.fetch("/")

        self.assertIn(
            b'id="defense-dataset"',
            body
        )

    def test_13_html_metric_containers(self):
        _, _, body = self.fetch("/")

        for identifier in (
            "defense-classification",
            "defense-confusion",
            "defense-error-rates",
            "defense-analytics-status"
        ):
            self.assertIn(
                f'id="{identifier}"'.encode(),
                body
            )

    def test_14_javascript_integration(self):
        _, _, body = self.fetch("/app.js")

        self.assertIn(
            b"renderDefenseAnalytics",
            body
        )

        self.assertIn(
            b"data.defense_analytics",
            body
        )

    def test_15_content_security_policy(self):
        _, headers, _ = self.fetch("/")

        policy = headers["Content-Security-Policy"]

        self.assertIn("default-src 'none'", policy)
        self.assertIn("script-src 'self'", policy)
        self.assertNotIn("'unsafe-inline'", policy)
        self.assertNotIn("'unsafe-eval'", policy)


if __name__ == "__main__":
    unittest.main()
