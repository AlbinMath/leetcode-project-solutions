from dataclasses import dataclass
import re
from typing import Any
from models import ServiceError

_COUNTRY_RE = re.compile(r"\A[A-Z]{2,5}\Z", re.ASCII)
_PRODUCT_RE = re.compile(r"\A[A-Za-z0-9_-]{1,32}\Z", re.ASCII)
_DIGITS_RE = re.compile(r"\A[0-9]+\Z", re.ASCII)

_MAX_TOKEN = 1_000_000
_MAX_TOTAL_CENTS = 2_147_483_647


@dataclass(frozen=True, slots=True)
class _TierRule:
    rule_type: str
    min_quantity: int
    max_quantity: int | None
    cost_cents: int


def _parse_uint(token: str, *, min_value: int, max_value: int = _MAX_TOKEN) -> int:
    """Parse an ASCII digit token within [min_value, max_value], allowing leading zeros."""
    if _DIGITS_RE.fullmatch(token) is None:
        raise ServiceError(400, "invalid_input")
    stripped = token.lstrip("0") or "0"
    if len(stripped) > 7:
        raise ServiceError(400, "invalid_input")
    value = int(stripped)
    if not (min_value <= value <= max_value):
        raise ServiceError(400, "invalid_input")
    return value


class ShippingService:
    """In-memory tariff registry and shipping quote calculator."""

    def __init__(self) -> None:
        self._schedules: dict[str, dict[str, tuple[_TierRule, ...]]] = {}

    @staticmethod
    def _parse_rule_line(line: Any) -> tuple[str, str, _TierRule]:
        if not isinstance(line, str):
            raise ServiceError(400, "invalid_input")
        parts = line.split(",")
        if len(parts) != 6:
            raise ServiceError(400, "invalid_input")

        country, product, rule_type, min_tok, max_tok, cost_tok = parts
        if (
            _COUNTRY_RE.fullmatch(country) is None
            or _PRODUCT_RE.fullmatch(product) is None
            or rule_type not in ("incremental", "fixed")
        ):
            raise ServiceError(400, "invalid_input")

        min_qty = _parse_uint(min_tok, min_value=0)
        max_qty = None if max_tok == "*" else _parse_uint(max_tok, min_value=0)
        cost_cents = _parse_uint(cost_tok, min_value=1)
        return country, product, _TierRule(rule_type, min_qty, max_qty, cost_cents)

    @staticmethod
    def _validate_schedule(tiers: list[_TierRule]) -> tuple[_TierRule, ...]:
        tiers.sort(key=lambda t: t.min_quantity)
        if tiers[0].min_quantity != 1:
            raise ServiceError(422, "invalid_rules")

        last_idx = len(tiers) - 1
        for idx, tier in enumerate(tiers):
            is_last = idx == last_idx
            if tier.max_quantity is None:
                if not is_last:
                    raise ServiceError(422, "invalid_rules")
            else:
                if tier.max_quantity < tier.min_quantity or is_last:
                    raise ServiceError(422, "invalid_rules")
                if tiers[idx + 1].min_quantity != tier.max_quantity + 1:
                    raise ServiceError(422, "invalid_rules")
        return tuple(tiers)

    def register_rules(self, rules: list[str]) -> tuple[int, dict[str, Any]]:
        """Atomically validate and publish a batch of tariff rule lines."""
        if not isinstance(rules, list) or not rules:
            raise ServiceError(400, "invalid_input")

        # Phase 1: Validate syntax of every line before schedule checks (400 precedes 422).
        grouped: dict[tuple[str, str], list[_TierRule]] = {}
        for line in rules:
            country, product, tier = self._parse_rule_line(line)
            grouped.setdefault((country, product), []).append(tier)

        # Phase 2: Validate gap-free, non-overlapping schedule continuity per (country, product).
        staged: dict[tuple[str, str], tuple[_TierRule, ...]] = {
            key: self._validate_schedule(tiers) for key, tiers in grouped.items()
        }

        # Phase 3: Commit all touched pairs atomically.
        for (country, product), schedule in staged.items():
            self._schedules.setdefault(country, {})[product] = schedule

        return 201, {"registered_count": len(rules)}

    def calculate_shipping(
        self, country: str, items: list[str]
    ) -> tuple[int, dict[str, Any]]:
        """Quote shipping cost for an order, enforcing strict error precedence."""
        # 1. Invalid country syntax or invalid item container -> 400 invalid_input
        if (
            not isinstance(country, str)
            or _COUNTRY_RE.fullmatch(country) is None
            or not isinstance(items, list)
        ):
            raise ServiceError(400, "invalid_input")

        # 2. Valid country with no registered tariffs -> 404 country_not_found
        country_tariffs = self._schedules.get(country)
        if not country_tariffs:
            raise ServiceError(404, "country_not_found")

        # 3. Validate and aggregate all item lines -> 400 invalid_input
        aggregated: dict[str, int] = {}
        for entry in items:
            if not isinstance(entry, str):
                raise ServiceError(400, "invalid_input")
            parts = entry.split(",")
            if len(parts) != 2:
                raise ServiceError(400, "invalid_input")
            product, qty_tok = parts
            if _PRODUCT_RE.fullmatch(product) is None:
                raise ServiceError(400, "invalid_input")
            qty = _parse_uint(qty_tok, min_value=1)
            new_qty = aggregated.get(product, 0) + qty
            if new_qty > _MAX_TOKEN:
                raise ServiceError(400, "invalid_input")
            aggregated[product] = new_qty

        # 4. Check that all requested products exist in this country -> 404 product_not_found
        sorted_products = sorted(aggregated)
        for product in sorted_products:
            if product not in country_tariffs:
                raise ServiceError(404, "product_not_found")

        # 5. Exact tier evaluation and 32-bit signed total bounds check -> 400 invalid_input
        total_cost = 0
        breakdown: list[dict[str, Any]] = []
        for product in sorted_products:
            qty = aggregated[product]
            product_cost = 0
            for tier in country_tariffs[product]:
                if qty < tier.min_quantity:
                    break
                upper = qty if tier.max_quantity is None else min(qty, tier.max_quantity)
                entered_units = upper - tier.min_quantity + 1
                if tier.rule_type == "incremental":
                    product_cost += entered_units * tier.cost_cents
                else:
                    product_cost += tier.cost_cents

            if product_cost > _MAX_TOTAL_CENTS:
                raise ServiceError(400, "invalid_input")
            total_cost += product_cost
            if total_cost > _MAX_TOTAL_CENTS:
                raise ServiceError(400, "invalid_input")

            breakdown.append(
                {
                    "product": product,
                    "quantity": qty,
                    "cost": product_cost,
                }
            )

        return 200, {
            "total_cost": total_cost,
            "country": country,
            "breakdown": breakdown,
        }

    def list_rules(
        self, country: str | None = None
    ) -> tuple[int, list[dict[str, Any]]]:
        """Return detached tariff rows sorted by country, product, and min_quantity."""
        if country is not None:
            if not isinstance(country, str) or country not in self._schedules:
                return 200, []
            countries = [country]
        else:
            countries = sorted(self._schedules)

        rows: list[dict[str, Any]] = []
        for c in countries:
            products = self._schedules[c]
            for p in sorted(products):
                for tier in products[p]:
                    rows.append(
                        {
                            "country": c,
                            "product": p,
                            "type": tier.rule_type,
                            "min_quantity": tier.min_quantity,
                            "max_quantity": tier.max_quantity,
                            "cost_cents": tier.cost_cents,
                        }
                    )
        return 200, rows
