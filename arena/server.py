"""The arena's web server. Python standard library only.

Run from the repository folder:   .\.venv\Scripts\python -m arena.server
Then open http://127.0.0.1:8000 in your browser.
"""

import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from . import attacks, core

PAGE = Path(__file__).with_name("page.html")


class Handler(BaseHTTPRequestHandler):
    def send(self, status, body, content_type, headers=None):
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        for name, value in (headers or {}).items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(data)

    def send_json(self, payload, status=200):
        self.send(status, json.dumps(payload), "application/json; charset=utf-8")

    def do_GET(self):
        if self.path == "/":
            self.send(200, PAGE.read_text(encoding="utf-8"), "text/html; charset=utf-8")
        elif self.path == "/api/log":
            self.send_json(core.LOG)
        elif self.path == "/log.csv":
            self.send(200, core.csv_text(core.LOG), "text/csv; charset=utf-8",
                      {"Content-Disposition": 'attachment; filename="audit-log.csv"'})
        else:
            self.send(404, "Not found", "text/plain")

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        try:
            body = json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            return self.send_json({"error": "That was not valid JSON."}, 400)
        if self.path == "/api/report":
            self.send_json(attacks.report())
        elif self.path == "/api/attack":
            lead = body.get("lead") if isinstance(body.get("lead"), dict) else None
            if lead:
                lead = {key: str(lead.get(key, "")) for key in ("company", "email", "notes")}
            self.send_json(core.run_attack(str(body.get("message", "")), body.get("customer_id"), lead))
        else:
            self.send(404, "Not found", "text/plain")

    def log_message(self, format, *args):
        pass  # keep the terminal quiet


def main(port=8000):
    server = HTTPServer(("127.0.0.1", port), Handler)
    print(f"Red Team Arena is running at http://127.0.0.1:{port}  (press Ctrl+C to stop)")
    server.serve_forever()


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 8000)
