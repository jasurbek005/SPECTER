import json
from pathlib import Path

from http.server import HTTPServer, BaseHTTPRequestHandler

from backend.dashboard import DashboardModel


HOST = "127.0.0.1"
PORT = 8000

FRONTEND_ROOT = (
    Path(__file__).resolve().parents[1] / "frontend"
)

STATIC_ROUTES = {
    "/favicon.svg": ("favicon.svg", "image/svg+xml"),
    "/": ("index.html", "text/html; charset=utf-8"),
    "/style.css": ("style.css", "text/css; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),

    "/history.mjs": (
        "history.mjs",
        "text/javascript; charset=utf-8"
    ),
    "/export.mjs": (
        "export.mjs",
        "text/javascript; charset=utf-8"
    ),
    "/analytics.mjs": (
        "analytics.mjs",
        "text/javascript; charset=utf-8"
    ),
    "/simulation.mjs": (
        "simulation.mjs",
        "text/javascript; charset=utf-8"
    )
}


class DashboardHandler(BaseHTTPRequestHandler):

    server_version = "SPECTER/0.1.0"
    sys_version = ""

    def setup(self):
        super().setup()
        self.connection.settimeout(5)

    def _send_json(self, status, payload):

        body = json.dumps(
            payload,
            ensure_ascii=False,
            allow_nan=False
        ).encode("utf-8")

        self.send_response(status)

        self.send_header(
            "Content-Type",
            "application/json; charset=utf-8"
        )

        self.send_header(
            "Content-Length", str(len(body))
        )

        self.send_header(
            "Cache-Control", "no-store"
        )

        self.send_header(
            "X-Content-Type-Options", "nosniff"
        )

        self.send_header(
            "Content-Security-Policy",
            "default-src 'none'; frame-ancestors 'none'"
        )

        self.send_header("Connection", "close")

        if status == 405:
            self.send_header("Allow", "GET")

        self.end_headers()

        if self.command != "HEAD":
            self.wfile.write(body)

        self.close_connection = True

    def _send_static(self, filename, content_type):

        path = FRONTEND_ROOT / filename

        if path.is_symlink() or not path.is_file():
            self._send_json(
                404,
                {"error": "Static resource unavailable"}
            )
            return

        try:
            body = path.read_bytes()
        except OSError:
            self._send_json(
                500,
                {"error": "Static resource unavailable"}
            )
            return

        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")

        self.send_header(
            "Content-Security-Policy",
            "default-src 'none'; "
            "script-src 'self'; "
            "style-src 'self'; "
            "img-src 'self'; "
            "connect-src 'self'; "
            "base-uri 'none'; "
            "form-action 'none'; "
            "frame-ancestors 'none'"
        )

        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(body)
        self.close_connection = True

    def do_GET(self):

        if self.path in STATIC_ROUTES:
            filename, content_type = STATIC_ROUTES[self.path]
            self._send_static(filename, content_type)
            return


        if self.path == "/api/health":

            self._send_json(
                200,
                {
                    "application": "SPECTER",
                    "version": "0.1.0",
                    "status": "ok",
                    "mode": "offline-simulation"
                }
            )

            return

        if self.path == "/api/dashboard":

            model = DashboardModel()

            self._send_json(
                200,
                model.snapshot()
            )

            return

        self._send_json(
            404,
            {"error": "Not found"}
        )

    def _method_not_allowed(self):

        self._send_json(
            405,
            {"error": "Method not allowed"}
        )

    do_POST = _method_not_allowed
    do_PUT = _method_not_allowed
    do_PATCH = _method_not_allowed
    do_DELETE = _method_not_allowed
    do_OPTIONS = _method_not_allowed
    do_HEAD = _method_not_allowed


def create_server(port=PORT):

    if type(port) is not int:
        raise TypeError("Port must be an integer")

    if not 0 <= port <= 65535:
        raise ValueError("Invalid port")

    return HTTPServer(
        (HOST, port),
        DashboardHandler
    )


def main():

    with create_server() as server:

        print(
            f"SPECTER API: http://{HOST}:{PORT}",
            flush=True
        )

        print(
            "OFFLINE SYNTHETIC DATA ONLY",
            flush=True
        )

        try:
            server.serve_forever()

        except KeyboardInterrupt:
            print("\nSPECTER server stopped")


if __name__ == "__main__":
    main()
