# Python 3.11 — LeetCode Project Solutions

[← Back to Root Repository](../README.md)

This directory contains **14 completed Python 3.11 LeetCode Project engineering challenges**, including full source implementations, test suites, problem statements (`Description.md`, `OVERVIEW.md`, `README.md`), design reflections (`REFLECTION.essay`), and submission reports (`result.md` / `RESULT.md`).

---

## Track Summary

- **Completed Projects:** `14 / 14`
- **Behavior Test Pass Rate:** `100%` (`50 / 50` behavior score across all 14 submissions)
- **Score Range:** `86` – `98 / 100` (**Average:** `93.43 / 100`)
- **Runtime:** Python 3.11

---

## Projects Index

| # | Project | Focus Areas | Implementation Files | Tests | Score | Docs & Reports |
| ---: | --- | --- | --- | --- | ---: | --- |
| 1 | [Aggregate Transactions](./Aggregate%20Transactions) | Composite-key aggregation, integer basis-point allocation, remainder rows | `service.py`, `csv_io.py`, `models.py` | `test_client.py` | **96 / 100** *(16/16)* | [README](./Aggregate%20Transactions/README.md) · [Result](./Aggregate%20Transactions/result.md) · [Reflection](./Aggregate%20Transactions/REFLECTION.essay) |
| 2 | [Apparel Shopping Cart](./Apparel%20Shopping%20Cart) | Ordered cart state, arbitrary-precision totals, immutable snapshots, web UI | `cart.py`, `server.py`, `models.py`, `web/` | `test_client.py` | **86 / 100** *(15/15)* | [README](./Apparel%20Shopping%20Cart/README.md) · [Result](./Apparel%20Shopping%20Cart/result.md) · [Reflection](./Apparel%20Shopping%20Cart/REFLECTION.essay) |
| 3 | [Currency Conversion](./Currency%20Conversion) | Directed FX graph, simple-path search, atomic batch rollback | `service.py`, `app.py`, `server.py`, `models.py` | `test_client.py` | **97 / 100** *(24/24)* | [README](./Currency%20Conversion/README.md) · [Result](./Currency%20Conversion/result.md) · [Reflection](./Currency%20Conversion/REFLECTION.essay) |
| 4 | [Event Recommendation System](./Event%20Recommendation%20System) | SeatScout composable campaign rules, time/geo filters, tier fallback | `campaigns.py`, `models.py` | `test_client.py` | **97 / 100** *(11/11)* | [README](./Event%20Recommendation%20System/README.md) · [Result](./Event%20Recommendation%20System/result.md) · [Reflection](./Event%20Recommendation%20System/REFLECTION.essay) |
| 5 | [Inventory API](./Inventory%20API) | MongoDB CRUD, owner authorization, unique SKUs, optimistic locking | `service.py`, `server.py`, `model.py` | `test_client.py`, `test_regression.py` | **93 / 100** *(16/16)* | [README](./Inventory%20API/README.md) · [Result](./Inventory%20API/result.md) · [Reflection](./Inventory%20API/REFLECTION.essay) |
| 6 | [Payment Reconciliation](./Payment%20Reconciliation) | ReconcileHub tiered matching, idempotency replay, thread safety | `service.py`, `app.py`, `server.py`, `models.py` | `test_client.py` | **95 / 100** *(40/40)* | [README](./Payment%20Reconciliation/README.md) · [Result](./Payment%20Reconciliation/result.md) · [Reflection](./Payment%20Reconciliation/REFLECTION.essay) |
| 7 | [Payment Validation](./Payment%20Validation) | Form validation, strict ASCII rules, touched state, web UI | `form.py`, `server.py`, `models.py`, `web/` | `test_client.py` | **97 / 100** *(15/15)* | [README](./Payment%20Validation/README.md) · [Result](./Payment%20Validation/result.md) · [Reflection](./Payment%20Validation/REFLECTION.essay) |
| 8 | [Payments api](./Payments%20api) | SQLite account ledger, signed balances, restart persistence | `service.py`, `app.py`, `schema.sql`, `models.py` | `test_client.py` | **88 / 100** *(15/15)* | [README](./Payments%20api/README.md) · [Result](./Payments%20api/result.md) · [Reflection](./Payments%20api/REFLECTION.essay) |
| 9 | [Rate Limiter](./Rate%20Limiter) | Sliding Window & Token Bucket LLM gateway limiter, concurrency | `rate_limiter.py`, `server.py` | `test_rate_limiter.py`, `test_client.py` | **86 / 100** *(22/22)* | [README](./Rate%20Limiter/README.md) · [Result](./Rate%20Limiter/result.md) · [Reflection](./Rate%20Limiter/REFLECTION.essay) |
| 10 | [Return Approval Engine](./Return%20Approval%20Engine) | ParcelPolicy flat JSON parser, 64-bit checks, ordered policy rules | `json_parser.py`, `policy.py`, `cli.py`, `models.py` | `test_client.py`, `test_adversarial.py` | **93 / 100** *(20/20)* | [README](./Return%20Approval%20Engine/README.md) · [Result](./Return%20Approval%20Engine/result.md) · [Reflection](./Return%20Approval%20Engine/REFLECTION.essay) |
| 11 | [Sales Reporting](./Sales%20Reporting) | Parameterized SQLite aggregation, top-k queries, row cap | `service.py`, `app.py`, `support.py`, `database/` | `tests/test_public.py` | **93 / 100** *(9/9)* | [README](./Sales%20Reporting/README.md) · [Result](./Sales%20Reporting/result.md) · [Reflection](./Sales%20Reporting/REFLECTION.essay) |
| 12 | [Shipping Cost](./Shipping%20Cost) | Tiered tariff validation, atomic batching, overflow checks | `service.py`, `app.py`, `server.py`, `models.py` | `test_client.py` | **98 / 100** *(25/25)* | [README](./Shipping%20Cost/README.md) · [Result](./Shipping%20Cost/result.md) · [Reflection](./Shipping%20Cost/REFLECTION.essay) |
| 13 | [Split the Bill](./Split%20the%20Bill) | Half-up integer tipping & `divmod` cent remainder splitting | `split.py` | `test_split.py` | **92 / 100** *(10/10)* | [README](./Split%20the%20Bill/README.md) · [Result](./Split%20the%20Bill/RESULT.md) · [Reflection](./Split%20the%20Bill/REFLECTION.essay) |
| 14 | [Transactions List](./Transactions%20List) | Display projection, mutually exclusive filters, detached snapshots, web UI | `transactions.py`, `server.py`, `models.py`, `web/` | `test_client.py` | **97 / 100** *(12/12)* | [README](./Transactions%20List/README.md) · [Result](./Transactions%20List/result.md) · [Reflection](./Transactions%20List/REFLECTION.essay) |

---

## Domains & Engineering Patterns

- **Fintech & Ledger Systems:** `Aggregate Transactions`, `Payment Reconciliation`, `Payments api`, `Split the Bill`, `Currency Conversion`
- **Database & API Engineering:** `Inventory API` (MongoDB + optimistic locking), `Sales Reporting` (SQLite aggregation & top-k), `Payments api` (SQLite persistence)
- **Concurrency & Infrastructure:** `Rate Limiter` (Sliding Window & Token Bucket under locks), `Payment Reconciliation` (idempotent & thread-safe batching)
- **Parsers, Pricing & Rule Engines:** `Return Approval Engine` (custom flat JSON parser), `Shipping Cost` (interval validation & tiered tariffs), `Event Recommendation System` (composable rules)
- **Stateful Frontend Backends (`web/`):** `Apparel Shopping Cart`, `Payment Validation`, `Transactions List`

---

## Standard Project Layout

Each project folder typically follows this structure:

- `Description.md` / `OVERVIEW.md` — Problem summary and tested concepts
- `README.md` — Full specification, API contracts, and run instructions
- `REFLECTION.essay` — Design reasoning and post-implementation reflection
- `result.md` *(or `RESULT.md`)* — Submission score breakdown and grader notes
- `requirements.txt` — Python dependencies for that project
- Source & test files (`service.py`, `app.py`, `server.py`, `models.py`, `test_client.py`, etc.)

---

## Quick Start (Per Project)

Each project manages its own dependencies via `requirements.txt`:

```powershell
cd "<Project Folder>"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest
```

Projects using Python's built-in `unittest` (`Event Recommendation System`, `Inventory API`, `Payment Reconciliation`, `Payments api`, `Rate Limiter`, `Return Approval Engine`, `Shipping Cost`) can also be executed directly with:

```powershell
python -m unittest discover -v
```

> **Note:** `Inventory API` requires a reachable MongoDB instance (`pymongo`), while `Return Approval Engine` uses only the Python 3.11 standard library.
