import datetime
import re
from typing import Any
from support import fail, integer, reply

_ALLOWED_FIELDS = frozenset({"start", "end", "k", "status", "region", "item"})
_DATE_RE = re.compile(r"\A(\d{4})-(\d{2})-(\d{2})\Z", re.ASCII)


def _parse_date(value: Any, *, allow_2100_sentinel: bool = False) -> datetime.date:
    """Parse a strict YYYY-MM-DD Gregorian date within the allowed reporting window."""
    if not isinstance(value, str):
        fail(400, "invalid_request")
    match = _DATE_RE.fullmatch(value)
    if match is None:
        fail(400, "invalid_request")
    year, month, day = map(int, match.groups())
    try:
        parsed = datetime.date(year, month, day)
    except ValueError:
        fail(400, "invalid_request")
    if 2020 <= year <= 2099:
        return parsed
    if allow_2100_sentinel and value == "2100-01-01":
        return parsed
    fail(400, "invalid_request")


def _parse_optional_text(value: Any) -> str | None:
    """Validate optional exact-match Unicode filter text (1..100 code points)."""
    if value is None:
        return None
    if not isinstance(value, str) or not (1 <= len(value) <= 100):
        fail(400, "invalid_request")
    return value


def _validate_request(payload: Any) -> dict[str, Any]:
    """Validate and normalize the POST /report JSON payload."""
    if not isinstance(payload, dict):
        fail(400, "invalid_request")
    if not set(payload).issubset(_ALLOWED_FIELDS):
        fail(400, "invalid_request")
    if "start" not in payload or "end" not in payload:
        fail(400, "invalid_request")

    start_date = _parse_date(payload["start"], allow_2100_sentinel=False)
    end_date = _parse_date(payload["end"], allow_2100_sentinel=True)
    if end_date <= start_date:
        fail(400, "invalid_request")

    if "k" in payload:
        k = payload["k"]
        if not integer(k) or not (1 <= k <= 20):
            fail(400, "invalid_request")
    else:
        k = 10

    status = payload.get("status")
    if status is not None and status not in ("active", "termed"):
        fail(400, "invalid_request")

    region = _parse_optional_text(payload.get("region"))
    item = _parse_optional_text(payload.get("item"))

    return {
        "start": payload["start"],
        "end": payload["end"],
        "k": k,
        "status": status,
        "region": region,
        "item": item,
    }


def handle(request: dict[str, Any], context: Any):
    """Validate POST /report parameters and execute parameterized SQLite queries."""
    if request["method"] != "POST" or request["path"] != "/report":
        fail(404, "not_found")

    params = _validate_request(request["json"])
    table = context.keyspace
    where_clause = (
        f"FROM {table} "
        "WHERE type = 'sale' "
        "AND customerStatus IN ('active', 'termed') "
        "AND saleDate IS NOT NULL "
        "AND saleDate >= $start "
        "AND saleDate < $end "
        "AND ($status IS NULL OR customerStatus = $status) "
        "AND ($region IS NULL OR region = $region) "
        "AND ($item IS NULL OR itemName = $item)"
    )

    summary_rows = context.query(
        "SELECT "
        "COUNT(DISTINCT CASE WHEN customerStatus = 'active' THEN customerId END) AS active_customers, "
        "COALESCE(SUM(itemQuantity), 0) AS total_quantity, "
        "COALESCE(SUM(totalPrice), 0) AS total_spend_cents "
        + where_clause,
        params,
    )
    summary = summary_rows[0]

    quantity_leaders = context.query(
        "SELECT customerId AS customer_id, SUM(itemQuantity) AS quantity "
        + where_clause
        + " GROUP BY customerId "
        "ORDER BY quantity DESC, customerId COLLATE BINARY ASC "
        "LIMIT $k",
        params,
    )

    spend_leaders = context.query(
        "SELECT customerId AS customer_id, SUM(totalPrice) AS spend_cents "
        + where_clause
        + " GROUP BY customerId "
        "ORDER BY spend_cents DESC, customerId COLLATE BINARY ASC "
        "LIMIT $k",
        params,
    )

    item_leaders = context.query(
        "SELECT itemName AS item, SUM(itemQuantity) AS quantity "
        + where_clause
        + " GROUP BY itemName "
        "ORDER BY quantity DESC, itemName COLLATE BINARY ASC "
        "LIMIT $k",
        params,
    )

    return reply(
        200,
        {
            "active_customers": summary["active_customers"],
            "total_quantity": summary["total_quantity"],
            "total_spend_cents": summary["total_spend_cents"],
            "quantity_leaders": quantity_leaders,
            "spend_leaders": spend_leaders,
            "item_leaders": item_leaders,
        },
    )
