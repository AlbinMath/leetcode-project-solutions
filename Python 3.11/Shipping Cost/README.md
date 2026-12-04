
# Shipping Cost

---

## What you should know

Mode: Completion.

Suggested Time: Up to 60 minutes

This version uses Python 3.11.

This is a completion exercise in Python 3.11. An order's destination and product tariffs determine its shipping quote. Flat per-unit, graduated incremental and fixed bracket prices must work together.

Implement the three missing operations in `service.py` and answer `REFLECTION.essay`. Keep the supplied public API and fixed transport/model files unchanged. You may add helpers and regression tests.

---

## Scenario

A shipping service quotes orders from the destination country and product tariffs. Tariffs combine per-unit tiers and fixed-fee brackets.

---

## Files

Work in the workspace for the selected runtime.

---

## Public API

`ShippingService` exposes:

```text
register_rules(rules), calculate_shipping(country, items), list_rules(country=None)
```

Success values: `(status, payload)`. Error fields: `models.ServiceError.status / .code`.

Errors are raised using the supplied ServiceError type. Success returns the status together with the payload; collection snapshots may be immutable.

---

## Requirements

### Contract

Country codes match `[A-Z]{2,5}`. Product identifiers match `[A-Za-z0-9_-]{1,32}`. Matching is exact and case-sensitive; do not trim or normalize fields. All decimal tokens contain only ASCII digits, with leading zeros allowed. Each numeric token is at most 1,000,000. Money is integer cents.

### Register tariffs

Each rule string has exactly six comma-separated fields:

```text
country,product,type,minQuantity,maxQuantity,cost
GB,crate,incremental,1,3,120
GB,crate,fixed,4,*,250
```

`type` is `incremental` or `fixed`. Minimum and finite maximum quantities are nonnegative; `cost` is positive. `*` is the only unbounded maximum. An empty batch or invalid field gives `400 invalid_input`. Validate the syntax of every line before checking schedules, so a syntax error takes precedence over a schedule error anywhere in the batch.

Collect all lines for each `(country, product)`, then sort by minimum quantity. Tiers describe closed integer intervals of purchased units. The first tier starts at **1**; each next minimum is the previous finite maximum plus one; every finite maximum is at least its minimum; and exactly the final tier ends in `*`. Reject gaps, overlaps, repeated starts, tiers after `*`, a zero anchor or a finite terminal tier with `422 invalid_rules`.

Commit the whole valid batch together. A failure changes nothing, including other countries or products in the batch. Each touched pair replaces its complete previous schedule; untouched pairs remain. The success payload is `{"registered_count": number_of_input_lines}` with status 201. Input order need not follow country, product or tier order.

### Quote an order

Items are strings `"product,quantity"`, each with exactly two fields. Quantity must be positive and bounded by 1,000,000. Add quantities for repeated products before pricing; each product's aggregate must also be at most 1,000,000. Zero is not a purchased unit. Reject a zero-quantity line rather than inventing a unit-zero tier.

Apply errors in this order:

1. Invalid country syntax or invalid item container: `400 invalid_input`.
2. A valid country with no registered tariffs: `404 country_not_found`, including for an empty order.
3. Any malformed item, invalid quantity or aggregate quantity overflow: `400 invalid_input`.
4. Any product missing from that country's tariffs: `404 product_not_found`.
5. A product fee or order total above 2,147,483,647 cents: `400 invalid_input`. Use exact arithmetic before checking this bound.

For an empty order in a known country, return status 200 and `{"total_cost":0,"country":country,"breakdown":[]}`. For each nonempty product quantity, fill tiers from unit 1 upward. An incremental tier charges `entered_units * cost`; a fixed tier charges `cost` once if any units enter it. **Add fees from all entered tiers.** A later tier does not replace earlier fees. A terminal fixed tier may be unbounded.

Return status 200 and a quote containing `total_cost`, `country` and `breakdown`. Each breakdown row has `product`, aggregated `quantity` and `cost`. Sort rows by product in ascending ASCII order.

### List and own state

Without a country filter, list all tariffs. With a filter, list exact matching country rows; an unmatched filter, even an empty or malformed string, returns an empty list without creating a country. Status is 200. Each row contains `country`, `product`, `type`, `min_quantity`, `max_quantity` (`null` for `*`) and `cost_cents`. Sort by country, product and minimum quantity, in that order.

Do not change caller inputs. Returned containers and rows must be detached from internal state; either immutable snapshots or mutable copies are allowed. Previously returned results must stay unchanged after later registration. Different service instances own independent state.

Calls to one service instance are sequential. The supplied HTTP adapter serializes requests. Concurrent service calls, persistence, route selection, inventory and payments are outside this exercise.

### Supplied HTTP adapter

The server starts with no registered tariff rules and listens on `127.0.0.1:8080` (`PORT` overrides the port). It supplies `POST /rules` with `{"rules":[...]}`, `POST /calculate` with `{"country":"US","items":[...]}`, and `GET /rules` with optional `?country=US`. Responses use the payloads above. Invalid JSON gives `400 {"error":"invalid_json"}`; invalid request fields give `400 {"error":"invalid_input"}`; unknown routes give `404 {"error":"not_found"}`; unsupported methods on known routes give `405 {"error":"method_not_allowed"}`. Service errors become `{"error":code}` with their status. Extra request fields are ignored. HTTP handling is supplied infrastructure; implement the service methods.

---

## Implementation checklist

Parse and validate batches of tariff rules.
- Each country and product needs a gap-free, non-overlapping tier schedule that starts at unit 1 and ends unbounded.
- Register each batch atomically, replacing only the schedules it touches.
- To quote an order, merge repeated products, then fill tiers from the first unit and add up the fees of every tier reached.
- Errors follow a fixed precedence, and totals are checked against an upper bound using exact arithmetic.

---

## Running locally

Click **Run** in the IDE to run the public tests. The starter fails until the missing service behavior is implemented. Public tests demonstrate part of the contract; add your own boundary and rollback checks.

Complete each `answer` field in `REFLECTION.essay`. Future scaling questions are discussion only.

### Optional: run the server yourself

**Run** does not need the server. To start the supplied server after implementing the service:

```bash
python3 server.py
```

---

## Example

Register these four lines, then quote `country="US"`, `items=["monitor,10","keyboard,3","keyboard,4"]`:

```text
US,monitor,incremental,1,*,400
US,keyboard,incremental,1,2,800
US,keyboard,fixed,3,5,1500
US,keyboard,incremental,6,*,600
```

The seven keyboards cost `2*800 + 1500 + 2*600 = 4300`. Ten monitors cost `10*400 = 4000`. The complete quote is:

```json
{"total_cost":8300,"country":"US","breakdown":[{"product":"keyboard","quantity":7,"cost":4300},{"product":"monitor","quantity":10,"cost":4000}]}
```
