from models import Allocation
from models import Contract
from models import Receivable
from models import Transaction


def register_receivables(transactions: list[Transaction]) -> list[Receivable]:
    """Aggregate transactions by (merchant_id, card_type, payout_date) using exact integer sums."""
    totals: dict[tuple[str, str, str], int] = {}
    for txn in transactions:
        key = (txn.merchant_id, txn.card_type, txn.payout_date)
        totals[key] = totals.get(key, 0) + txn.amount

    return [
        Receivable(
            merchant_id=merchant_id,
            card_type=card_type,
            payout_date=payout_date,
            amount=amount,
        )
        for (merchant_id, card_type, payout_date), amount in totals.items()
    ]


def allocate_receivables(
    receivables: list[Receivable], contracts: list[Contract]
) -> list[Allocation]:
    """Allocate each receivable across matching contracts in input order, then emit remainders."""
    original: dict[tuple[str, str, str], int] = {}
    remaining: dict[tuple[str, str, str], int] = {}
    for receivable in receivables:
        key = (receivable.merchant_id, receivable.card_type, receivable.payout_date)
        original[key] = receivable.amount
        remaining[key] = receivable.amount

    allocations: list[Allocation] = []
    for contract in contracts:
        key = (contract.merchant_id, contract.card_type, contract.payout_date)
        if key not in remaining:
            continue

        rem = remaining[key]
        if rem == 0:
            continue

        if contract.kind == "fixed":
            requested = contract.value
        else:
            requested = (original[key] * contract.value) // 10000

        assigned = min(requested, rem)
        if assigned > 0:
            remaining[key] = rem - assigned
            allocations.append(
                Allocation(
                    id=contract.contract_id,
                    card_type=contract.card_type,
                    payout_date=contract.payout_date,
                    amount=assigned,
                )
            )

    for receivable in receivables:
        key = (receivable.merchant_id, receivable.card_type, receivable.payout_date)
        allocations.append(
            Allocation(
                id=receivable.merchant_id,
                card_type=receivable.card_type,
                payout_date=receivable.payout_date,
                amount=remaining[key],
            )
        )

    return allocations
