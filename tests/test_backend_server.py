import json
import threading
import unittest

from http.client import HTTPConnection

from backend.server import create_server


class TestBackendServer(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.server = create_server(port=0)

        cls.host, cls.port = cls.server.server_address

        cls.thread = threading.Thread(
            target=cls.server.serve_forever,
            daemon=True
        )

        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)

        if cls.thread.is_alive():
            raise RuntimeError(
                "Server thread did not stop"
            )

    def request(self, method, path):
        connection = HTTPConnection(
            self.host,
            self.port,
            timeout=5
        )

        try:
            connection.request(method, path)

            response = connection.getresponse()

            return (
                response.status,
                dict(response.getheaders()),
                response.read()
            )

        finally:
            connection.close()

    def health(self):
        return json.loads(
            self.request("GET", "/api/health")[2]
        )

    def dashboard(self):
        return json.loads(
            self.request("GET", "/api/dashboard")[2]
        )

    def test_loopback_binding(self):
        self.assertEqual(self.host, "127.0.0.1")

    def test_dynamic_port(self):
        self.assertGreater(self.port, 0)

    def test_health_status(self):
        status, _, _ = self.request(
            "GET", "/api/health"
        )
        self.assertEqual(status, 200)

    def test_health_application(self):
        self.assertEqual(
            self.health()["application"], "SPECTER"
        )

    def test_health_version(self):
        self.assertEqual(
            self.health()["version"], "0.1.0"
        )

    def test_health_mode(self):
        self.assertEqual(
            self.health()["mode"], "offline-simulation"
        )

    def test_health_state(self):
        self.assertEqual(
            self.health()["status"], "ok"
        )

    def test_dashboard_status(self):
        status, _, _ = self.request(
            "GET", "/api/dashboard"
        )
        self.assertEqual(status, 200)

    def test_dashboard_data_type(self):
        self.assertEqual(
            self.dashboard()["data_type"], "synthetic"
        )

    def test_dashboard_protocols(self):
        self.assertEqual(
            len(self.dashboard()["protocols"]), 8
        )

    def test_dashboard_scenarios(self):
        self.assertEqual(
            len(self.dashboard()["scenarios"]), 6
        )

    def test_dashboard_baseline(self):
        self.assertEqual(
            self.dashboard()["severity"]["level"], 0
        )

    def test_dashboard_determinism(self):
        self.assertEqual(
            self.dashboard(),
            self.dashboard()
        )

    def test_content_type(self):
        _, headers, _ = self.request(
            "GET", "/api/dashboard"
        )
        self.assertEqual(
            headers["Content-Type"],
            "application/json; charset=utf-8"
        )

    def test_content_length(self):
        _, headers, body = self.request(
            "GET", "/api/dashboard"
        )
        self.assertEqual(
            int(headers["Content-Length"]),
            len(body)
        )

    def test_cache_control(self):
        _, headers, _ = self.request(
            "GET", "/api/health"
        )
        self.assertEqual(
            headers["Cache-Control"], "no-store"
        )

    def test_nosniff_header(self):
        _, headers, _ = self.request(
            "GET", "/api/health"
        )
        self.assertEqual(
            headers["X-Content-Type-Options"],
            "nosniff"
        )

    def test_content_security_policy(self):
        _, headers, _ = self.request(
            "GET", "/api/health"
        )
        self.assertEqual(
            headers["Content-Security-Policy"],
            "default-src 'none'; frame-ancestors 'none'"
        )

    def test_connection_close(self):
        _, headers, _ = self.request(
            "GET", "/api/health"
        )
        self.assertEqual(
            headers["Connection"], "close"
        )

    def test_unknown_route(self):
        status, _, body = self.request(
            "GET", "/unknown"
        )
        self.assertEqual(status, 404)
        self.assertEqual(
            json.loads(body)["error"], "Not found"
        )

    def test_root_dashboard(self):
        status, headers, body = self.request("GET", "/")

        self.assertEqual(status, 200)
        self.assertEqual(
            headers["Content-Type"],
            "text/html; charset=utf-8"
        )
        self.assertIn(b"SPECTER", body)

    def test_post_blocked(self):
        status, _, _ = self.request(
            "POST", "/api/dashboard"
        )
        self.assertEqual(status, 405)

    def test_put_blocked(self):
        status, _, _ = self.request(
            "PUT", "/api/dashboard"
        )
        self.assertEqual(status, 405)

    def test_patch_blocked(self):
        status, _, _ = self.request(
            "PATCH", "/api/dashboard"
        )
        self.assertEqual(status, 405)

    def test_delete_blocked(self):
        status, _, _ = self.request(
            "DELETE", "/api/dashboard"
        )
        self.assertEqual(status, 405)

    def test_options_blocked(self):
        status, _, _ = self.request(
            "OPTIONS", "/api/dashboard"
        )
        self.assertEqual(status, 405)

    def test_head_blocked(self):
        status, _, body = self.request(
            "HEAD", "/api/dashboard"
        )
        self.assertEqual(status, 405)
        self.assertEqual(body, b"")

    def test_allow_header(self):
        _, headers, _ = self.request(
            "POST", "/api/dashboard"
        )
        self.assertEqual(headers["Allow"], "GET")

    def test_invalid_port_type(self):
        for port in (True, "8000", None, 1.5):
            with self.subTest(port=port):
                with self.assertRaises(TypeError):
                    create_server(port)

    def test_invalid_port_range(self):
        for port in (-1, 65536):
            with self.subTest(port=port):
                with self.assertRaises(ValueError):
                    create_server(port)


if __name__ == "__main__":
    unittest.main()
