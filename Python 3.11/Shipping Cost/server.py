"""Fixed standard-library HTTP transport. Run python3 server.py for demo data."""

import json
from collections.abc import Mapping
from collections.abc import Sequence
from http.server import BaseHTTPRequestHandler, HTTPServer
from app import dispatch
from service import ShippingService
import os


def reject_json_constant(value):
    raise ValueError("non-finite JSON number: " + value)


def json_value(value):
    if isinstance(value, Mapping):
        return {key: json_value(item) for key, item in value.items()}
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes)):
        return [json_value(item) for item in value]
    return value


def create_server(service, host="127.0.0.1", port=8080):
    class Handler(BaseHTTPRequestHandler):
        def read_body(self):
            if self.headers.get("Transfer-Encoding", "").lower() == "chunked":
                parts = []
                while True:
                    line = self.rfile.readline()
                    if not line.endswith(b"\r\n"):
                        raise ValueError("invalid chunk")
                    token = line[:-2].split(b";", 1)[0]
                    if not token or any(
                        char not in b"0123456789abcdefABCDEF" for char in token
                    ):
                        raise ValueError("invalid chunk")
                    size = int(token, 16)
                    if size == 0:
                        while True:
                            trailer = self.rfile.readline()
                            if trailer == b"\r\n":
                                return b"".join(parts)
                            if not trailer:
                                raise ValueError("incomplete trailers")
                    part = self.rfile.read(size)
                    if len(part) != size or self.rfile.read(2) != b"\r\n":
                        raise ValueError("incomplete chunk")
                    parts.append(part)
            length = int(self.headers.get("Content-Length", "0"))
            if length < 0:
                raise ValueError("invalid content length")
            raw = self.rfile.read(length)
            if len(raw) != length:
                raise ValueError("incomplete body")
            return raw

        def handle_request(self):
            try:
                raw = self.read_body()
                body = (
                    json.loads(raw.decode("utf-8"), parse_constant=reject_json_constant)
                    if raw
                    else {}
                )
            except (ValueError, UnicodeDecodeError):
                self.reply(400, {"error": "invalid_json"})
                return

            status, payload = dispatch(
                service,
                self.command,
                self.path,
                body,
            )
            self.reply(status, payload)

        def reply(self, status, payload):
            data = b"" if status == 204 else json.dumps(json_value(payload)).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(data)

        def __getattr__(self, name):
            if name.startswith("do_"):
                return self.handle_request
            raise AttributeError(name)

        def log_message(self, *args):
            pass

    return HTTPServer((host, port), Handler)


if __name__ == "__main__":
    service = ShippingService()
    try:
        with create_server(service, port=int(os.environ.get("PORT", "8080"))) as server:
            print("Listening on http://127.0.0.1:8080", flush=True)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass
    finally:
        if hasattr(service, "close"):
            service.close()
