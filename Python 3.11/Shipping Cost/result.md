# Shipping Cost — Submission Result

- **Project:** [Shipping Cost](https://leetcode.com/project/?detail=shipping-cost)
- **Language / Runtime:** Python 3.11
- **Submitted:** Dec 03, 2026 20:45
- **Time Spent:** 18m 29s
- **Agent / Model:** `leetcode/deepseek-flash` (`default`, 3 exchanges, 8 tool calls)
- **Final Score:** **98 / 100 pts**

> **Summary:** All 25 hidden cases and all 11 public cases pass, and no read-only file is changed. Your strongest work is the phased registration and exact tier arithmetic, backed by the new rollback and boundary tests. There is no required fix; keep the same ownership and precedence checks in any later change.

---

## Score Breakdown

| Category | Score | Max | Notes |
| --- | ---: | ---: | --- |
| **Code behavior** | **50** | 50 | 25 of 25 passed (`Validate tariff ingestion, pricing and detached service state`: 25/25) |
| **Code quality** | **19.2** | 20 | Clear phase boundaries (`_parse_rule_line`, `_parse_uint`, `_validate_schedule`), frozen `_TierRule`, fresh payloads |
| **Judgment & direction** | **9.5** | 10 | Set `_schedules` shape, ASCII regexes, 3-phase registration, 5-step precedence, 3 named tests, and citations upfront |
| **First-hand verification** | **9.2** | 10 | Ran `python -m unittest test_client -v` (11 pass), `curl` HTTP adapter checks, and `.theia/run_tests.sh` |
| **Design reasoning** | **10** | 10 | Q1: `100 / 100`, Q2: `100 / 100`, Q3: `100 / 100` |
| **Total** | **98** | **100** | |

---

## Detailed Feedback

### 1. Code Behavior (`50 / 50 pts`)
**25 of 25 passed** (`All (25)`, `Failed (0)`, `Passed (25)`):

| Test Suite | Passed |
| --- | ---: |
| Validate tariff ingestion, pricing and detached service state | 25 / 25 |

### 2. Code Quality (`19.2 / 20 pts`)
- `service.py` is clean and auditable, with clear phase boundaries and explicit ownership.
- `_parse_rule_line`, `_parse_uint`, and `_validate_schedule` separate field parsing from schedule validation; `register_rules` commits only after both pass.
- `_TierRule` is frozen and stored in tuples, while `calculate_shipping` and `list_rules` build fresh payloads, making detachment easy to verify.

### 3. Judgment & Direction (`9.5 / 10 pts`)
- `T+16:15`: Specified the `_schedules` shape, ASCII regexes, three-phase registration, five-step quote precedence, and read-only file limit before the agent acted.
- `T+16:44`: Asked for the three named regression tests (`test_atomic_rollback_and_detached_state`, `test_syntax_precedence_leading_zeros_and_schedule_errors`, `test_quote_precedence_empty_order_list_filter_and_overflow_bound`).
- `T+17:14`: Directed design reasoning tied to those exact methods and tests.

### 4. First-Hand Verification (`9.2 / 10 pts`)
- `T+16:38`: Ran `python -m unittest test_client -v` and verified all 11 tests passed.
- `T+18:03`: Exercised the HTTP adapter (`curl`) with registration, quote, and list requests and checked the returned quote and rows.
- `T+18:10`: Re-ran `bash .theia/run_tests.sh`.

### 5. Design Reasoning (`10 / 10 pts`)

#### Q1 — Atomic registration and detached state (`100 / 100 pts`)
- **Question:** *Explain how your implementation validates a whole batch before publication, preserves old state on failure, and keeps caller inputs and held results detached. Refer to one regression test.*
- **Feedback:** Explains the three phases, local `grouped` and `staged` state, frozen `_TierRule` storage, and detached results, citing `test_atomic_rollback_and_detached_state` while naming validation, rollback, and snapshot boundaries.

<details>
<summary>Submitted answer (Q1)</summary>

In ShippingService.register_rules (service.py), batch registration executes in three isolated phases so an invalid batch never mutates self._schedules. First, every line in rules is parsed and syntax-validated by _parse_rule_line and _parse_uint into a local grouped dictionary, ensuring any syntax error (400 invalid_input) is caught across the entire batch before schedule rules are evaluated. Second, each (country, product) group in grouped is sorted and validated by _validate_schedule into a local staged dictionary, checking the unit-1 anchor, gap-free and non-overlapping max_quantity + 1 == next.min_quantity transitions, max_quantity >= min_quantity, and a single unbounded * terminal tier (422 invalid_rules). Only after every line and every schedule passes does the commit phase publish staged into self._schedules, replacing only the touched (country, product) pairs while leaving untouched pairs and all existing schedules intact if an exception was raised.

Caller inputs and returned snapshots stay detached at every boundary. register_rules extracts strings into immutable frozen _TierRule dataclasses inside tuples without retaining references to the caller's rules list, calculate_shipping builds brand-new quote dictionaries and breakdown lists on every call, list_rules constructs fresh row dictionaries on every call, and each ShippingService instance owns its own _schedules dictionary. In test_client.py, test_atomic_rollback_and_detached_state verifies all of these invariants: it mutates and clears rules_input after registration, asserts that rejected 422 and 400 batches attempting to overwrite (US, mouse) and add (GB, crate) leave US and CA unchanged without creating GB, mutates and clears held initial_rules and initial_quote containers while verifying subsequent queries and a sibling ShippingService instance remain unaffected, and confirms a valid replacement updates only (US, mouse) while keeping (CA, crate) intact.

</details>

#### Q2 — Aggregation and tier evaluation (`100 / 100 pts`)
- **Question:** *Explain why duplicate product lines must be aggregated before fixed-tier pricing. Analyze time and space costs using line, product and tier counts; suggest one scaling improvement.*
- **Feedback:** Explains why duplicate lines restart tiers and double-charge fixed brackets, gives the `L`, `P`, `T` cost analysis, and proposes prefix costs with `bisect_right` for `O(P log T)`.

<details>
<summary>Submitted answer (Q2)</summary>

Duplicate product lines in calculate_shipping must be aggregated before tier evaluation because tier brackets apply to a product's cumulative purchased quantity starting from unit 1. If repeated lines for the same product (such as "keyboard,3" and "keyboard,4") were priced separately instead of summed to 7, each line would restart at unit 1, which would charge lower tiers and fixed brackets multiple times (or skip higher brackets like [6, *] altogether) and fail to enforce the per-product 1,000,000 aggregate quantity bound.

Let L be the number of input item lines in the order, P be the number of distinct products in the order (P <= L), and T be the maximum number of tiers in a queried product's schedule (or sum(T_p) across the P products). Validating and aggregating the L item lines into aggregated takes O(L) time and O(P) space; sorting the P product keys takes O(P log P) time and O(P) space; and scanning each product's tiers from unit 1 until qty < tier.min_quantity takes O(sum(T_p)) time (worst-case O(P * T)) and O(P) space for the breakdown list. Overall, calculate_shipping runs in O(L + P log P + P * T) time and O(P) auxiliary space.

One concrete scaling improvement for schedules with many tiers (large T) is precomputing cumulative prefix costs at registration time alongside a sorted array of min_quantity boundaries for each (country, product). During calculate_shipping, a binary search (bisect_right) locates the single tier containing qty in O(log T) time and computes the product's total cost in O(1) by adding the cached prefix cost before that tier to the fee of that final entered tier, reducing tier-evaluation time from O(P * T) to O(P log T).

</details>

#### Q3 — Future persisted and versioned tariffs (`100 / 100 pts`)
- **Question:** *Discuss a possible future design for persisted tariffs and multiple service instances. How could a quote retain one tariff version while rates change? This extension is discussion only.*
- **Feedback:** Proposes immutable versioned tariff rows in an ACID store, a transactional active-version pointer, and quotes pinned to one `tariff_version_id` under snapshot isolation.

<details>
<summary>Submitted answer (Q3)</summary>

To persist tariffs and serve requests consistently across multiple stateless ShippingService instances, tariff storage can move into a shared ACID relational database (such as PostgreSQL) using immutable, versioned schedule rows. Each register_rules call runs inside a single database transaction that validates the batch, allocates a monotonically increasing tariff_version_id (or per-(country, product) schedule version), inserts the new immutable tier rows, and atomically updates the active version pointer so every instance sees either the complete old schedule or the complete new batch—never a half-published update.

To ensure a quote retains one consistent tariff version while rates are changing concurrently, calculate_shipping reads a single tariff_version_id at the start of the quote (or runs under REPEATABLE READ snapshot isolation) and evaluates all P products in the order strictly against rows pinned to that tariff_version_id. Because register_rules appends new versioned rows rather than mutating existing rows in place, active quotes never experience mid-order skew where one product uses an old rate and another uses a newly committed rate. Furthermore, persisting generated quotes (including quote_id, tariff_version_id, exact breakdown, and an expiration timestamp) allows downstream checkout or audit calls to retrieve or honor the exact quoted rates even after newer tariff versions have been published, retiring old immutable tariff versions only after all dependent quotes expire.

</details>

---

## File Changes (`+399 / -11`)

| File | Diff / Status | Summary |
| --- | --- | --- |
| [service.py](service.py) | `+189 / -8` (Modified) | Three-phase atomic `register_rules`, 5-step `calculate_shipping`, frozen `_TierRule`, and detached `list_rules` |
| [test_client.py](test_client.py) | `+207` (Modified) | Added 3 regression tests for rollback/detachment, syntax-before-schedule precedence, and quote precedence/overflow |
| [REFLECTION.essay](REFLECTION.essay) | `+3 / -3` (Modified) | Completed Q1, Q2, and Q3 design reasoning answers |

---

## Verification & Session Log

1. **8:27 PM** — Activated virtual environment (`[ -f venv/bin/activate ] && source venv/bin/activate; export PYTHONDONTWRITEBYTECODE=1`).
2. **8:43–8:44 PM (`T+16:15`, `T+16:38`, `T+16:44`, `T+17:14`)** — Specified state shape, regexes, 3-phase registration, and 5-step quote precedence; ran `python -m unittest test_client -v` (`11` passing); directed the 3 regression tests and `REFLECTION.essay` citations.
3. **8:45 PM (`T+18:03`, `T+18:10`)** — Exercised the live HTTP adapter (`curl` registration, quote, and list requests) and re-ran `bash .theia/run_tests.sh`.

---

## Next Steps (To Target 100 / 100)

1. Keep the same phase boundaries, frozen `_TierRule` ownership, and precedence checks in any future edits; optionally add negative HTTP adapter probes (`400 invalid_json`, `405 method_not_allowed`, `404 not_found`) when smoke-testing `server.py`.
