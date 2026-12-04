from decimal import Decimal
import dataclasses
from collections.abc import Mapping
from collections.abc import Sequence
from http.server import BaseHTTPRequestHandler
from http.server import HTTPServer
import json
import os
from pathlib import Path
from cart import ShoppingCart
from models import Product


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


cart = ShoppingCart(
    [
        Product("cap", "Harbor Cap", 1800),
        Product("shirt", "Trail Shirt", 3200),
        Product("scarf", "Evening Scarf", 2400),
    ]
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
                self.send(200, json.dumps(plain(cart.snapshot())).encode())
            except Exception:
                self.send(500, b'{"error":"Complete ShoppingCart first"}')
        elif self.path in [
            "/",
            "/app.js",
            "/style.css",
            "/cap.svg",
            "/shirt.svg",
            "/scarf.svg",
        ]:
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
            return self.send(404, b'{"error":"Not found"}')
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0:
                raise ValueError()
            body = json.loads(
                self.rfile.read(length),
                parse_int=exact_number,
                parse_float=exact_number,
            )
            if not isinstance(body, dict) or body.get("productId") not in [
                "cap",
                "shirt",
                "scarf",
            ]:
                raise ValueError()
            if body.get("action") == "add" and set(body) == {"action", "productId"}:
                current = next(
                    p.cartQuantity
                    for p in cart.snapshot().products
                    if p.id == body["productId"]
                )
                if current >= 1000000:
                    raise ValueError()
                cart.addLine(body["productId"])
            elif (
                body.get("action") == "update"
                and set(body) == {"action", "productId", "quantity"}
                and type(body["quantity"]) is int
                and 0 <= body["quantity"] <= 1000000
            ):
                cart.updateLine(body["productId"], int(body["quantity"]))
            else:
                raise ValueError()
        except (ValueError, TypeError, KeyError):
            return self.send(400, b'{"error":"Invalid action"}')
        except Exception:
            return self.send(500, b'{"error":"Complete ShoppingCart first"}')
        self.send(200, json.dumps(plain(cart.snapshot())).encode())


if __name__ == "__main__":
    HTTPServer(
        ("127.0.0.1", int(os.environ.get("PORT", "8000"))), Handler
    ).serve_forever()
