from decimal import Decimal
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import re
from urllib.parse import urlsplit
from models import open_database
import service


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


def whole_number(value, minimum, maximum):
    return type(value) is int and minimum <= value <= maximum


def run():
    database_path = Path(os.environ.get("DATABASE_PATH", "data/payments.db"))
    database_path.parent.mkdir(parents=True, exist_ok=True)
    database = open_database(str(database_path))

    class Handler(BaseHTTPRequestHandler):
        def dispatch(self):
            status, result = 404, {"error": "not_found"}
            try:
                path = urlsplit(self.path).path
                length = int(self.headers.get("Content-Length", "0"))
                if length < 0:
                    raise ValueError("Invalid request size")
                payload = self.rfile.read(length)
                if self.command == "POST" and path in ("/accounts", "/accounts/"):
                    if payload:
                        raise ValueError("Expected an empty body")
                    status, result = 201, asdict(service.create_account(database))
                elif self.command == "GET" and (
                    match := re.fullmatch(r"/accounts/([0-9]+)/?", path)
                ):
                    identifier = int(match.group(1))
                    if 1 <= identifier <= 9007199254740991:
                        account = service.get_account(database, identifier)
                        if account is not None:
                            status, result = 200, asdict(account)
                elif self.command == "POST" and path in ("/payments", "/payments/"):
                    value = json.loads(
                        payload, parse_int=exact_number, parse_float=exact_number
                    )
                    if not isinstance(value, dict) or set(value) != {
                        "account",
                        "amount",
                    }:
                        raise ValueError("Invalid payment fields")
                    if not whole_number(
                        value["account"], 1, 9007199254740991
                    ) or not whole_number(value["amount"], -1000000000, 1000000000):
                        raise ValueError("Invalid payment values")
                    payment = service.create_payment(
                        database, int(value["account"]), int(value["amount"])
                    )
                    if payment is not None:
                        status, result = 201, asdict(payment)
            except (ValueError, UnicodeError):
                status, result = 400, {"error": "invalid_request"}
            except Exception:
                status, result = 500, {"error": "internal_error"}
            body = json.dumps(result, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(body)

        do_GET = dispatch
        do_POST = dispatch
        do_PUT = dispatch
        do_PATCH = dispatch
        do_DELETE = dispatch
        do_OPTIONS = dispatch
        do_HEAD = dispatch

        def __getattr__(self, name):
            if name.startswith("do_"):
                return self.dispatch
            raise AttributeError(name)

        def log_message(self, format, *arguments):
            pass

    listener = HTTPServer(("127.0.0.1", int(os.environ.get("PORT", "8000"))), Handler)
    print(f"Payments API listening on {listener.server_address[1]}", flush=True)
    try:
        listener.serve_forever()
    finally:
        listener.server_close()
        database.close()


if __name__ == "__main__":
    run()
