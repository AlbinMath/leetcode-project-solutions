# Sales Reporting — Submission Result

- **Project:** [Sales Reporting](https://leetcode.com/project/?detail=sales-reporting)
- **Report:** [porlyt](https://leetcode.com/project/sales-reporting/report/porlyt/)
- **Language / Runtime:** Python 3.11
- **Submitted:** Dec 05, 2026 00:41
- **Time Spent:** 29m 46s
- **Agent / Model:** `leetcode/gpt-6-luna` (`default`, 2 exchanges, 7 tool calls)
- **Final Score:** **93 / 100 pts**

> **Summary:** All 9 hidden tests pass, and your public suite passes after the final run. Your strongest work is the shared filter and validation structure that keeps eligibility, literal binding, distinct counting, sums, grouping, and top-k limits in SQLite. The most important improvement is in your design reasoning: Q2 should state the exact request and derived totals for the added case.

---

## Score Breakdown

| Category | Score | Max | Notes |
| --- | ---: | ---: | --- |
| **Code behavior** | **50** | 50 | 9 of 9 passed (`SQLite sales reporting`: 9/9) |
| **Code quality** | **17.6** | 20 | Clean `_validate_request` & shared SQL `where_clause`; stale `handle` stub & duplicate `fail` import at top of `service.py` |
| **Judgment & direction** | **7.5** | 10 | Set full implementation contract and 3 named tests upfront; did not diagnose `tests/fixture.py` collection error yourself |
| **First-hand verification** | **8.8** | 10 | Saw initial collection failures, fixed, and verified `5 passed` covering all new boundary/binding/audit cases |
| **Design reasoning** | **9** | 10 | Q1: `100 / 100`, Q2: `80 / 100` |
| **Total** | **93** | **100** | |

---

## Detailed Feedback

### 1. Code Behavior (`50 / 50 pts`)
**9 of 9 passed** (`All (9)`, `Failed (0)`, `Passed (9)`):

| Test Suite | Passed |
| --- | ---: |
| SQLite sales reporting | 9 / 9 |

### 2. Code Quality (`17.6 / 20 pts`)
- `service.py` is readable and keeps validation, filtering, aggregation, and response mapping easy to audit.
- `_validate_request`, `_parse_date`, and `_parse_optional_text` centralize the strict request checks before any query runs.
- The shared `where_clause` and four `context.query` calls keep eligibility, optional filters, distinct active counting, sums, grouping, ordering, and `LIMIT $k` in SQLite.
- **Deduction (-2.4 pts):** The top of `service.py` in the submitted workspace retained a dead first `handle` stub and a duplicate `fail` import.

### 3. Judgment & Direction (`7.5 / 10 pts`)
- `T+22:23`: Specified routing, strict field/date/`k`/filter validation, a shared bound `where_clause`, four SQL aggregates, and the `1 + 3k` row ceiling.
- `T+23:07`: Specified the three added tests, including literal filters, an audit budget, null regions, and tie behavior, directing the agent's test plan.
- **Gap:** Did not diagnose the `tests/fixture.py` circular collection error before moving on.

### 4. First-Hand Verification (`8.8 / 10 pts`)
- `T+17:07`, `T+21:47`, and `T+23:36`: Observed the collection error across repeated runs.
- `T+25:41`: Re-ran `python -m pytest -q tests` after the fixes and confirmed `5 passed`, covering the added boundary, binding, and audit cases beyond the original visible tests.

### 5. Design Reasoning (`9 / 10 pts`)

#### Q1 — Database query design (`100 / 100 pts`)
- **Question:** *Explain how your queries apply eligibility and request filters consistently, bind request values, and stay within the result-row budget.*
- **Feedback:** Traces the shared `where_clause` across all four queries, explains trusted `context.keyspace` insertion versus `$name` binding, shows distinct active counting and independent sums, and accounts for `1 + 3k` rows within the budget.

<details>
<summary>Submitted answer (Q1)</summary>

In `service.py`, `handle` builds one shared parameterized `where_clause` over `context.keyspace` (`"sales"`) and reuses it across all four SQL queries—one scalar summary query and three top-`k` ranking queries—so every metric and ranking sees the exact same filtered set of rows. Eligibility is enforced uniformly in SQL with `type = 'sale'`, `customerStatus IN ('active', 'termed')`, `saleDate IS NOT NULL`, and the half-open interval `saleDate >= $start AND saleDate < $end`, while optional request filters apply identically via `($status IS NULL OR customerStatus = $status)`, `($region IS NULL OR region = $region)`, and `($item IS NULL OR itemName = $item)`. Because `region = $region` evaluates to null when `region` is SQL `NULL`, a concrete `region` filter excludes missing-region rows while an omitted or `null` filter (`$region IS NULL`) retains them; similarly, `COUNT(DISTINCT CASE WHEN customerStatus = 'active' THEN customerId END)` counts each active customer once and evaluates to `0` under `status = 'termed'` or empty intervals.

Every validated request parameter (`start`, `end`, `k`, `status`, `region`, `item`) is passed separately in `params` and bound with `$name` placeholders in `context.query`, never interpolated into SQL text (only the trusted `context.keyspace` identifier is formatted into `FROM`). All filtering, distinct counting, grouping (`GROUP BY customerId` / `GROUP BY itemName`), `COLLATE BINARY` tie-breaking, and `LIMIT $k` truncation run inside SQLite: the scalar summary returns `1` row (`COALESCE(SUM(...), 0)`), and each leader query returns at most `k` rows, keeping total returned rows at most `1 + 3 * k`, well within the `32 + 3 * k` row budget even on large datasets.

</details>

#### Q2 — Verification choices (`80 / 100 pts`)
- **Question:** *Describe a public test you added for a boundary or ranking rule. Explain which plausible faulty implementation it rejects and why the expected report follows from the documents.*
- **Feedback:** Names the added filter/tie case, describes its mixed eligible and ineligible documents, and explains concrete faulty implementations and their wrong outcomes.
- **Missing / Next Time:** State the exact request payload and the full derived aggregate totals for that case.

<details>
<summary>Submitted answer (Q2)</summary>

In `tests/cases.json` and `tests/test_public.py`, `test_filters_status_null_region_and_ties` (`filters_status_null_region_and_ties`) tests status filtering, exact case-sensitive `region` and `item` matching, ineligible document filtering, and UTF-8 byte-order tie-breaking before `LIMIT k`. Its fixture mixes valid `"active"` and `"termed"` sales (`customerId` values `"a"`, `"B"`, `"c"`, `"d"`, `"e"`) with ineligible records (`type = "refund"`, `customerStatus = "unknown"`, and `saleDate = null`), includes both `"north"` and `"NORTH"` plus a `region: null` sale, and introduces tied quantities (`"B"` and `"a"` both with quantity `4` and spend `1000` in `"north"`) alongside case-differing item names (`"Tea_A"` and `"tea_a"`).

This test rejects several plausible faulty implementations: a handler that applies `LIKE` or case-insensitive matching (`COLLATE NOCASE`) or matches `region IS NULL` under a concrete `"north"` filter would wrongly include `"NORTH"` or `null`-region sales; a handler that omits `type = 'sale'`, `saleDate IS NOT NULL`, or valid status checks would inflate totals with the `"refund"`, null-date, or `"unknown"`-status rows; a handler that counts termed customers as active when `status = "termed"` would report `active_customers > 0` instead of `0`; and a handler that orders after applying `LIMIT k` or breaks ties case-insensitively (`"a"` before `"B"`) would pick `"a"` over `"B"` when `k = 2`. The expected outputs follow directly from `README.md` and `database/schema.sql`, which require `"sale"`-only eligibility with valid `"active"` or `"termed"` status and non-null `saleDate`, exact `TEXT COLLATE BINARY` comparisons (where ASCII `'B'` = 66 precedes `'a'` = 97 and `'T'` precedes `'t'`), `active_customers = 0` under `status = "termed"`, exclusion of `null` regions under concrete `region` filters, and tie-breaking before limiting to `k`.

</details>

---

## File Changes (`+788 / -307`)

| File | Diff / Status | Summary |
| --- | --- | --- |
| [tests/cases.json](tests/cases.json) | `+631 / -305` (Modified) | Added `filters_status_null_region_and_ties`, `audit_budget_and_binding`, and `validation_and_http_errors` fixtures |
| [tests/test_public.py](tests/test_public.py) | `+15` (Modified) | Added the 3 public test functions invoking `run_case` |
| [service.py](service.py) | `+140` (Modified) | Implemented `handle`, `_validate_request`, `_parse_date`, `_parse_optional_text`, and 4 parameterized SQLite queries |
| [REFLECTION.essay](REFLECTION.essay) | `+2 / -2` (Modified) | Completed Q1 and Q2 design reasoning answers |

---

## Verification & Session Log

1. **12:11 AM** — Activated virtual environment (`[ -f venv/bin/activate ] && source venv/bin/activate; export PYTHONDONTWRITEBYTECODE=1`).
2. **12:28 & 12:33 AM (`T+17:07`, `T+21:47`)** — Ran `bash .theia/run_tests.sh` and `python -m pytest -q tests` (failed collection due to circular import in `tests/fixture.py`).
3. **12:34–12:35 AM (`T+22:23`, `T+23:07`, `T+23:36`)** — Specified `service.py` contract and the 3 added tests; `pytest` continued failing collection until `tests/fixture.py` was fixed.
4. **12:37 AM (`T+25:41`)** — Re-ran `python -m pytest -q tests` (`5 passed`) and submitted.

---

## Next Steps (To Target 100 / 100)

1. **Code Quality (`17.6 -> 20`):** Ensure no stale `handle` stub or duplicate `fail` import remains at the top of `service.py`.
2. **Design Reasoning (Q2 `80 -> 100`):** State the exact request payload (e.g., `{"start":"2026-05-01","end":"2026-05-10","k":2,"region":"north"}`) and full derived totals (`active_customers: 2`, `total_quantity: 13`, `total_spend_cents: 2800`, and ranked leaders) in the reflection answer.
3. **Judgment & Direction (`7.5 -> 10`):** Explicitly diagnose collection/import errors in chat before asking the agent to move to new tests.
