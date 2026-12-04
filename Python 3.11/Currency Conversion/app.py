from urllib.parse import parse_qs, urlsplit
from models import ServiceError
from service import CurrencyExchangeService


def dispatch(service, method, full_path, body=None):
    parsed = urlsplit(full_path)
    query = parse_qs(parsed.query, keep_blank_values=True)

    def field(name, alias):
        if method == "GET":
            return query.get(name, query.get(alias, [None]))[0]
        if isinstance(body, dict):
            return body.get(name, body.get(alias))
        return None

    try:
        if parsed.path == "/rates":
            if method == "GET":
                return service.list_pairs(field("from", "from_currency"))
            if method == "POST":
                return service.register_rates(
                    body.get("rates") if isinstance(body, dict) else None
                )
            return 405, {"error": "method_not_allowed"}
        routes = {
            "direct": "get_direct_rate",
            "single-hop": "get_single_hop_rates",
            "best": "get_best_rate",
        }
        parts = parsed.path.split("/")
        if len(parts) == 3 and parts[1] in ("rate", "convert") and parts[2] in routes:
            if method not in ("GET", "POST"):
                return 405, {"error": "method_not_allowed"}
            return getattr(service, routes[parts[2]])(
                field("from", "from_currency"), field("to", "to_currency")
            )
        return 404, {"error": "not_found"}
    except ServiceError as error:
        return error.status, {"error": error.code}


def demo_service():
    service = CurrencyExchangeService()
    service.register_rates(
        "AUD:USD:0.7,AUD:EUR:0.6,USD:CAD:1.2,EUR:CAD:1.5,CAD:GBP:0.6,EUR:GBP:0.8"
    )
    return service
