from decimal import Decimal
import dataclasses
from collections.abc import Mapping
from collections.abc import Sequence
from http.server import BaseHTTPRequestHandler
from http.server import HTTPServer
import json
import os
from pathlib import Path
from transactions import TransactionsList
from models import Location
from models import Transaction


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


def decode(values):
    if not isinstance(values, list) or len(values) > 1000:
        raise ValueError()
    output = []
    identities = set()
    for t in values:
        if not isinstance(t, dict) or set(t) != {
            "id",
            "date",
            "txnType",
            "amount",
            "location",
        }:
            raise ValueError()
        loc = t["location"]
        if not isinstance(loc, dict) or set(loc) != {
            "id",
            "address",
            "city",
            "zipCode",
        }:
            raise ValueError()
        if any(
            type(value) is not int or not -9007199254740991 <= value <= 9007199254740991
            for value in [t["id"], loc["id"], loc["zipCode"]]
        ):
            raise ValueError()
        if (
            any(
                type(value) is not str
                for value in [t["date"], t["amount"], loc["address"], loc["city"]]
            )
            or t["txnType"] not in ["credit", "debit"]
            or t["id"] in identities
        ):
            raise ValueError()
        identities.add(t["id"])
        output.append(
            Transaction(t["id"], t["date"], t["txnType"], t["amount"], Location(**loc))
        )
    return output


view = TransactionsList(
    decode(json.loads(Path("web/demo.json").read_text())["initial"])
)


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
                self.send(200, json.dumps(plain(view.snapshot())).encode())
            except Exception:
                self.send(500, b'{"error":"Complete TransactionsList first"}')
        elif self.path in ["/", "/app.js", "/style.css", "/demo.json"]:
            path = Path("web") / ("index.html" if self.path == "/" else self.path[1:])
            kind = {
                ".html": "text/html; charset=utf-8",
                ".js": "text/javascript; charset=utf-8",
                ".css": "text/css",
                ".json": "application/json",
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
            body = json.loads(
                self.rfile.read(length),
                parse_int=exact_number,
                parse_float=exact_number,
            )
            if not isinstance(body, dict):
                raise ValueError()
            if (
                body.get("action") == "filter"
                and set(body) == {"action", "filter"}
                and body["filter"] in ["all", "credit", "debit"]
            ):
                view.selectFilter(body["filter"])
            elif body.get("action") == "replace" and set(body) == {
                "action",
                "transactions",
            }:
                view.replaceTransactions(decode(body["transactions"]))
            else:
                raise ValueError()
        except (ValueError, TypeError, KeyError):
            return self.send(400, b'{"error":"Invalid action"}')
        except Exception:
            return self.send(500, b'{"error":"Complete TransactionsList first"}')
        self.send(200, json.dumps(plain(view.snapshot())).encode())


if __name__ == "__main__":
    HTTPServer(
        ("127.0.0.1", int(os.environ.get("PORT", "8000"))), Handler
    ).serve_forever()
