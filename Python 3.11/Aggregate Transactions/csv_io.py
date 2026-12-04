from models import Transaction
from models import Contract


def parse_transactions(text: str) -> list[Transaction]:
    result = []
    for line in text.splitlines()[1:]:
        customer, merchant, date, card, amount = line.split(",")
        result.append(Transaction(customer, merchant, date, card, int(amount)))
    return result


def parse_contracts(text: str) -> list[Contract]:
    result = []
    for line in text.splitlines()[1:]:
        identity, merchant, date, card, kind, value = line.split(",")
        result.append(Contract(identity, merchant, date, card, kind, int(value)))
    return result


def render_allocations(rows) -> str:
    lines = ["id,card_type,payout_date,amount"]
    lines.extend(
        f"{row.id},{row.card_type},{row.payout_date},{row.amount}" for row in rows
    )
    return "\n".join(lines) + "\n"
