import threading
import unittest
from urllib.request import urlopen
from urllib.error import HTTPError
from pathlib import Path

from backend.server import create_server


class FrontendIntegrationTests(unittest.TestCase):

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
        with urlopen(self.base + path, timeout=5) as r:
            return r.status, r.headers, r.read()

    def test_01_loopback(self):
        self.assertEqual(
            self.server.server_address[0],
            "127.0.0.1"
        )

    def test_02_dashboard(self):
        status, _, body = self.get("/")
        self.assertEqual(status, 200)
        self.assertIn(b"SPECTER", body)

    def test_03_simulation_panel(self):
        _, _, body = self.get("/")
        self.assertIn(b'id="simulation-panel"', body)

    def test_04_module_script(self):
        _, _, body = self.get("/")
        self.assertIn(
            b'<script type="module" src="/app.js">',
            body
        )

    def test_05_stylesheet(self):
        status, headers, _ = self.get("/style.css")
        self.assertEqual(status, 200)
        self.assertEqual(
            headers.get_content_type(), "text/css"
        )

    def test_06_application_script(self):
        status, headers, _ = self.get("/app.js")
        self.assertEqual(status, 200)
        self.assertIn(
            headers.get_content_type(),
            ("text/javascript", "application/javascript")
        )

    def test_07_simulation_module(self):
        status, headers, _ = self.get("/simulation.mjs")
        self.assertEqual(status, 200)
        self.assertIn(
            headers.get_content_type(),
            ("text/javascript", "application/javascript")
        )

    def test_08_module_integrity(self):
        _, _, body = self.get("/simulation.mjs")
        self.assertEqual(
            body,
            Path("frontend/simulation.mjs").read_bytes()
        )

    def test_09_favicon_status(self):
        status, _, _ = self.get("/favicon.svg")
        self.assertEqual(status, 200)

    def test_10_favicon_mime(self):
        _, headers, _ = self.get("/favicon.svg")
        self.assertEqual(
            headers.get_content_type(),
            "image/svg+xml"
        )

    def test_11_favicon_reference(self):
        _, _, body = self.get("/")
        self.assertIn(b'href="/favicon.svg"', body)

    def test_12_favicon_integrity(self):
        _, _, body = self.get("/favicon.svg")
        self.assertEqual(
            body,
            Path("frontend/favicon.svg").read_bytes()
        )

    def test_13_default_policy(self):
        _, headers, _ = self.get("/")
        self.assertIn(
            "default-src 'none'",
            headers["Content-Security-Policy"]
        )

    def test_14_script_policy(self):
        _, headers, _ = self.get("/")
        self.assertIn(
            "script-src 'self'",
            headers["Content-Security-Policy"]
        )

    def test_15_inline_script_protection(self):
        _, headers, _ = self.get("/")
        self.assertNotIn(
            "unsafe-inline",
            headers["Content-Security-Policy"]
        )

    def test_16_eval_protection(self):
        _, headers, _ = self.get("/")
        self.assertNotIn(
            "unsafe-eval",
            headers["Content-Security-Policy"]
        )

    def test_17_image_policy(self):
        _, headers, _ = self.get("/")
        self.assertIn(
            "img-src 'self'",
            headers["Content-Security-Policy"]
        )

    def test_18_frame_protection(self):
        _, headers, _ = self.get("/")
        self.assertEqual(
            headers["X-Frame-Options"], "DENY"
        )

    def test_19_mime_protection(self):
        _, headers, _ = self.get("/")
        self.assertEqual(
            headers["X-Content-Type-Options"],
            "nosniff"
        )

    def test_20_cache_protection(self):
        _, headers, _ = self.get("/")
        self.assertEqual(
            headers["Cache-Control"], "no-store"
        )

    def test_21_referrer_protection(self):
        _, headers, _ = self.get("/")
        self.assertEqual(
            headers["Referrer-Policy"], "no-referrer"
        )

    def test_22_unknown_resource(self):
        with self.assertRaises(HTTPError) as error:
            self.get("/unknown-resource")
        try:
            self.assertEqual(error.exception.code, 404)
        finally:
            error.exception.close()

    def test_23_private_file_not_served(self):
        with self.assertRaises(HTTPError) as error:
            self.get("/.git/config")
        try:
            self.assertEqual(error.exception.code, 404)
        finally:
            error.exception.close()

    def test_24_synthetic_marker(self):
        _, _, body = self.get("/")
        self.assertIn(b"SYNTHETIC DATA ONLY", body)

    def test_25_api_health(self):
        status, _, body = self.get("/api/health")
        self.assertEqual(status, 200)
        self.assertIn(b"offline-simulation", body)


if __name__ == "__main__":
    unittest.main()
