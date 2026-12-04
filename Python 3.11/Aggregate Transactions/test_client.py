from dataclasses import astuple, replace
from models import Transaction
from models import Receivable
from models import Contract
from service import register_receivables
from service import allocate_receivables


def check_case(case):
    transactions = [Transaction(*row) for row in case.get("transactions", [])]
    receivables = [Receivable(*row) for row in case.get("receivables", [])]
    contracts = [Contract(*row) for row in case.get("contracts", [])]

    def exact_rows(rows):
        values = list(rows)
        assert all(
            isinstance(row.amount, int) and not isinstance(row.amount, bool)
            for row in values
        ), "Amounts must be integer cents"
        return sorted(astuple(row) for row in values)

    before = (list(transactions), list(receivables), list(contracts))
    for _ in range(2 if case.get("repeat") else 1):
        if "transactions" in case:
            registered = register_receivables(transactions=transactions)
            assert exact_rows(registered) == sorted(
                tuple(row) for row in case["registered"]
            ), "Registered content differs"
            if "contracts" in case:
                receivables = list(registered)
        if "contracts" in case:
            result = allocate_receivables(receivables=receivables, contracts=contracts)
            actual = exact_rows(result)
            expected = sorted(tuple(row) for row in case["allocated"])
            if case.get("group") == "G3":
                merchant_ids = {row.merchant_id for row in receivables}
                actual = [
                    row for row in actual if row[-1] != 0 or row[0] not in merchant_ids
                ]
                expected = [
                    row
                    for row in expected
                    if row[-1] != 0 or row[0] not in merchant_ids
                ]
            assert actual == expected, "Allocation content differs"
            if case.get("check_empty_contracts"):
                assert exact_rows(
                    allocate_receivables(receivables=receivables, contracts=[])
                ) == sorted(astuple(row) for row in receivables), (
                    "Empty contracts must retain every merchant"
                )
            if case.get("check_empty_allocation"):
                assert (
                    exact_rows(
                        allocate_receivables(receivables=[], contracts=contracts)
                    )
                    == []
                ), "Empty receivables must produce no allocations"

        if case.get("group", "G4") == "G4":
            assert transactions == before[0] and contracts == before[2], (
                "Inputs changed"
            )
            if "transactions" not in case:
                assert receivables == before[1], "Receivables changed"


if __name__ == "__main__":
    # Group transactions across customers.
    check_case(
        {
            "name": "PublicAggregation",
            "group": "G1",
            "description": "Group transactions across customers.",
            "transactions": [
                ["U1", "ShopA", "2026-11-01", "Visa", 150],
                ["U2", "ShopA", "2026-11-01", "Visa", 200],
                ["U3", "ShopB", "2026-11-02", "MasterCard", 75],
            ],
            "registered": [
                ["ShopA", "Visa", "2026-11-01", 350],
                ["ShopB", "MasterCard", "2026-11-02", 75],
            ],
        }
    )
    # Different card types stay separate.
    check_case(
        {
            "name": "PublicDimensions",
            "group": "G1",
            "description": "Different card types stay separate.",
            "transactions": [
                ["U4", "ShopC", "2026-11-03", "Visa", 40],
                ["U5", "ShopC", "2026-11-03", "MasterCard", 60],
            ],
            "registered": [
                ["ShopC", "Visa", "2026-11-03", 40],
                ["ShopC", "MasterCard", "2026-11-03", 60],
            ],
        }
    )
    # Retain a merchant remainder after a fixed assignment.
    check_case(
        {
            "name": "PublicPartial",
            "group": "G2",
            "description": "Retain a merchant remainder after a fixed assignment.",
            "receivables": [["ShopD", "Visa", "2026-11-04", 500]],
            "contracts": [["DealA", "ShopD", "2026-11-04", "Visa", "fixed", 200]],
            "allocated": [
                ["DealA", "Visa", "2026-11-04", 200],
                ["ShopD", "Visa", "2026-11-04", 300],
            ],
        }
    )
    # Percentages use the original amount even after a fixed assignment.
    check_case(
        {
            "name": "PublicMixed",
            "group": "G3",
            "description": "Percentages use the original amount even after a fixed assignment.",
            "receivables": [["ShopE", "Visa", "2026-11-05", 1001]],
            "contracts": [
                ["DealB", "ShopE", "2026-11-05", "Visa", "fixed", 400],
                ["DealC", "ShopE", "2026-11-05", "Visa", "percentage", 2500],
            ],
            "allocated": [
                ["DealB", "Visa", "2026-11-05", 400],
                ["DealC", "Visa", "2026-11-05", 250],
                ["ShopE", "Visa", "2026-11-05", 351],
            ],
        }
    )
    # Zero merchant remainder, duplicate transactions, zero-value/exhausted/mismatched contracts, and original-amount percentages.
    check_case(
        {
            "name": "PublicZeroRemainderAndOriginalPct",
            "group": "G4",
            "description": "Zero merchant remainder, contract order, ignored keys, and original-amount percentages.",
            "repeat": True,
            "check_empty_contracts": True,
            "check_empty_allocation": True,
            "transactions": [
                ["U1", "ShopF", "2026-11-10", "Visa", 500],
                ["U1", "ShopF", "2026-11-10", "Visa", 500],
                ["U2", "ShopF", "2026-11-10", "Visa", 1],
            ],
            "registered": [
                ["ShopF", "Visa", "2026-11-10", 1001],
            ],
            "contracts": [
                ["Deal0", "ShopF", "2026-11-10", "Visa", "fixed", 0],
                ["Deal1", "ShopF", "2026-11-10", "Visa", "fixed", 400],
                ["Deal2", "ShopF", "2026-11-10", "Visa", "percentage", 2500],
                ["Deal3", "ShopF", "2026-11-10", "Visa", "percentage", 5000],
                ["Deal4", "ShopF", "2026-11-10", "Visa", "fixed", 100],
                ["DealWrongCase", "ShopF", "2026-11-10", "visa", "fixed", 50],
                ["DealMissingKey", "ShopMissing", "2026-11-10", "Visa", "fixed", 50],
            ],
            "allocated": [
                ["Deal1", "Visa", "2026-11-10", 400],
                ["Deal2", "Visa", "2026-11-10", 250],
                ["Deal3", "Visa", "2026-11-10", 351],
                ["ShopF", "Visa", "2026-11-10", 0],
            ],
        }
    )
    # Empty transactions and zero-amount receivable still emit zero merchant remainder.
    check_case(
        {
            "name": "PublicEmptyAndZeroReceivable",
            "group": "G4",
            "repeat": True,
            "transactions": [],
            "registered": [],
        }
    )
    check_case(
        {
            "name": "PublicZeroAmountReceivable",
            "group": "G4",
            "repeat": True,
            "receivables": [["ShopZ", "Amex", "2026-11-12", 0]],
            "contracts": [["DealZ", "ShopZ", "2026-11-12", "Amex", "fixed", 100]],
            "allocated": [["ShopZ", "Amex", "2026-11-12", 0]],
        }
    )
    # Exact integer arithmetic up to 10^13 products with floor division.
    check_case(
        {
            "name": "PublicExactLargeIntegerPrecision",
            "group": "G4",
            "repeat": True,
            "receivables": [["ShopBig", "Visa", "2026-11-15", 999999999]],
            "contracts": [
                ["DealPct", "ShopBig", "2026-11-15", "Visa", "percentage", 3333]
            ],
            "allocated": [
                ["DealPct", "Visa", "2026-11-15", 333299999],
                ["ShopBig", "Visa", "2026-11-15", 666700000],
            ],
        }
    )
    print("8 public & edge-case checks passed")
