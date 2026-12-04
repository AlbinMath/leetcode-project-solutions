
# Receivable Allocation

---

## What you should know

Mode: Completion.

Suggested Time: Up to 60 minutes

This version uses Python 3.11.

A card payout can combine transactions from several customers. A merchant can assign part of that payout to a contract. Complete the two functions that register the aggregated receivables and split their amounts between contracts and merchants.

This is a completion exercise in Python 3.11. No external service is required.

---

## Scenario

A card payout can combine transactions from several customers, and a merchant can assign part of a payout to contracts. The data types and CSV input/output are already provided.

---

## Files

The supplied adapter reads simple CSV strings already checked for correctness. Transaction header: `customer_id,merchant_id,payout_date,card_type,amount`. Contract header: `contract_id,merchant_id,payout_date,card_type,kind,value`. Values contain no commas, quotes, line breaks or surrounding whitespace. Lines use LF with an optional final LF. The adapter renders allocation rows with `id,card_type,payout_date,amount`. Parsing, validation and output formatting are supplied; implement the native aggregation/allocation functions.

---

## Public API

```text
register_receivables(transactions: list[Transaction]) -> list[Receivable]
allocate_receivables(receivables: list[Receivable], contracts: list[Contract]) -> list[Allocation]
```

| Record | Fields in constructor/record order |
| --- | --- |
| Transaction | customer_id, merchant_id, payout_date, card_type, amount |
| Receivable | merchant_id, card_type, payout_date, amount |
| Contract | contract_id, merchant_id, payout_date, card_type, kind, value |
| Allocation | id, card_type, payout_date, amount |

 Use exact integer arithmetic. The supplied types are in `models.py`.

---

## Requirements

### Required behavior

1. Register transactions by the exact, case-sensitive tuple `(merchant_id, card_type, payout_date)` and sum their amounts. Customer IDs do not affect grouping. Duplicate rows count separately. Empty input produces no rows.
2. Allocate each registered key independently. Process contracts in input order. A `fixed` contract requests `value` cents. A `percentage` contract requests `floor(original_amount * value / 10000)` cents, where `value` is basis points: 2500 means 25%. Every percentage uses the **original** registered amount, including after fixed contracts.
3. Assign the smaller of the requested amount and that key's remaining funds. Ignore contracts whose exact key is absent. Emit a contract row only when its assigned amount is positive. Its `id` is `contract_id`; its card type and payout date are unchanged.
4. Emit one merchant remainder row for **every** input receivable, even when the remainder is zero. Its `id` is `merchant_id`. A full fixed or 100% assignment therefore leaves a zero merchant row. Do not merge different contracts.
5. Return all rows in any order. Neither function may change its input lists or records. Results must be detached from mutable inputs; immutable records/results are also valid. Repeated calls are independent. Empty contracts return the merchant rows.

### Input limits

All inputs are valid and contain at most 10,000 records per list. Transaction amounts are positive integer cents. Registered amounts are nonnegative; each amount and each aggregate is at most 1,000,000,000 cents. Fixed values are integers from 0 through 1,000,000,000; percentage values are integers from 0 through 10000. Products fit within 10^13 and must remain exact. There are no refunds, currencies, fees or interest calculations.

The allocation input has unique receivable keys. Contract IDs are unique and never equal a merchant ID. Identifiers contain only ASCII letters, digits, underscores and hyphens. Card types are case-sensitive strings. Dates are valid `YYYY-MM-DD` strings and are used as opaque keys; no date arithmetic or normalization is required.

---

## Implementation checklist

Group transactions by merchant, card type, and payout date, and sum their amounts. Then allocate each receivable to contracts in input order. A fixed contract requests an exact amount; a percentage contract requests a share of the original amount, rounded down.
Each contract receives at most what remains. Output a row for every contract that receives funds, plus a merchant remainder row for every receivable, even when the remainder is zero.

---

## Running locally

Edit `service.py`. The supplied records and `csv_io.py` are read-only. Public tests are visible and editable. You may add native helper code; preserve the public API.

Click **Run** in the IDE to run the public tests. The public tests cover examples; implement all stated behavior.

Answer the short design and verification questions in `REFLECTION.essay`. You may add your own public tests; use **Run** or run additional tests directly. Preserve the public API.

---

## Example

Transactions `(U1, ShopA, 2026-11-01, Visa, 150)` and `(U2, ShopA, 2026-11-01, Visa, 200)` register as `(ShopA, Visa, 2026-11-01, 350)`. A transaction for another merchant or card type belongs to another group.

```python
from models import Receivable
from models import Contract
from service import allocate_receivables

rows = allocate_receivables(
    [Receivable("ShopE", "Visa", "2026-11-05", 1001)],
    [
        Contract("DealB", "ShopE", "2026-11-05", "Visa", "fixed", 400),
        Contract("DealC", "ShopE", "2026-11-05", "Visa", "percentage", 2500),
    ],
)
```

The returned rows, in any order, are `(DealB, Visa, 2026-11-05, 400)`, `(DealC, Visa, 2026-11-05, 250)` and `(ShopE, Visa, 2026-11-05, 351)`. The 25% assignment is 250 cents, floored from 250.25. If a later fixed contract requests 500 cents, it receives 351 and the merchant row remains with zero.
