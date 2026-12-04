
# Transactions List

---

## What you should know

Mode: Completion.

Suggested Time: Up to 45 minutes

This version uses Python 3.11.

A transaction history view displays a location, amount and date for each transaction. Its header lets a user view all transactions, credits or debits. Complete the native class that supplies this view and updates it when a new transaction list arrives.

This is a completion exercise in Python 3.11. The browser UI, HTTP adapter and record definitions are supplied. No external service is required.

---

## Scenario

A transaction history view shows each transaction's location, amount, and date, and lets users switch between all transactions, credits, and debits. The UI and HTTP adapter are already provided.

---

## Files

Edit `transactions.py`; you may add native helpers while preserving the API. The record definitions, adapter, `web/` files and dependency declarations are read-only. Public tests are visible and editable. Answer the design and verification questions in `REFLECTION.essay`.

---

## Public API

Implement the class in `transactions.py`. Its public API is:

```text
TransactionsList(transactions: list[Transaction])
selectFilter(filter: str) -> None
replaceTransactions(transactions: list[Transaction]) -> None
snapshot() -> ListSnapshot
```

The supplied record definitions are in `models.py`. The following table uses the JSON field names displayed by the UI; native field and accessor names follow those definitions.

| Record | Fields |
| --- | --- |
| Location | `id`, `address`, `city`, `zipCode` |
| Transaction | `id`, `date`, `txnType`, `amount`, `location` |
| FilterState | `filter`, `active` |
| TransactionItem | `id`, `address`, `city`, `amount`, `date` |
| ListSnapshot | `activeFilter`, `filters`, `items` |

Native record fields use the spellings shown above.

---

## Requirements

### Required behavior

1. Construction uses the supplied transaction list and selects `all` by default. A snapshot contains the selected filter in `activeFilter` and exactly three filter entries, ordered `all`, `credit`, `debit`. Each entry's `active` field is a boolean, and exactly one entry is active.
2. Selecting `all` includes every transaction. Selecting `credit` or `debit` includes only transactions whose `txnType` equals that filter. Repeated selection is allowed. Keep the selected filter active even when there are no matching transactions.
3. Each visible transaction produces exactly one item, in its original input order. Copy `id`, `amount` and `date` from the transaction, and `address` and `city` from its location. The item ID comes from the transaction's `id` field; `location.id` and `zipCode` are not item fields.
4. Replacing transactions replaces the complete source list and retains the selected filter. Apply that filter to the new list immediately. Preserve the replacement list's order; do not append, merge or sort records. Empty initial and replacement lists are valid.
5. Preserve every display string exactly, including whitespace and Unicode. Amounts and dates are display strings: do not parse, calculate, trim or reformat them.
6. Do not modify input lists, transaction records or nested locations. Later edits to caller-owned mutable inputs must not change the view. Edits to a mutable snapshot, its item/filter collections or their records must not affect the view or any other snapshot. Old snapshots remain unchanged after later selections or replacements. Detached mutable results and immutable results are both valid. Instances are independent.

### Input limits

Each list contains at most 1,000 transactions with unique transaction IDs within that list. Transaction IDs, location IDs and `zipCode` are integers in the inclusive range −9,007,199,254,740,991 through 9,007,199,254,740,991. They need not be positive. `txnType` is exactly `credit` or `debit`; a selected filter is exactly `all`, `credit` or `debit`. All other record fields are strings, except the nested location record.

For integer fields, the supplied HTTP adapter accepts JSON numbers whose exact mathematical values are integers in the stated range, including decimal and exponent notation (`1`, `1.0` and `1e0` are equivalent). Fractional values, booleans and quoted numbers are rejected before changing state.

Inputs supplied to your class satisfy this contract. Handling invalid native arguments is outside this task. Calls are sequential; persistence and concurrency are outside this task.

---

## Implementation checklist

Turn each transaction into a display item, keeping input order and copying display strings exactly.
Filter by all, credit, or debit, with exactly one filter active at a time. When a new transaction list arrives, replace the old one entirely and keep the current filter. Snapshots must be independent of inputs, of later operations, and of each other.

---

## Running locally

Click **Run** in the IDE to run the public tests. Public tests cover the example; implement all the rules above.

### Optional: run the server yourself

**Run** does not need the server.

```bash
bash .theia/run_server.sh
```

This command starts the supplied preview server on port 8000 by default. The UI calls `GET /api/state`, sends filter or replacement actions to `POST /api/action`, and loads its demo lists from `/demo.json`. These routes and rendering are supplied; your class produces their state.

---

## Example

Start with these transactions in this order:

| id | date | txnType | amount | location.id | address | city | zipCode |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 501 | `06-02-2026` | `credit` | `$12.30` | 17 | `6 River Road` | `Bayview` | 10001 |
| 502 | `07-02-2026` | `debit` | `$4.50` | 18 | `9 Field Walk` | `Hilltown` | 10002 |

The initial snapshot has `activeFilter = "all"`. Its items are `(501, "6 River Road", "Bayview", "$12.30", "06-02-2026")` and `(502, "9 Field Walk", "Hilltown", "$4.50", "07-02-2026")`, in that order. Item tuples here follow the `TransactionItem` field order above.

After `view.selectFilter("debit")`, only item 502 is visible. The filter entries are `all: false`, `credit: false`, `debit: true`.

Let `updated` contain just transaction `(503, "08-02-2026", "debit", "$8.00", (19, "2 Lake Street", "Waterton", 10003))`, written here in record-field order. After `view.replaceTransactions(updated)`, `debit` stays selected and the only item is `(503, "2 Lake Street", "Waterton", "$8.00", "08-02-2026")`. Replacing with an empty list leaves `debit` selected and produces no items.
