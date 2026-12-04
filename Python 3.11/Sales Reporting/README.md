
# Sales Reporting

---

## What you should know

Mode: Completion.

Suggested Time: Up to 60 minutes

This version uses Python 3.11.

Implement a sales report backed by SQLite. The supplied documents record purchases by registered customers; a customer may appear in many sale documents. Your handler validates report parameters, executes parameterized SQLite queries and maps the query results into the response.

The supplied native connection executes SQLite SQL against a local database. Keep filtering, distinct counting, grouping, sums, ordering and top-k limits in the database. Use the supplied connection and bind request values as named parameters. The supplied `keyspace` is a trusted, quoted table identifier `"sales"` and may be inserted into a statement. Do not fetch all sale documents and calculate reports in application code.

Across all query calls for one report request, return at most `32 + 3 * k` result rows in total. A row is one element of a query response array. This budget leaves room for separate scalar queries and three top-k leader queries; combining the reports into one query is optional. Fixture initialization queries do not count toward this limit.

---

## Scenario

A sales database records purchases by registered customers, and one customer may appear in many sales. The business needs a report for a date range, with optional filters.

---

## Files

Edit `service.py` and implement `handle(request, context)`. Keep the supplied API; you may add helpers in the editable service file.

---

## Public API

The supplied `sales` table is created from `database/schema.sql` and populated from `database/sales.json`. Each report sees stable data; simultaneous updates are outside this exercise.

| Field | Meaning |
| --- | --- |
| type | Only `"sale"` documents are eligible. |
| customerId | Nonempty ASCII identifier, at most 40 letters, digits, `_` or `-`. |
| customerName | Display name; not used for counting or tie-breaking. |
| customerStatus | Status recorded for this sale: `"active"` or `"termed"`. |
| itemName | Nonempty Unicode text, at most 100 code points. |
| itemQuantity | Integer from 1 through 1,000,000. |
| totalPrice | Total paid for this sale, in integer cents from 0 through 1,000,000,000,000. It is not a unit price. |
| saleDate | Gregorian date in `YYYY-MM-DD`, within 2020 through 2099. |
| region | Optional nonempty text of at most 100 code points; may be absent or null. |

Missing JSON fields and explicit null are stored as SQL NULL. Text columns use BINARY collation, and quantity and money columns use INTEGER. Documents with a missing/null date or a missing/null/unknown status are ineligible. Other fields of a sale document satisfy the table's types and bounds. All possible aggregate totals fit in an exact integer at most `2^53 - 1`. Different documents for one customer may record different statuses. The active count concerns matching sale documents, not an inferred latest customer profile.

---

## Requirements

### POST /report

Send a JSON object with these fields. Unknown fields are invalid.

| Field | Rule |
| --- | --- |
| start | Required valid date in 2020–2099; inclusive. |
| end | Required valid date in 2020–2099, or exactly `2100-01-01`; exclusive; must be later than start. The extra date is accepted only as end, so sales on `2099-12-31` can be reported. |
| k | Integer 1–20, default 10 when omitted. Explicit null, booleans and fractional numbers are invalid. |
| status | Omitted/null means either eligible status; otherwise exactly `"active"` or `"termed"`. |
| region | Omitted/null means any region, including missing/null. Otherwise nonempty text of at most 100 code points, matched exactly. |
| item | Omitted/null means any item. Otherwise nonempty text of at most 100 code points, matched exactly against itemName. |

For `k`, numeric spellings such as `1`, `1.0` and `1e0` all mean the integer 1.

Text comparisons are case sensitive. Do not trim or interpret quotes, SQL syntax or wildcard characters in values. A concrete region filter does not match a missing/null region. All filters apply to every part of the report.

Return HTTP 200 with these fields:

- `active_customers`: number of distinct customerId values among matching documents whose status is active. A customer with several active sales counts once. A report filtered to termed status has zero active customers.
- `total_quantity`: sum of itemQuantity across matching documents.
- `total_spend_cents`: sum of totalPrice across matching documents.
- `quantity_leaders`: up to k `{ "customer_id": string, "quantity": integer }` entries, grouped by customerId; quantity descending, then customerId ascending.
- `spend_leaders`: up to k `{ "customer_id": string, "spend_cents": integer }` entries, grouped by customerId; spend descending, then customerId ascending.
- `item_leaders`: up to k `{ "item": string, "quantity": integer }` entries, grouped by itemName; quantity descending, then item ascending.

Ascending text order is UTF-8 byte order; no locale folding is applied. Apply the tie order before limiting. With no matching sales, all three scalar fields are 0 and all three arrays are empty. Quantity and spend are independent measures; never multiply totalPrice by itemQuantity.

Invalid request fields, types, dates or bounds return `400 {"error":"invalid_request"}`. Malformed JSON returns `400 {"error":"invalid_json"}` through the supplied adapter. Other standard HTTP method/path combinations return `404 {"error":"not_found"}`. The connection raises an exception for database errors, which the adapter maps to `500 {"error":"internal_error"}`.

Use portable `$name` placeholders and pass the named values separately. Repeated placeholders reuse the same value; unused parameters are permitted. Do not expose database internals in responses.

---

## Implementation checklist

Validate the request's date range, top-k size, and optional status, region, and item filters. Use parameterized queries to compute the number of distinct active customers, total quantity, and total spend, plus top-k rankings by customer quantity, customer spend, and item quantity, with deterministic tie-breaking.
Filtering, grouping, sorting, and limiting must run in the database, and the total number of returned rows is capped.

---

## Running locally

`context.query(statement, parameters)` returns decoded row objects; `context.keyspace` is the trusted quoted table identifier `"sales"`. Bind values using `$name` placeholders and a parameter map whose keys omit the prefix and match `[A-Za-z_][A-Za-z0-9_]*`. Parameter values are scalar values. Extra unused parameter entries are accepted. Queries use read-only connections and may use SELECT statements or CTEs; no particular query structure is required.

The fixed request decoder preserves whole JSON numbers with at most 19 normalized digits as `int` and other numeric tokens as `decimal.Decimal`; use `integer(value)` for the integer type check. It does not convert numeric strings or booleans. SQLite INTEGER results retain exact Python `int` values.

SQLite runs inside the supplied adapter, with no database server, credentials or connection environment variables. The HTTP launcher creates `<SERVICE_DATA>/sales.sqlite3` from the public fixture only when the database file is absent; an existing database is preserved. Native public tests prepare and clean up isolated temporary databases. Database initialization is supplied infrastructure; implement only the report handler.

Click **Run** in the IDE to run the public tests. The first public run fails until the handler is implemented. `PORT` defaults to 8000 and `SERVICE_DATA` defaults to `data` for the database and diagnostic storage.

Answer the short design and verification questions in `REFLECTION.essay`. You may add your own public tests; use **Run** or run additional tests directly. Preserve the public API.

---

## Example

For the supplied six-document fixture:

```json
{"start":"2026-01-01","end":"2026-02-01","k":2}
```

The response is:

```json
{"active_customers":3,"total_quantity":18,"total_spend_cents":5200,"quantity_leaders":[{"customer_id":"b","quantity":8},{"customer_id":"a","quantity":5}],"spend_leaders":[{"customer_id":"a","spend_cents":2000},{"customer_id":"c","spend_cents":2000}],"item_leaders":[{"item":"tea","quantity":10},{"item":"coffee","quantity":8}]}
```

The sale dated February 1 is excluded. Customer b is active for counting because one matching sale records active status; both of b's matching sales contribute to unrestricted rankings. Customer a wins the quantity tie with c by identifier.

The valid request `{"start":"2026-03-01","end":"2026-04-01"}` returns zero totals and empty rankings. The request `{"start":"2026-02-30","end":"2026-03-01"}` returns invalid_request.
