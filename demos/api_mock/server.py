"""Tiny demo API that randomly returns a free slot."""

from __future__ import annotations

import json
import random
from datetime import date, timedelta
from http.server import BaseHTTPRequestHandler, HTTPServer


class Handler(BaseHTTPRequestHandler):
    def do_POST(self) -> None:  # noqa: N802
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length)
        try:
            body = json.loads(raw.decode("utf-8") or "{}")
        except json.JSONDecodeError:
            body = {}

        site_id = str(body.get("siteId", ""))
        available = site_id in {"alpha", "beta"} and random.random() > 0.5
        payload: dict
        if available:
            day = date.today() + timedelta(days=random.randint(2, 20))
            payload = {"available": True, "date": day.isoformat(), "siteId": site_id}
        else:
            payload = {"available": False}

        data = json.dumps(payload).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, format: str, *args) -> None:  # noqa: A003
        return


def main() -> None:
    server = HTTPServer(("127.0.0.1", 8766), Handler)
    print("API mock on http://127.0.0.1:8766/slots/next")
    server.serve_forever()


if __name__ == "__main__":
    main()
