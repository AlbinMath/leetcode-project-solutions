import math
import re
from typing import Any
from models import ServiceError

_MIN_RATE = 1e-12
_MAX_RATE = 1e12
_MAX_CURRENCIES = 8
_EPSILON = 1e-5
_CODE_RE = re.compile(r"\A[A-Z]{3,5}\Z", re.ASCII)
_RATE_RE = re.compile(
    r"\A[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?\Z",
    re.ASCII,
)


class CurrencyExchangeService:
    """In-memory directed currency exchange-rate service with atomic batch updates."""

    def __init__(self) -> None:
        self._currencies: set[str] = set()
        self._adj: dict[str, dict[str, float]] = {}

    @staticmethod
    def _validate_code(code: Any) -> str:
        """Validate that a currency code is 3 to 5 uppercase ASCII letters."""
        if not isinstance(code, str) or not _CODE_RE.fullmatch(code):
            raise ServiceError(400, "invalid_input")
        return code

    def _validate_pair(self, from_currency: Any, to_currency: Any) -> tuple[str, str]:
        """Validate both code formats before checking whether both currencies are known."""
        src = self._validate_code(from_currency)
        dst = self._validate_code(to_currency)
        if src not in self._currencies or dst not in self._currencies:
            raise ServiceError(404, "currency_not_found")
        return src, dst

    def register_rates(self, rates_stream: str) -> tuple[int, dict[str, Any]]:
        """Atomically validates and ingests comma-separated currency exchange rates.

        Format: 'FROM:TO:RATE,FROM:TO:RATE,...'
        Returns:
            (201, {"registered_count": count})
        Raises:
            ServiceError(400, "invalid_input") on malformed tokens, reflexive pairs,
            out-of-range/non-finite rates, >8 currencies, or empty/non-string stream.
        """
        if not isinstance(rates_stream, str) or not rates_stream:
            raise ServiceError(400, "invalid_input")

        records = rates_stream.split(",")
        staged_currencies = set(self._currencies)
        staged_updates: list[tuple[str, str, float]] = []

        for record in records:
            parts = record.split(":")
            if len(parts) != 3:
                raise ServiceError(400, "invalid_input")

            src, dst, rate_token = parts
            self._validate_code(src)
            self._validate_code(dst)
            if src == dst or not _RATE_RE.fullmatch(rate_token):
                raise ServiceError(400, "invalid_input")

            rate = float(rate_token)
            if not (math.isfinite(rate) and _MIN_RATE <= rate <= _MAX_RATE):
                raise ServiceError(400, "invalid_input")

            staged_currencies.add(src)
            staged_currencies.add(dst)
            if len(staged_currencies) > _MAX_CURRENCIES:
                raise ServiceError(400, "invalid_input")

            staged_updates.append((src, dst, rate))

        self._currencies = staged_currencies
        for src, dst, rate in staged_updates:
            self._adj.setdefault(src, {})[dst] = rate

        return 201, {"registered_count": len(staged_updates)}

    def get_direct_rate(
        self, from_currency: str, to_currency: str
    ) -> tuple[int, dict[str, Any]]:
        """Retrieves direct conversion rate between two currencies."""
        src, dst = self._validate_pair(from_currency, to_currency)
        if src == dst:
            return 200, {"from": src, "to": dst, "rate": 1}

        rate = self._adj.get(src, {}).get(dst)
        if rate is None:
            raise ServiceError(404, "route_not_found")
        return 200, {"from": src, "to": dst, "rate": rate}

    def get_single_hop_rates(
        self, from_currency: str, to_currency: str
    ) -> tuple[int, dict[str, Any]]:
        """Calculates direct and 1-intermediate-hop conversion rates sorted ascending."""
        src, dst = self._validate_pair(from_currency, to_currency)
        if src == dst:
            return 200, {"from": src, "to": dst, "rates": [1]}

        outgoing = self._adj.get(src, {})
        rates: list[float] = []
        if dst in outgoing:
            rates.append(outgoing[dst])

        for mid, first_rate in outgoing.items():
            if mid == dst:
                continue
            second_rate = self._adj.get(mid, {}).get(dst)
            if second_rate is not None:
                rates.append(first_rate * second_rate)

        if not rates:
            raise ServiceError(404, "route_not_found")

        rates.sort()
        return 200, {"from": src, "to": dst, "rates": rates}

    def get_best_rate(
        self, from_currency: str, to_currency: str
    ) -> tuple[int, dict[str, Any]]:
        """Finds the best rate across all simple acyclic paths with epsilon tie-breaking."""
        src, dst = self._validate_pair(from_currency, to_currency)
        if src == dst:
            return 200, {"from": src, "to": dst, "best_rate": 1, "path": [src]}

        candidates: list[tuple[float, int, list[str]]] = []

        def dfs(node: str, product: float, visited: set[str], path: list[str]) -> None:
            if node == dst:
                candidates.append((product, len(path) - 1, list(path)))
                return
            for nxt, edge_rate in self._adj.get(node, {}).items():
                if nxt in visited:
                    continue
                visited.add(nxt)
                path.append(nxt)
                dfs(nxt, product * edge_rate, visited, path)
                path.pop()
                visited.remove(nxt)

        dfs(src, 1.0, {src}, [src])

        if not candidates:
            raise ServiceError(404, "route_not_found")

        max_product = max(product for product, _, _ in candidates)
        eligible = [
            item for item in candidates if max_product - item[0] <= _EPSILON
        ]
        best_product, _, best_path = min(eligible, key=lambda item: (item[1], item[2]))
        return 200, {
            "from": src,
            "to": dst,
            "best_rate": best_product,
            "path": list(best_path),
        }

    def list_pairs(
        self, from_currency: str | None = None
    ) -> tuple[int, list[dict[str, Any]]]:
        """Lists registered directed trading pairs sorted deterministically."""
        if from_currency is not None:
            src = self._validate_code(from_currency)
            if src not in self._currencies:
                raise ServiceError(404, "currency_not_found")
            pairs = [
                {"from_currency": src, "to_currency": dst, "rate": rate}
                for dst, rate in sorted(self._adj.get(src, {}).items())
            ]
            return 200, pairs

        pairs = [
            {"from_currency": src, "to_currency": dst, "rate": rate}
            for src in sorted(self._adj)
            for dst, rate in sorted(self._adj[src].items())
        ]
        return 200, pairs
