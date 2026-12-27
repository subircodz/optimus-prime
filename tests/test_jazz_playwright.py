from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

import pytest

from src.autobots.jazz.browser import PlaywrightBrowserAdapter


class FixtureHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            body = (
                b"<html><head><script src='/missing.js'></script></head>"
                b"<body><script>fetch('/api').catch(() => {});"
                b"throw new TypeError('fixture error');</script></body></html>"
            )
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path == "/api":
            self.send_response(503)
            self.end_headers()
        elif self.path == "/missing.js":
            self.send_response(404)
            self.end_headers()
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        return


def test_playwright_collects_real_browser_request_failures():
    pytest.importorskip("playwright")
    server = ThreadingHTTPServer(("127.0.0.1", 0), FixtureHandler)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    target = f"http://127.0.0.1:{server.server_port}/"

    try:
        observation = PlaywrightBrowserAdapter(
            timeout_ms=5000,
            settle_ms=500,
            target_validator=lambda value: None,
        ).inspect(target)
    finally:
        server.shutdown()
        thread.join(timeout=2)
        server.server_close()

    assert observation.navigation_outcome == "success"
    assert observation.document_status == 200
    assert any(
        item.status_code == 404 and item.resource_type == "script"
        for item in observation.failed_requests
    )
    assert any(
        item.status_code == 503 and item.resource_type in {"fetch", "xhr"}
        for item in observation.failed_requests
    )
