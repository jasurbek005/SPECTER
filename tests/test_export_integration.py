import threading
import unittest

from pathlib import Path
from urllib.request import urlopen

from backend.server import create_server


class ExportIntegrationTests(unittest.TestCase):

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

    def test_01_export_route(self):
        status, _, _ = self.get("/export.mjs")
        self.assertEqual(status, 200)

    def test_02_export_mime(self):
        _, headers, _ = self.get("/export.mjs")
        self.assertEqual(
            headers.get_content_type(),
            "text/javascript"
        )

    def test_03_export_integrity(self):
        _, _, body = self.get("/export.mjs")
        self.assertEqual(
            body,
            Path("frontend/export.mjs").read_bytes()
        )

    def test_04_json_button(self):
        _, _, body = self.get("/")
        self.assertIn(
            b'id="analytics-json" type="button" disabled',
            body
        )

    def test_05_csv_button(self):
        _, _, body = self.get("/")
        self.assertIn(
            b'id="analytics-csv" type="button" disabled',
            body
        )

    def test_06_export_import(self):
        _, _, body = self.get("/app.js")
        self.assertIn(
            b'from "./export.mjs"',
            body
        )

    def test_07_analytics_dependency(self):
        _, _, body = self.get("/export.mjs")
        self.assertIn(
            b'from "./analytics.mjs"',
            body
        )

    def test_08_dependency_routes(self):
        for path in (
            "/app.js",
            "/simulation.mjs",
            "/history.mjs",
            "/analytics.mjs",
            "/export.mjs"
        ):
            with self.subTest(path=path):
                status, _, _ = self.get(path)
                self.assertEqual(status, 200)

    def test_09_security_policy(self):
        _, headers, _ = self.get("/export.mjs")
        policy = headers["Content-Security-Policy"]

        self.assertIn("default-src 'none'", policy)
        self.assertIn("script-src 'self'", policy)
        self.assertNotIn("unsafe-inline", policy)
        self.assertNotIn("unsafe-eval", policy)

    def test_10_nosniff(self):
        _, headers, _ = self.get("/export.mjs")
        self.assertEqual(
            headers["X-Content-Type-Options"],
            "nosniff"
        )


if __name__ == "__main__":
    unittest.main()
