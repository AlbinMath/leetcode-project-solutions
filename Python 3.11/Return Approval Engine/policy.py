from models import Decision


def evaluate(request: dict[str, int | bool | str]) -> Decision:
    fields = {
        "rating",
        "value_cents",
        "account_age_days",
        "days_since_purchase",
        "opened",
        "final_sale",
    }
    if type(request) is not dict or request.keys() != fields:
        raise ValueError("invalid_request")
    rating = request["rating"]
    amount = request["value_cents"]
    age = request["account_age_days"]
    days = request["days_since_purchase"]
    opened = request["opened"]
    final_sale = request["final_sale"]
    if (
        type(rating) is not int
        or not 1 <= rating <= 5
        or any(
            type(value) is not int or not 0 <= value <= 2**63 - 1
            for value in (amount, age, days)
        )
        or type(opened) is not bool
        or type(final_sale) is not bool
    ):
        raise ValueError("invalid_request")
    risk = (5 - rating) * 10
    if amount >= 50000:
        risk += 30
    elif amount >= 10000:
        risk += 15
    if age < 30:
        risk += 25
    elif age < 180:
        risk += 10
    reason = "eligible"
    if final_sale:
        reason = "final_sale"
    elif days > 30:
        reason = "window_expired"
    elif opened and amount >= 10000:
        reason = "opened_high_value"
    elif risk >= 60:
        reason = "high_risk"
    return Decision(reason == "eligible", reason, risk)