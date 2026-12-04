from decimal import Decimal
import json
from pathlib import Path
import threading
import sqlite3
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class ServiceError(Exception):
    def __init__(self, status, code):
        self.status, self.code = status, code


def fail(status, code):
    raise ServiceError(status, code)


def reply(status, value, content_type="application/json"):
    body = (
        json.dumps(value, ensure_ascii=False).encode()
        if content_type == "application/json"
        else value
    )
    return status, content_type, body


def exact_number(token):
    # Bound the exponent before arithmetic; coefficient zeros can cancel its scale.
    negative = token.startswith("-")
    mantissa, _, exponent_text = token.lower().partition("e")
    whole, _, fraction = mantissa.lstrip("-").partition(".")
    digits = (whole + fraction).lstrip("0")
    if not digits:
        return 0
    exponent_digits = exponent_text.lstrip("+-").lstrip("0")
    limit = len(token) + 32
    exponent = (
        limit if len(exponent_digits) > len(str(limit)) else int(exponent_digits or "0")
    )
    exponent = min(abs(exponent), limit) * (-1 if exponent_text.startswith("-") else 1)
    trimmed = digits.rstrip("0")
    scale = exponent - len(fraction) + len(digits) - len(trimmed)
    if scale >= 0 and len(trimmed) + scale <= 19:
        return (-1 if negative else 1) * int(trimmed) * 10**scale
    return Decimal((int(negative), tuple(map(int, trimmed)), scale))


def integer(value):
    return isinstance(value, int) and not isinstance(value, bool)


class Context:
    def __init__(self, directory):
        self.root = Path(directory)
        self.root.mkdir(parents=True, exist_ok=True)
        self.database = self.root / "sales.sqlite3"
        self.keyspace = '"sales"'
        self.prepared = False
        self.lock = threading.Lock()

    def query(self, statement, parameters):
        connection = sqlite3.connect(
            self.database.resolve().as_uri() + "?mode=ro", uri=True
        )
        try:
            connection.execute("PRAGMA query_only = ON")
            connection.row_factory = sqlite3.Row
            rows = [dict(row) for row in connection.execute(statement, parameters)]
        finally:
            connection.close()
        with self.lock, (self.root / "query-trace.jsonl").open("a") as stream:
            stream.write(
                json.dumps(
                    {
                        "statement": statement,
                        "parameters": parameters,
                        "rows": len(rows),
                    }
                )
                + "\n"
            )
        return rows

    def prepare(self, documents):
        columns = (
            "type",
            "customerId",
            "customerName",
            "customerStatus",
            "itemName",
            "itemQuantity",
            "totalPrice",
            "saleDate",
            "region",
        )
        connection = sqlite3.connect(self.database)
        try:
            connection.executescript(Path("database/schema.sql").read_text())
            with connection:
                connection.execute('DELETE FROM "sales"')
                connection.executemany(
                    'INSERT INTO "sales" ('
                    + ", ".join(columns)
                    + ") VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    [
                        tuple(document.get(column) for column in columns)
                        for document in documents
                    ],
                )
            self.prepared = True
        finally:
            connection.close()

    def initialize(self):
        if not self.database.exists():
            self.prepare(json.loads(Path("database/sales.json").read_text()))

    def cleanup(self):
        if self.prepared:
            self.database.unlink(missing_ok=True)
            self.prepared = False


def request(method, target, headers, body):
    split = urllib.parse.urlsplit(target)
    result = {
        "method": method,
        "path": split.path,
        "query": dict(urllib.parse.parse_qsl(split.query)),
        "headers": {k.lower(): v for k, v in headers.items()},
        "body": body,
        "json": None,
    }
    content_type = result["headers"].get("content-type", "")
    if content_type.startswith("application/json"):
        try:
            result["json"] = json.loads(
                body,
                parse_int=exact_number,
                parse_float=exact_number,
                parse_constant=lambda value: fail(400, "invalid_json"),
            )
        except (ValueError, UnicodeError):
            fail(400, "invalid_json")
    return result


def server(context, port=0):
    import service

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            self.dispatch()

        def do_POST(self):
            self.dispatch()

        def do_PUT(self):
            self.dispatch()

        do_DELETE = do_PUT
        do_PATCH = do_PUT
        do_OPTIONS = do_PUT
        do_HEAD = do_PUT

        def __getattr__(self, name):
            if name.startswith("do_"):
                return self.dispatch
            raise AttributeError(name)

        def dispatch(self):
            try:
                body = self.rfile.read(int(self.headers.get("Content-Length", "0")))
                result = service.handle(
                    request(self.command, self.path, self.headers, body), context
                )
            except ServiceError as error:
                result = reply(error.status, {"error": error.code})
            except Exception:
                result = reply(500, {"error": "internal_error"})
            status, content_type, payload = result
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)
