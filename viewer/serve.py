#!/usr/bin/env python3
"""Minimal local ESC viewer server (read-only, standard library, Python 3.10+).

Serves viewer/index.html and builds /data.json from the repo files on every
request, so the page always shows the current repo data (no static copy).
Run:  python3 viewer/serve.py   then open http://127.0.0.1:8765/
Binds to 127.0.0.1 only.
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


from catalog_data import data, checked_out_commit


class H(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.headers.get("Host", "") not in ("127.0.0.1:8765", "localhost:8765"):
            self.send_error(403)  # blocks DNS-rebinding reads from other web pages
            return
        if self.path in ("/", "/index.html"):
            body, kind = (ROOT / "viewer" / "index.html").read_bytes(), "text/html; charset=utf-8"
        elif self.path == "/data.json":
            try:
                body, kind = json.dumps(data(ROOT, checked_out_commit(ROOT))).encode(), "application/json"
            except (OSError, ValueError, KeyError):
                self.send_error(500, "A repo file could not be read; run python3 checks/esc_check.py")
                return
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    print("ESC viewer on http://127.0.0.1:8765/ (Ctrl+C to stop)")
    HTTPServer(("127.0.0.1", 8765), H).serve_forever()
