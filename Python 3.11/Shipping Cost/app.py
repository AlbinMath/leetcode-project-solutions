from urllib.parse import parse_qs, urlsplit
from models import ServiceError
from service import ShippingService


def dispatch(service: ShippingService, method: str, full_path: str, body=None):
    try:
        parsed = urlsplit(full_path)
        path = parsed.path

        if path == "/rules":
            if method == "POST":
                if (
                    not isinstance(body, dict)
                    or "rules" not in body
                    or not isinstance(body["rules"], list)
                ):
                    return 400, {"error": "invalid_input"}
                return service.register_rules(body["rules"])

            if method == "GET":
                query_params = parse_qs(parsed.query, keep_blank_values=True)
                country_param = query_params.get("country", [None])[0]
                return service.list_rules(country=country_param)

            return 405, {"error": "method_not_allowed"}

        if path == "/calculate":
            if method == "POST":
                if (
                    not isinstance(body, dict)
                    or "country" not in body
                    or not isinstance(body["country"], str)
                    or "items" not in body
                    or not isinstance(body["items"], list)
                ):
                    return 400, {"error": "invalid_input"}
                return service.calculate_shipping(body["country"], body["items"])

            return 405, {"error": "method_not_allowed"}

        return 404, {"error": "not_found"}

    except ServiceError as error:
        return error.status, {"error": error.code}
    except (ValueError, TypeError):
        return 400, {"error": "invalid_input"}
