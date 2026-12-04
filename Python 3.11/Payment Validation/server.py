import dataclasses
from collections.abc import Mapping
from collections.abc import Sequence
from http.server import BaseHTTPRequestHandler
from http.server import HTTPServer
import json
import os
from pathlib import Path
from form import PaymentForm


def plain(value):
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        return {
            field.name: plain(getattr(value, field.name))
            for field in dataclasses.fields(value)
        }
    if isinstance(value, Mapping):
        return {key: plain(item) for key, item in value.items()}
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray)):
        return [plain(item) for item in value]
    return value


form = PaymentForm(2026)
FIELDS = {"number", "name", "month", "year", "cvv"}


class Handler(BaseHTTPRequestHandler):
    def send(self, status, body, kind="application/json"):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/api/state":
            try:
                self.send(200, json.dumps(plain(form.snapshot())).encode())
            except Exception:
                self.send(500, b'{"error":"Complete PaymentForm first"}')
        elif self.path in ["/", "/app.js", "/style.css"]:
            path = Path("web") / ("index.html" if self.path == "/" else self.path[1:])
            kind = {
                ".html": "text/html; charset=utf-8",
                ".js": "text/javascript; charset=utf-8",
                ".css": "text/css",
                ".svg": "image/svg+xml",
            }[path.suffix]
            self.send(200, path.read_bytes(), kind)
        else:
            self.send(404, b'{"error":"Not found"}')

    def do_POST(self):
        if self.path != "/api/action":
            return self.send(404, b"{}")
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0:
                raise ValueError()
            body = json.loads(self.rfile.read(length))
            if not isinstance(body, dict):
                raise ValueError()
            if body.get("action") == "reset" and set(body) == {"action"}:
                form.reset()
            elif type(body.get("field")) is str and body["field"] in FIELDS:
                if (
                    body.get("action") == "change"
                    and set(body) == {"action", "field", "value"}
                    and type(body["value"]) is str
                ):
                    form.change(body["field"], body["value"])
                elif body.get("action") == "blur" and set(body) == {"action", "field"}:
                    form.blur(body["field"])
                else:
                    raise ValueError()
            else:
                raise ValueError()
        except (ValueError, TypeError, KeyError):
            return self.send(400, b'{"error":"Invalid action"}')
        except Exception:
            return self.send(500, b'{"error":"Complete PaymentForm first"}')
        self.send(200, json.dumps(plain(form.snapshot())).encode())


if __name__ == "__main__":
    HTTPServer(
        ("127.0.0.1", int(os.environ.get("PORT", "8000"))), Handler
    ).serve_forever()
