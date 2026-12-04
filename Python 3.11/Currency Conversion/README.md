
# Currency Conversion

---

## What you should know

Mode: Completion.

Suggested Time: Up to 60 minutes

This version uses Python 3.11.

Implement `service.py` and answer `REFLECTION.essay`. Keep the supplied public interfaces and fixed transport files. You may add helpers and tests. Click **Run** in the IDE to run the public tests.

---

## Scenario

A payments service receives directed exchange-rate quotes. Customers need the direct rate, every route through at most one intermediate currency, or the best multi-hop route.

Complete the in-memory service; storage, authentication and market-data feeds are outside this task.

Calls on each service instance are sequential. A registration must publish its entire validated batch or change nothing. Returned results must be detached snapshots; mutable copies and immutable results are both allowed. Different service instances share no state. The supplied HTTP demo serializes service calls.

---

## Files

Work in the workspace for the selected runtime.

---

## Public API

All five methods belong to the native `CurrencyExchangeService` class.

```text
CurrencyExchangeService()
register_rates(rates_stream: str) -> tuple[int, dict]
get_direct_rate(from_currency: str, to_currency: str) -> tuple[int, dict]
get_single_hop_rates(from_currency: str, to_currency: str) -> tuple[int, dict]
get_best_rate(from_currency: str, to_currency: str) -> tuple[int, dict]
list_pairs(from_currency: str | None = None) -> tuple[int, list[dict]]
```

`models.ServiceError` has integer `status` and string `code`. Successful methods return `(status, body)`. Failures raise `models.ServiceError`.

The response shapes below use JSON notation to describe values, not serialized strings. All returned numbers must be numbers, not booleans or strings. An omitted pair-list filter (or null) lists all pairs. Array results preserve the stated order. Return exactly the fields shown, without additional fields.

---

## Requirements

### Registration

`register_rates` accepts a nonempty string `FROM:TO:RATE,FROM:TO:RATE,...`.

- Codes contain exactly 3 to 5 uppercase ASCII letters. Do not trim or normalize fields. Reject self-quotes (`FROM == TO`). Split each record into exactly three colon-separated fields; empty records/fields and extra separators are invalid.
- A rate token must match the complete ASCII grammar `[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?`. Examples: `1`, `1.`, `.5`, `+2.5e-1`. Whitespace, hexadecimal, underscores, Unicode digits, NaN and infinity are invalid.
- Parse each valid token to the nearest IEEE 754 binary64 value. That parsed value must be finite and within **[1e-12, 1e12] inclusive**. Bounds concern the parsed binary64 value. Use ordinary round-to-nearest arithmetic, no monetary rounding and no logarithmic approximation of returned rates.
- The accumulated graph contains at most **8 distinct currencies**, counting both edge endpoints. A batch that exceeds this limit is invalid. Rates are directed: registering one direction never creates its reverse.
- Duplicate directed pairs are allowed. The last record wins, including across calls. Validating any malformed record or exceeding a bound rejects the whole call, including earlier overwrites and new currencies in that call.
- Success: status **201**, body `{"registered_count": n}`, where `n` counts records in this call, including duplicates. Failure: status **400**, code `invalid_input`. Null and other non-string inputs are invalid.

### Queries and error precedence

First validate **both** code formats; a bad format/type yields `(400, invalid_input)`, even if the other code is unknown. Next, if either code has never appeared as an edge endpoint, yield `(404, currency_not_found)`. Finally, if no route exists under the requested hop limit, yield `(404, route_not_found)`.

For equal known codes, direct returns rate `1`, single-hop returns rates `[1]`, and best returns best_rate `1` with path `[code]`. A target-only currency is known. Unknown identities still yield `currency_not_found`.

- **Direct:** status 200, `{"from": S, "to": T, "rate": r}`. For different codes, use exactly the registered edge.
- **Single-hop:** status 200, `{"from": S, "to": T, "rates": [...]}`. Include the direct edge and every `S -> M -> T` with distinct `S`, `M`, `T`. Multiply the two rates. Keep duplicate numeric values from different paths, and sort numerically ascending. Longer routes do not qualify.
- **Best:** status 200, `{"from": S, "to": T, "best_rate": r, "path": [S, ..., T]}`. Consider every **simple directed path**: a currency may occur at most once. Stop at T; profitable cycles cannot be repeated. Compute each path product by multiplying binary64 rates left to right, beginning with 1.

Let **M** be the largest such product. A path is eligible when **M − product <= 1e-5**, using absolute tolerance only. Among eligible paths choose the fewest edges, then the lexicographically smallest complete code sequence (ASCII code order). Anchor eligibility to M, never to a previously selected path. Return the **selected path's actual product**, which may be slightly below M. With at most seven edges, the permitted products remain finite and nonzero. Rate output checks allow absolute difference <= max(1e-100, 1e-12 × |expected|); this output tolerance does not change the path-selection rule. Status codes and registered_count values must match exactly.

**Pair listing:** status 200, an array of `{"from_currency": S, "to_currency": T, "rate": r}`, ordered by source then target. A specified filter follows the same code-format and known-currency checks. A known target-only filter returns an empty array. An empty service lists an empty array.

---

## Implementation checklist

Parse and validate batches of rate quotes, and register each batch atomically: one invalid record rejects the whole batch.
Answer three queries: the direct rate, rates for all routes with at most one intermediate currency, sorted ascending, and the best rate over all simple paths.
Within a small tolerance of the maximum, the best route prefers fewer hops, then the alphabetically smallest path. Errors follow a fixed precedence, and results are detached snapshots.

---

## Running locally

After implementing the service, start the fixed demo with `python3 server.py`. It listens on `127.0.0.1:8080`, seeded with six AUD/USD/EUR/CAD/GBP quotes. HTTP is supplied infrastructure; the assessed implementation consists of the five native service methods.

- `POST /rates` accepts `{"rates": "..."}`; `GET /rates` lists pairs with optional `from` or `from_currency` filter.
- `GET` or `POST /rate/direct`, `/rate/single-hop`, `/rate/best` call the corresponding queries. `/convert/direct`, `/convert/single-hop`, `/convert/best` are aliases. GET reads query parameters; POST reads an object body, with `from`/`to` or `from_currency`/`to_currency`. The short name takes precedence when present; repeated query keys use the first value.
- The response body and status come from the service. Service errors become `{"error": code}`. Malformed nonempty JSON yields `400 invalid_json` before dispatch. Empty bodies act as empty objects. Missing/wrong-type required fields yield `400 invalid_input`. Unknown paths yield `404 not_found`; unsupported methods on known paths yield `405 method_not_allowed`.

Public tests are examples, not the complete contract. Explain atomic updates, snapshot ownership and route/numeric decisions in the reflection questions.

You may add your own public tests and run them directly or with **Run**.

---

## Example

```python
from service import CurrencyExchangeService

service = CurrencyExchangeService()
status, body = service.register_rates("USD:EUR:0.9,EUR:CAD:1.5,USD:CAD:1.2")
```

Registration returns status 201 and `{"registered_count": 3}`. Querying USD to CAD gives:

```json
{"direct": [200, {"from": "USD", "to": "CAD", "rate": 1.2}],
 "single": [200, {"from": "USD", "to": "CAD", "rates": [1.2, 1.35]}],
 "best": [200, {"from": "USD", "to": "CAD", "best_rate": 1.35, "path": ["USD", "EUR", "CAD"]}]}
```

For a separate service, `GBP:JPY:180` succeeds. The next batch `GBP:JPY:200,JPY:usd:2` fails with `invalid_input`; the GBP-to-JPY rate remains 180. JPY-to-GBP fails with `route_not_found` because no reverse edge was registered.
