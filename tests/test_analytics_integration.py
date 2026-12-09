import threading
import unittest
from pathlib import Path
from urllib.request import urlopen

from backend.server import create_server


class AnalyticsIntegrationTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.server = create_server(0)
        cls.thread = threading.Thread(
            target=cls.server.serve_forever,
            daemon=True
        )
        cls.thread.start()
        cls.base = (
            f"http://127.0.0.1:"
            f"{cls.server.server_address[1]}"
        )

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.thread.join(timeout=5)
        cls.server.server_close()

    def get(self, path):
        with urlopen(self.base + path, timeout=5) as response:
            return (
                response.status,
                response.headers,
                response.read()
            )

    def test_01_analytics_panel(self):
        _, _, body = self.get("/")
        self.assertIn(b'id="analytics-panel"', body)

    def test_02_demo_button(self):
        _, _, body = self.get("/")
        self.assertIn(b'id="analytics-demo"', body)

    def test_03_clear_button(self):
        _, _, body = self.get("/")
        self.assertIn(b'id="analytics-clear"', body)

    def test_04_statistics_fields(self):
        _, _, body = self.get("/")
        for field in (
            "count", "samples", "mean",
            "weighted", "median", "deviation"
        ):
            with self.subTest(field=field):
                self.assertIn(
                    f'id="analytics-{field}"'.encode(),
                    body
                )

    def test_05_chart_container(self):
        _, _, body = self.get("/")
        self.assertIn(b'id="analytics-chart"', body)

    def test_06_history_table(self):
        _, _, body = self.get("/")
        self.assertIn(b'id="analytics-rows"', body)

    def test_07_history_module(self):
        status, _, _ = self.get("/history.mjs")
        self.assertEqual(status, 200)

    def test_08_analytics_module(self):
        status, _, _ = self.get("/analytics.mjs")
        self.assertEqual(status, 200)

    def test_09_history_integrity(self):
        _, _, body = self.get("/history.mjs")
        self.assertEqual(
            body,
            Path("frontend/history.mjs").read_bytes()
        )

    def test_10_analytics_integrity(self):
        _, _, body = self.get("/analytics.mjs")
        self.assertEqual(
            body,
            Path("frontend/analytics.mjs").read_bytes()
        )

    def test_11_module_mime(self):
        for path in ("/history.mjs", "/analytics.mjs"):
            with self.subTest(path=path):
                _, headers, _ = self.get(path)
                self.assertEqual(
                    headers.get_content_type(),
                    "text/javascript"
                )

    def test_12_module_imports(self):
        _, _, body = self.get("/app.js")
        self.assertIn(b'from "./history.mjs"', body)
        self.assertIn(b'from "./analytics.mjs"', body)

    def test_13_synthetic_scope(self):
        _, _, body = self.get("/")
        self.assertIn(
            b"Fixed demonstration datasets",
            body
        )

    def test_14_security_headers(self):
        for path in ("/", "/history.mjs", "/analytics.mjs"):
            with self.subTest(path=path):
                _, headers, _ = self.get(path)
                policy = headers["Content-Security-Policy"]
                self.assertIn("default-src 'none'", policy)
                self.assertIn("script-src 'self'", policy)
                self.assertNotIn("unsafe-inline", policy)
                self.assertNotIn("unsafe-eval", policy)
                self.assertEqual(
                    headers["X-Content-Type-Options"],
                    "nosniff"
                )

    def test_15_localhost_binding(self):
        self.assertEqual(
            self.server.server_address[0],
            "127.0.0.1"
        )


if __name__ == "__main__":
    unittest.main()
