# LeetCode Project Solutions

A unified multi-language monorepo containing **LeetCode Project** engineering challenges, test suites, design reflections (`REFLECTION.essay`), problem specifications (`Description.md`, `OVERVIEW.md`, `README.md`), and submission reports (`result.md` / `RESULT.md`).

---

## Repository Overview

| Track | Status | Projects | Completed | Avg / Latest Score |
| --- | --- | ---: | ---: | --- |
| **[Python 3.11](./Python%203.11/README.md)** | Active | 14 | 14 | **93.43 / 100** (`86`–`98`) |
| **[Java 21](./Java%2021/README.md)** | Active | 1 | 1 | **96 / 100** |
| **[C++ 20](./C++%2020/README.md)** | Active | 1 | 1 | **85 / 100** |
| **[Go](./Go/README.md)** | Active | 1 | 1 | **93 / 100** |
| **[Node.js 20](./Node.js%2020/README.md)** | Active | 1 | 1 | **82 / 100** |
| **[TypeScript (Node.js 24)](./TypeScript%20%28Node.js%2024%29/README.md)** | In Progress | 1 | 0 | Implemented *(6 / 6 local tests passed)* |

### Highlights
- **18 / 18** submitted projects across **Python 3.11**, **Java 21**, **C++ 20**, **Go**, and **Node.js 20** achieved **100% code behavior scores** (`50 / 50` on every submission).
- **Domains Covered:** Fintech & payments, REST APIs, concurrency & rate limiting, SQL & MongoDB persistence, graph routing, rule engines, state isolation, and web UI adapters.

---

## Python 3.11

### Projects Index

| # | Project | Domain & Focus | Key Modules | Score | Behavior Checks |
| ---: | --- | --- | --- | ---: | --- |
| 1 | [Aggregate Transactions](./Python%203.11/Aggregate%20Transactions) | Receivable aggregation & integer contract allocation | `service.py`, `csv_io.py`, `models.py` | **96 / 100** | 16 / 16 passed |
| 2 | [Apparel Shopping Cart](./Python%203.11/Apparel%20Shopping%20Cart) | Ordered cart state, exact integer totals & web UI | `cart.py`, `server.py`, `models.py`, `web/` | **86 / 100** | 15 / 15 passed |
| 3 | [Currency Conversion](./Python%203.11/Currency%20Conversion) | Directed FX graph, simple-path search & atomic batches | `service.py`, `app.py`, `server.py`, `models.py` | **97 / 100** | 24 / 24 passed |
| 4 | [Event Recommendation System](./Python%203.11/Event%20Recommendation%20System) | SeatScout composable campaign filters & tiers | `campaigns.py`, `models.py` | **97 / 100** | 11 / 11 passed |
| 5 | [Inventory API](./Python%203.11/Inventory%20API) | Stockroom MongoDB CRUD, auth & optimistic locking | `service.py`, `server.py`, `model.py` | **93 / 100** | 16 / 16 passed |
| 6 | [Payment Reconciliation](./Python%203.11/Payment%20Reconciliation) | ReconcileHub invoice matching, idempotency & thread safety | `service.py`, `app.py`, `server.py`, `models.py` | **95 / 100** | 40 / 40 passed |
| 7 | [Payment Validation](./Python%203.11/Payment%20Validation) | Credit-card form validation, touched state & web UI | `form.py`, `server.py`, `models.py`, `web/` | **97 / 100** | 15 / 15 passed |
| 8 | [Payments api](./Python%203.11/Payments%20api) | SQLite account ledger, balances & restart persistence | `service.py`, `app.py`, `schema.sql`, `models.py` | **88 / 100** | 15 / 15 passed |
| 9 | [Rate Limiter](./Python%203.11/Rate%20Limiter) | Sliding Window & Token Bucket LLM gateway rate limiter | `rate_limiter.py`, `server.py` | **86 / 100** | 22 / 22 passed |
| 10 | [Return Approval Engine](./Python%203.11/Return%20Approval%20Engine) | ParcelPolicy flat JSON parser, 64-bit checks & risk rules | `json_parser.py`, `policy.py`, `cli.py`, `models.py` | **93 / 100** | 20 / 20 passed |
| 11 | [Sales Reporting](./Python%203.11/Sales%20Reporting) | Parameterized SQLite aggregation & top-k reporting | `service.py`, `app.py`, `support.py`, `database/` | **93 / 100** | 9 / 9 passed |
| 12 | [Shipping Cost](./Python%203.11/Shipping%20Cost) | Tiered tariff schedule validation, quoting & rollback | `service.py`, `app.py`, `server.py`, `models.py` | **98 / 100** | 25 / 25 passed |
| 13 | [Split the Bill](./Python%203.11/Split%20the%20Bill) | Half-up tipping & exact `divmod` cent remainder splitting | `split.py`, `test_split.py` | **92 / 100** | 10 / 10 passed |
| 14 | [Transactions List](./Python%203.11/Transactions%20List) | Immutable transaction display projection, filtering & web UI | `transactions.py`, `server.py`, `models.py`, `web/` | **97 / 100** | 12 / 12 passed |

### Python 3.11 Project Details

1. **Aggregate Transactions** ([folder](./Python%203.11/Aggregate%20Transactions) · [result](./Python%203.11/Aggregate%20Transactions/result.md))
   - **Problem:** Receivable Allocation — group card payout transactions by `(merchant, card_type, payout_date)`, allocate receivables to fixed and percentage contracts in input order using exact integer arithmetic, and emit merchant remainder rows.
   - **Files:** `service.py`, `csv_io.py`, `models.py`, `test_client.py`, `requirements.txt`, `Description.md`, `OVERVIEW.md`, `README.md`, `REFLECTION.essay`, `result.md`.
   - **Dependencies:** `pytest`, `pytest-timeout`.
2. **Apparel Shopping Cart** ([folder](./Python%203.11/Apparel%20Shopping%20Cart) · [result](./Python%203.11/Apparel%20Shopping%20Cart/result.md))
   - **Problem:** Storefront shopping cart backend with insertion-ordered lines, zero-quantity removal, arbitrary-precision integer totals, and immutable snapshots backed by a static web frontend (`web/`).
   - **Files:** `cart.py`, `server.py`, `models.py`, `public_cases.json`, `test_client.py`, `web/`, `requirements.txt`, `Description.md`, `OVERVIEW.md`, `README.md`, `REFLECTION.essay`, `result.md`.
   - **Dependencies:** `pytest`, `pytest-timeout`.
3. **Currency Conversion** ([folder](./Python%203.11/Currency%20Conversion) · [result](./Python%203.11/Currency%20Conversion/result.md))
   - **Problem:** Directed FX exchange-rate service supporting atomic batch registration, direct rate lookup, 1-intermediate-hop routes, and best simple-path rate search with epsilon-anchored tie-breaking.
   - **Files:** `service.py`, `app.py`, `server.py`, `models.py`, `test_client.py`, `requirements.txt`, `Description.md`, `OVERVIEW.md`, `README.md`, `REFLECTION.essay`, `result.md`.
   - **Dependencies:** `pytest`, `pytest-timeout`.
4. **Event Recommendation System** ([folder](./Python%203.11/Event%20Recommendation%20System) · [result](./Python%203.11/Event%20Recommendation%20System/result.md))
   - **Problem:** SeatScout composable campaign rules (`in_metro_area`, `this_weekend`, `price_under`, `within_days`, `within_miles`, `all_of`, `any_of`) and tiered recommendation pipeline with fallback.
   - **Files:** `campaigns.py`, `models.py`, `test_client.py`, `requirements.txt`, `Description.md`, `OVERVIEW.md`, `README.md`, `REFLECTION.essay`, `result.md`.
   - **Dependencies:** `pytest`, `pytest-timeout` (uses `unittest` in `test_client.py`).
5. **Inventory API** ([folder](./Python%203.11/Inventory%20API) · [result](./Python%203.11/Inventory%20API/result.md))
   - **Problem:** Stockroom MongoDB-backed REST inventory service enforcing per-owner authorization, SKU uniqueness, input validation, and atomic versioned optimistic locking (`find_one_and_update`).
   - **Files:** `service.py`, `server.py`, `model.py`, `test_client.py`, `test_regression.py`, `test_support.py`, `requirements.txt`, `Description.md`, `OVERVIEW.md`, `README.md`, `REFLECTION.essay`, `result.md`.
   - **Dependencies:** `pymongo`, `dnspython` (requires a running MongoDB instance for tests).
6. **Payment Reconciliation** ([folder](./Python%203.11/Payment%20Reconciliation) · [result](./Python%203.11/Payment%20Reconciliation/result.md))
   - **Problem:** ReconcileHub thread-safe invoice and payment reconciliation API with atomic batch commits, tiered matching (memo ID, exact amount, tolerance window), and idempotency key replay/conflict detection.
   - **Files:** `service.py`, `app.py`, `server.py`, `models.py`, `test_client.py`, `requirements.txt`, `LICENSE`, `QUESTION.md`, `Description.md`, `OVERVIEW.md`, `README.md`, `REFLECTION.essay`, `result.md`.
   - **Dependencies:** `pytest`, `pytest-timeout` (uses `unittest` in `test_client.py`).
7. **Payment Validation** ([folder](./Python%203.11/Payment%20Validation) · [result](./Python%203.11/Payment%20Validation/result.md))
   - **Problem:** Five-field payment form validator tracking raw inputs, strict ASCII format rules, injected year bounds, touched/blur visibility state, reset behavior, and immutable snapshots with web UI (`web/`).
   - **Files:** `form.py`, `server.py`, `models.py`, `public_cases.json`, `test_client.py`, `web/`, `requirements.txt`, `Description.md`, `OVERVIEW.md`, `README.md`, `REFLECTION.essay`, `result.md`.
   - **Dependencies:** `pytest`, `pytest-timeout`.
8. **Payments api** ([folder](./Python%203.11/Payments%20api) · [result](./Python%203.11/Payments%20api/result.md))
   - **Problem:** SQLite-backed account and payment ledger supporting account creation, signed balance aggregation, atomic missing-account rejection, and cross-restart persistence.
   - **Files:** `service.py`, `app.py`, `models.py`, `schema.sql`, `test_client.py`, `requirements.txt`, `Description.md`, `OVERVIEW.md`, `README.md`, `REFLECTION.essay`, `result.md`.
   - **Dependencies:** `pytest`, `pytest-timeout` (uses `unittest` in `test_client.py`).
9. **Rate Limiter** ([folder](./Python%203.11/Rate%20Limiter) · [result](./Python%203.11/Rate%20Limiter/result.md))
   - **Problem:** Thread-safe in-memory rate limiter for an LLM API gateway implementing **Sliding Window** and **Token Bucket** strategies with monotonic time handling, isolated client/resource state, and HTTP smoke server.
   - **Files:** `rate_limiter.py`, `server.py`, `test_rate_limiter.py`, `test_client.py`, `requirements.txt`, `LICENSE`, `Description.md`, `OVERVIEW.md`, `README.md`, `REFLECTION.essay`, `result.md`.
   - **Dependencies:** `aiohttp`, `httpx`, `pytest`, `pytest-timeout` (uses `unittest` in `test_rate_limiter.py`).
10. **Return Approval Engine** ([folder](./Python%203.11/Return%20Approval%20Engine) · [result](./Python%203.11/Return%20Approval%20Engine/result.md))
    - **Problem:** ParcelPolicy line-oriented return decision engine with a custom flat JSON subset parser (strict escapes, 64-bit integer bounds, duplicate decoded key rejection) and ordered policy risk evaluation.
    - **Files:** `json_parser.py`, `policy.py`, `cli.py`, `models.py`, `test_client.py`, `test_adversarial.py`, `requirements.txt`, `Description.md`, `OVERVIEW.md`, `README.md`, `REFLECTION.essay`, `result.md`.
    - **Dependencies:** Python 3.11 standard library only (`unittest` in `test_client.py` and `test_adversarial.py`).
11. **Sales Reporting** ([folder](./Python%203.11/Sales%20Reporting) · [result](./Python%203.11/Sales%20Reporting/result.md))
    - **Problem:** Parameterized SQLite sales analytics service validating date ranges, top-k sizes, and optional filters while computing distinct active customers, totals, and deterministic top-k rankings in SQL.
    - **Files:** `service.py`, `app.py`, `support.py`, `database/`, `scripts/`, `tests/`, `requirements.txt`, `Description.md`, `OVERVIEW.md`, `README.md`, `REFLECTION.essay`, `result.md`.
    - **Dependencies:** `pytest`, `pytest-timeout`.
12. **Shipping Cost** ([folder](./Python%203.11/Shipping%20Cost) · [result](./Python%203.11/Shipping%20Cost/result.md))
    - **Problem:** Tiered shipping tariff service enforcing gap-free, non-overlapping schedules starting at unit 1, atomic batch updates, 5-step error precedence, and exact overflow-checked order quoting.
    - **Files:** `service.py`, `app.py`, `server.py`, `models.py`, `test_client.py`, `requirements.txt`, `Description.md`, `OVERVIEW.md`, `README.md`, `REFLECTION.essay`, `result.md`.
    - **Dependencies:** `pytest`, `pytest-timeout` (uses `unittest` in `test_client.py`).
13. **Split the Bill** ([folder](./Python%203.11/Split%20the%20Bill) · [result](./Python%203.11/Split%20the%20Bill/RESULT.md))
    - **Problem:** Restaurant bill-splitting tutorial implementing integer half-up tip calculation and `divmod` cent-level remainder distribution.
    - **Files:** `split.py`, `test_split.py`, `requirements.txt`, `Description.md`, `OVERVIEW.md`, `README.md`, `REFLECTION.essay`, `RESULT.md`.
    - **Dependencies:** `pytest`, `pytest-timeout`.
14. **Transactions List** ([folder](./Python%203.11/Transactions%20List) · [result](./Python%203.11/Transactions%20List/result.md))
    - **Problem:** Transaction history component preserving source order, exact string projection, mutually exclusive `all`/`credit`/`debit` filters, list replacement, and detached snapshots with a web UI (`web/`).
    - **Files:** `transactions.py`, `server.py`, `models.py`, `public_cases.json`, `test_client.py`, `web/`, `requirements.txt`, `Description.md`, `OVERVIEW.md`, `README.md`, `REFLECTION.essay`, `result.md`.
    - **Dependencies:** `pytest`, `pytest-timeout`.

### Running Python 3.11 Tests

```powershell
cd "Python 3.11/<Project Name>"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest
```

For `unittest`-based suites (`Return Approval Engine`, `Rate Limiter`, `Payments api`, `Payment Reconciliation`, `Shipping Cost`, `Event Recommendation System`):

```powershell
python -m unittest discover -v
```

---

## Java 21

### Projects Index

| # | Project | Domain & Focus | Key Modules | Score | Behavior Checks |
| ---: | --- | --- | --- | ---: | --- |
| 1 | [Rate Limiter](./Java%2021/Rate%20Limiter) | Sliding Window & Token Bucket LLM gateway rate limiter | `RateLimiter.java`, `Server.java`, `Decision.java`, `Stats.java` | **96 / 100** | 22 / 22 passed |

### Java 21 Project Details

1. **Rate Limiter** ([folder](./Java%2021/Rate%20Limiter) · [result](./Java%2021/Rate%20Limiter/result.md) · [reflection](./Java%2021/Rate%20Limiter/REFLECTION.essay))
   - **Problem:** Thread-safe in-memory rate limiter for an LLM API gateway supporting **Policy A (Sliding Window)** and **Policy B (Token Bucket)** with per-`(clientId, endpoint)` isolation, monotonic `System.nanoTime()` timing, strongly typed per-policy maps (`windowState`, `bucketState`), and atomic `check(...)` / `stats()` synchronization under `Server.java`'s 16-thread executor.
   - **Files:** `src/main/java/ratelimiter/RateLimiter.java`, `Server.java`, `Decision.java`, `Stats.java`, `src/test/java/ratelimiter/PublicContractTest.java`, `RateLimiterTest.java`, `TestClient.java`, `pom.xml`, `.mvn/`, `Description.md`, `OVERVIEW.md`, `README.md`, `REFLECTION.essay`, `result.md`.
   - **Dependencies:** Java 21 JDK + Maven (`JUnit Jupiter 5.11.4` for tests).

### Running Java 21 Tests

```bash
cd "Java 21/Rate Limiter"
mvn test
```

Optional HTTP smoke test (`Server` on port `8080` + `TestClient.java`):

```bash
mvn -q compile
STRATEGY=policy_a java -cp target/classes ratelimiter.Server
# In a second terminal:
java TestClient.java
```

---

## C++ 20

### Projects Index

| # | Project | Domain & Focus | Key Modules | Score | Behavior Checks |
| ---: | --- | --- | --- | ---: | --- |
| 1 | [Rate Limiter](./C++%2020/Rate%20Limiter) | Sliding Window & Token Bucket LLM gateway rate limiter | `include/rate_limiter.hpp`, `include/types.hpp`, `include/http.hpp`, `server.cpp` | **85 / 100** | 22 / 22 passed |

### C++ 20 Project Details

1. **Rate Limiter** ([folder](./C++%2020/Rate%20Limiter) · [result](./C++%2020/Rate%20Limiter/result.md) · [reflection](./C++%2020/Rate%20Limiter/REFLECTION.essay))
   - **Problem:** Header-only C++20 `RateLimiter` implementation with `std::mutex` + `std::lock_guard`, a single monotonic `std::chrono::steady_clock::now()` sample per request, typed `window_state_` (`std::deque<TimePoint>`) and `bucket_state_` (`TokenBucket`) maps, and POSIX socket HTTP integration (`server.cpp`). Earned `10 / 10` on Design Reasoning (`100 / 100` on both Q1 and Q2).
   - **Files:** `include/rate_limiter.hpp`, `include/types.hpp`, `include/http.hpp`, `server.cpp`, `test_client.cpp`, `tests/test_client.cpp`, `CMakeLists.txt`, `Description.md`, `OVERVIEW.md`, `README.md`, `REFLECTION.essay`, `result.md`.
   - **Dependencies:** C++20 compiler (`g++`/`clang++`), CMake (`>= 3.16`), and POSIX Threads (`server.cpp`/`http.hpp` target Linux/POSIX).

### Running C++ 20 Tests (Linux / POSIX)

```bash
cd "C++ 20/Rate Limiter"
cmake -S . -B build
cmake --build build --parallel 2
ctest --test-dir build --output-on-failure
```

Optional HTTP smoke test (`server` on port `8080` + `test_client`):

```bash
STRATEGY=policy_a ./build/server
# In a second terminal:
./build/test_client
```

---

## Go

### Projects Index

| # | Project | Domain & Focus | Key Modules | Score | Behavior Checks |
| ---: | --- | --- | --- | ---: | --- |
| 1 | [Rate Limiter](./Go/Rate%20Limiter) | Sliding Window & Token Bucket LLM gateway rate limiter | `rate_limiter.go`, `types.go`, `cmd/server/main.go` | **93 / 100** | 22 / 22 passed |

### Go Project Details

1. **Rate Limiter** ([folder](./Go/Rate%20Limiter) · [result](./Go/Rate%20Limiter/result.md) · [reflection](./Go/Rate%20Limiter/REFLECTION.essay))
   - **Problem:** Thread-safe Go `RateLimiter` using `sync.Mutex`, monotonic `time.Now()` sampling once per `Check`, typed `windowState` (`[]time.Time` compacted in place) and `bucketState` (`*tokenBucket`) maps, and HTTP integration (`cmd/server` + `cmd/test-client`). Earned `9.5 / 10` on Design Reasoning (`Q1: 90/100`, `Q2: 100/100`).
   - **Files:** `rate_limiter.go`, `types.go`, `rate_limiter_test.go`, `cmd/server/main.go`, `cmd/test-client/main.go`, `go.mod`, `Description.md`, `OVERVIEW.md`, `README.md`, `REFLECTION.essay`, `result.md`.
   - **Dependencies:** Go standard library (`go 1.22` in `go.mod`; tested with `go1.24.1`).

### Running Go Tests

```bash
cd "Go/Rate Limiter"
go test -v -race -buildvcs=false ./...
```

Optional HTTP smoke test (`cmd/server` on port `8080` + `cmd/test-client`):

```bash
STRATEGY=policy_a go run -buildvcs=false ./cmd/server
# In a second terminal:
go run -buildvcs=false ./cmd/test-client
```

---

## Node.js 20

### Projects Index

| # | Project | Domain & Focus | Key Modules | Score | Behavior Checks |
| ---: | --- | --- | --- | ---: | --- |
| 1 | [Rate Limiter](./Node.js%2020/Rate%20Limiter) | Sliding Window & Token Bucket LLM gateway rate limiter | `rate_limiter.js`, `server.js` | **82 / 100** | 22 / 22 passed |

### Node.js 20 Project Details

1. **Rate Limiter** ([folder](./Node.js%2020/Rate%20Limiter) · [result](./Node.js%2020/Rate%20Limiter/result.md) · [reflection](./Node.js%2020/Rate%20Limiter/REFLECTION.essay))
   - **Problem:** Synchronous single-event-loop `RateLimiter` using `process.hrtime.bigint()`, collision-free `JSON.stringify([clientId, endpoint])` keys, typed `windowState` / `bucketState` maps, and HTTP server integration (`server.js` + `test_client.js`). Earned `10 / 10` on Design Reasoning (`100 / 100` on both Q1 and Q2).
   - **Files:** `rate_limiter.js`, `server.js`, `test_client.js`, `test_client.test.js`, `package.json`, `Description.md`, `OVERVIEW.md`, `README.md`, `REFLECTION.essay`, `result.md`.
   - **Dependencies:** Node.js standard library (`engines`: `>=24 <25` in `package.json`; verified locally on `Node v22.15.1`).

### Running Node.js 20 Tests

```bash
cd "Node.js 20/Rate Limiter"
STRATEGY=policy_a node server.js
# In a second terminal:
node test_client.js
# or
npm test
```

---

## TypeScript (Node.js 24)

### Projects Index

| # | Project | Domain & Focus | Key Modules | Status | Behavior Checks |
| ---: | --- | --- | --- | --- | --- |
| 1 | [Rate Limiter](./TypeScript%20%28Node.js%2024%29/Rate%20Limiter) | Sliding Window & Token Bucket LLM gateway rate limiter | `src/rate_limiter.ts`, `src/types.ts`, `server.js` | Implemented *(local checks passed)* | 6 / 6 passed *(local + HTTP smoke)* |

### TypeScript (Node.js 24) Project Details

1. **Rate Limiter** ([folder](./TypeScript%20%28Node.js%2024%29/Rate%20Limiter) · [result](./TypeScript%20%28Node.js%2024%29/Rate%20Limiter/result.md) · [reflection](./TypeScript%20%28Node.js%2024%29/Rate%20Limiter/REFLECTION.essay) · [description](./TypeScript%20%28Node.js%2024%29/Rate%20Limiter/Description.md))
   - **Problem:** Strict TypeScript `RateLimiter` allocating only the active policy map (`windowState` or `bucketState`), private `policyA`/`policyB` helpers with required monotonic `nowNs: bigint` (`process.hrtime.bigint()`), collision-free `JSON.stringify([clientId, endpoint])` keys, and HTTP server integration (`server.js` + `test_client.js`).
   - **Files:** `src/rate_limiter.ts`, `src/types.ts`, `server.js`, `test_client.js`, `test_client.test.js`, `package.json`, `package-lock.json`, `tsconfig.json`, `Description.md`, `OVERVIEW.md`, `README.md`, `REFLECTION.essay`, `result.md`.
   - **Dependencies:** TypeScript `5.9.3`, `@types/node` `24.0.0` (`engines`: `>=24 <25` in `package.json`; verified locally on `Node v22.15.1`).

### Running TypeScript Tests

```bash
cd "TypeScript (Node.js 24)/Rate Limiter"
npm ci
npm test
```

Optional HTTP smoke test (`server.js` on port `8080` + `test_client.js`):

```bash
STRATEGY=policy_a npm start
# In a second terminal:
node test_client.js
```

---

## Repository Structure

```text
leetcode-project-solutions/
├── .gitignore
├── LICENSE
├── README.md
├── C++ 20/
│   ├── .gitkeep
│   ├── README.md
│   └── Rate Limiter/
├── Go/
│   ├── .gitkeep
│   ├── README.md
│   └── Rate Limiter/
├── Java 21/
│   ├── .gitkeep
│   ├── README.md
│   └── Rate Limiter/
├── Node.js 20/
│   ├── .gitkeep
│   ├── README.md
│   └── Rate Limiter/
├── TypeScript (Node.js 24)/
│   ├── .gitkeep
│   ├── README.md
│   └── Rate Limiter/
└── Python 3.11/
    ├── README.md
    ├── Aggregate Transactions/
    ├── Apparel Shopping Cart/
    ├── Currency Conversion/
    ├── Event Recommendation System/
    ├── Inventory API/
    ├── Payment Reconciliation/
    ├── Payment Validation/
    ├── Payments api/
    ├── Rate Limiter/
    ├── Return Approval Engine/
    ├── Sales Reporting/
    ├── Shipping Cost/
    ├── Split the Bill/
    └── Transactions List/
```

---

## License

Licensed under the [MIT License](./LICENSE).
