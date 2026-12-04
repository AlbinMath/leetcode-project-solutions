
# Payments API

---

## What you should know

Mode: Completion.

Suggested Time: Up to 60 minutes

This version uses Python 3.11.

A small account service accepts payment records and reports each account's balance. The HTTP server and database schema are supplied. Complete the database operations so records survive a restart and separate accounts stay independent.

This is a completion task in **Python 3.11**. Implement the three missing operations in `service.py`.

---

## Scenario

A small account service records payments and reports each account's balance. The HTTP server and database schema are already provided.

---

## Files

Edit `service.py` and keep its public signatures. The public tests are editable; you may add your own cases. The application uses a local SQLite file and needs no external database service.

---

## Public API

```text
create_account(database: sqlite3.Connection) -> Account
get_account(database: sqlite3.Connection, account_id: int) -> Account | None
create_payment(database: sqlite3.Connection, account_id: int, amount: int) -> Payment | None
```

The supplied `models.py` defines the value types and database-opening helper. An account has `id` and `balance`; a payment has `id`, `account` and `amount`. Use the supplied types. A missing account returns `None`; it is a normal result, not a database error. Database errors may propagate as native database exceptions.

| Operation | Required behavior |
| --- | --- |
| Create an account | Insert an account and return its ID with balance 0. IDs start at 1 in a new database and increase by 1 for successful creations. |
| Get an account | Return its ID and the sum of all its payment amounts. An account with no payments has balance 0. Return the missing result if the account does not exist. |
| Create a payment | For an existing account, insert a payment and return its ID, account ID and amount. For a missing account, return the missing result without changing records or consuming an ID. |

Account IDs and payment IDs have separate sequences. Two identical payment submissions create two different records. An amount may be positive, negative or zero; there is no overdraft check. A zero payment still creates a record and advances the payment ID sequence.

---

## Requirements

### Persistence and inputs

Use the provided SQLite database and `schema.sql`:

```sql
accounts(id INTEGER PRIMARY KEY AUTOINCREMENT)
payments(id INTEGER PRIMARY KEY AUTOINCREMENT,
         account_id INTEGER NOT NULL REFERENCES accounts(id),
         amount INTEGER NOT NULL)
```

The helper creates this schema when absent and enables foreign keys. Keep the schema intact and store the records in these tables. Closing and reopening a database must preserve its accounts, payments, balances and ID sequences. Independent database files must not share state. All calls are sequential; concurrency is outside this task. Do not close the caller's database connection.

Amounts are integer cents within −1,000,000,000..1,000,000,000. IDs are positive integers; every ID and accumulated balance fits in the exact integer range ±(2^53−1). Native API inputs have the stated valid types. Do not add rounding, currency conversion, authentication, transfers, refunds or idempotency. The task does not require a particular query structure or number of queries.

### HTTP behavior

The fixed adapter calls your functions and serializes their results. Both forms with and without a trailing slash are supported:

| Request | Successful response | Missing account |
| --- | --- | --- |
| `POST /accounts/` with an empty body | 201, `{"id":1,"balance":0}` for the first account | — |
| `GET /accounts/<id>/` | 200, `{"id":1,"balance":2500}` in the example below | 404 |
| `POST /payments/` with `{"account":1,"amount":1000}` | 201, `{"id":1,"account":1,"amount":1000}` for the first payment | 404 |

The adapter validates payment JSON: exactly `account` and `amount`, both mathematically integral JSON numbers within the bounds above. Booleans and numeric strings are invalid; `1`, `1.0` and `1e0` represent the same value. Malformed payment input returns 400. Unknown paths or unsupported standard HTTP methods return 404. Error-body wording is not part of the task. The transport is supplied code; implement the native operations rather than replacing the server.

---

## Implementation checklist

Implement three database operations: create an account, look up an account with its balance, and record a payment.
An account’s balance is the sum of its payment amounts, including both positive and negative amounts. Recording a payment for a missing account changes nothing and consumes no ID. All data, including ID sequences, must survive closing and reopening the database, and separate databases share no state.

---

## Running locally

Click **Run** in the IDE to run the public tests.

Answer the two short design and verification questions in `REFLECTION.essay`. You may add your own public tests.

### Optional: run the server yourself

**Run** does not need this.

```bash
bash .theia/run_server.sh
```

The server listens on port 8000 by default. `PORT` changes the port; `DATABASE_PATH` selects the SQLite file (default `data/payments.db`). From another terminal:

```bash
curl -X POST http://127.0.0.1:8000/accounts/
curl -X POST http://127.0.0.1:8000/payments/ -H 'Content-Type: application/json' -d '{"account":1,"amount":1000}'
curl http://127.0.0.1:8000/accounts/1/
```

---

## Example

Starting with an empty database:

1. Create an account → `{"id":1,"balance":0}`.
2. Create a payment of 1000 cents for account 1 → `{"id":1,"account":1,"amount":1000}`.
3. Create a payment of 1500 cents for account 1 → `{"id":2,"account":1,"amount":1500}`.
4. Get account 1 → `{"id":1,"balance":2500}`.
5. Create a second account → `{"id":2,"balance":0}`.

Reopening the same database does not change either balance.
