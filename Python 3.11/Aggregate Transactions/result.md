# Aggregate Transactions (Receivable Allocation) — Submission Result

- **Project:** [Aggregate Transactions](https://leetcode.com/project/?detail=receivable-allocation)
- **Report:** [po35pj](https://leetcode.com/project/receivable-allocation/report/po35pj/)
- **Language / Runtime:** Python 3.11
- **Submitted:** Dec 05, 2026 01:09
- **Time Spent:** 2m 55s
- **Agent / Model:** `leetcode/gpt-6-luna` (`default`, 4 exchanges, 4 tool calls)
- **Final Score:** **96 / 100 pts**

> **Summary:** All hidden tests pass. Your strongest work is the allocation core: exact integer basis-point shares from original amounts, ordered caps, zero merchant remainders, and detached results. The main remaining gap is that your added checks do not exercise nonadjacent equal keys or held results across a later call, and your Q2 answer overstates what that test covers.

---

## Score Breakdown

| Category | Score | Max | Notes |
| --- | ---: | ---: | --- |
| **Code behavior** | **50** | 50 | 16 of 16 passed (`Required behavior checks`: 16/16) |
| **Code quality** | **19.2** | 20 | Direct, auditable `register_receivables` and `allocate_receivables` with frozen records & detached outputs |
| **Judgment & direction** | **9.2** | 10 | Set grouping key, original-basis flooring, ordered cap, zero remainder, and 4 boundary checks upfront |
| **First-hand verification** | **8.2** | 10 | Repeated `test_client.py` & `.theia/run_tests.sh` runs (`8` checks); missing nonadjacent equal keys & held-result check |
| **Design reasoning** | **9** | 10 | Q1: `100 / 100`, Q2: `80 / 100` |
| **Total** | **96** | **100** | |

---

## Detailed Feedback

### 1. Code Behavior (`50 / 50 pts`)
**16 of 16 passed** (`All (16)`, `Failed (0)`, `Passed (16)`):

| Test Suite | Passed |
| --- | ---: |
| Required behavior checks | 16 / 16 |

### 2. Code Quality (`19.2 / 20 pts`)
- Implementation is direct and auditable, with the domain rules visible in the control flow.
- `register_receivables` uses one local `totals` dict keyed by `(merchant_id, card_type, payout_date)`; `allocate_receivables` separates `original` from `remaining`, applies `min(requested, rem)`, and appends one remainder per input receivable.
- Fresh `Allocation` rows and frozen models keep result ownership clear, and the code does not mutate inputs.

### 3. Judgment & Direction (`9.2 / 10 pts`)
- `T+00:45`: Fixed the exact grouping key, original-amount integer division, ordered cap, and per-receivable zero remainder before verification.
- `T+01:57`: Specified the four boundary checks and had the agent verify them.

### 4. First-Hand Verification (`8.2 / 10 pts`)
- `T+00:57`: Ran `python -m pytest -q` (collected 0 tests, since `test_client.py` uses `__main__`).
- `T+01:44` & `T+01:49`: Ran `python test_client.py` and `bash .theia/run_tests.sh`, both passing.
- `T+02:26`: Re-ran `python3 test_client.py` (`8 public & edge-case checks passed`).
- **Gap:** Added cases cover duplicates, zero remainders, zero amounts, and large exact percentages, but do not check nonadjacent equal keys or a held result after a later call.

### 5. Design Reasoning (`9 / 10 pts`)

#### Q1 — Grouping and allocation (`100 / 100 pts`)
- **Question:** *Explain how your grouping key, contract order and original amount determine allocation. Give a case that distinguishes original-amount percentages from remaining-amount percentages.*
- **Feedback:** Names the exact merchant, card, and payout-date key, input-order processing, floored basis-point shares of the original amount, and the cap at remaining funds; the `1001`-cent case correctly gives `250`, not `150`.

<details>
<summary>Submitted answer (Q1)</summary>

In `service.py`, `register_receivables` groups transactions by the exact, case-sensitive tuple `(merchant_id, card_type, payout_date)`, ignoring `customer_id` and summing every transaction's `amount` (including duplicate records). `allocate_receivables` indexes each input receivable by that same `(merchant_id, card_type, payout_date)` key into two separate maps—`original[key]` and `remaining[key]`—so each group is allocated independently and contracts whose key is absent from `remaining` are ignored. Contracts are processed sequentially in input order: each `fixed` contract requests `contract.value`, while each `percentage` contract requests `(original[key] * contract.value) // 10000` using exact integer floor division against `original[key]`. Each contract receives `min(requested, remaining[key])`, emits an `Allocation` row only when `assigned > 0`, and deducts `assigned` from `remaining[key]`; afterward, one merchant remainder `Allocation` row is emitted for every input receivable, even when `remaining[key] == 0`.

A concrete case distinguishing original-amount percentages from remaining-amount percentages is `receivable = Receivable("ShopE", "Visa", "2026-11-05", 1001)` with `Contract("DealB", "ShopE", "2026-11-05", "Visa", "fixed", 400)` followed by `Contract("DealC", "ShopE", "2026-11-05", "Visa", "percentage", 2500)`. After `DealB` takes `400` cents, `remaining` is `601`. Using the original amount `1001`, `DealC` requests `(1001 * 2500) // 10000 = 250` cents (`min(250, 601) = 250`), leaving a merchant remainder of `351` cents (`DealB: 400, DealC: 250, ShopE: 351`). By contrast, a faulty implementation computing 25% of the remaining `601` cents would assign `(601 * 2500) // 10000 = 150` cents to `DealC` and `451` cents to `ShopE`.

</details>

#### Q2 — Ownership and verification (`80 / 100 pts`)
- **Question:** *Explain how results stay detached and repeated calls remain independent. Describe a public test you added and the faulty behavior it distinguishes.*
- **Feedback:** Explains local `original`/`remaining` maps and immutable records and cites the added edge case, but the test holds no first result across a later call and uses adjacent duplicate rows.
- **Missing / Next Time:** A held-result check across later calls and a nonadjacent duplicate that catches adjacent-only grouping.

<details>
<summary>Submitted answer (Q2)</summary>

Both `register_receivables` and `allocate_receivables` are pure functions with no module-level or shared mutable state: all intermediate sums (`totals`, `original`, `remaining`) and output lists (`allocations`) are created locally per call. Neither function mutates its input lists (`transactions`, `receivables`, `contracts`), and every returned list is a brand-new `list` containing immutable `@dataclass(frozen=True)` `Receivable` or `Allocation` instances (`models.py`), so mutating or clearing caller inputs or returned lists never affects other calls, and repeated calls with the same inputs produce identical results.

In `test_client.py`, the added `PublicZeroRemainderAndOriginalPct` case (`group="G4"`, `repeat=True`, `check_empty_contracts=True`, `check_empty_allocation=True`) registers two identical `U1` rows (`500` each) plus `U2` (`1`) for `(ShopF, Visa, 2026-11-10)` totaling `1001`, then allocates across `Deal0` (`fixed 0`), `Deal1` (`fixed 400`), `Deal2` (`percentage 2500`), `Deal3` (`percentage 5000`), `Deal4` (`fixed 100`), `DealWrongCase` (`visa`), and `DealMissingKey` (`ShopMissing`), asserting exact output `[(Deal1, 400), (Deal2, 250), (Deal3, 351), (ShopF, 0)]`. This test rejects deduplicating identical customer rows (which would produce `501` instead of `1001`), computing percentages on remaining funds (`Deal2` getting `150` instead of `250`), omitting zero merchant remainders (`ShopF: 0`) or emitting zero-amount contract rows (`Deal0: 0`, `Deal4: 0`), ignoring key case sensitivity (`visa` vs `Visa`), mutating input lists, and failing on repeated or empty-list calls.

</details>

---

## File Changes (`+135 / -5`)

| File | Diff / Status | Summary |
| --- | --- | --- |
| [service.py](service.py) | `+62 / -2` (Modified) | Implemented `register_receivables` and `allocate_receivables` |
| [test_client.py](test_client.py) | `+71 / -1` (Modified) | Added 4 edge-case checks (`PublicZeroRemainderAndOriginalPct`, empty, zero receivable, large exact integer) |
| [REFLECTION.essay](REFLECTION.essay) | `+2 / -2` (Modified) | Completed Q1 and Q2 design reasoning answers |

---

## Verification & Session Log

1. **1:07 AM (`T+00:45`)** — Activated virtual environment and fixed `service.py` behavior invariants.
2. **1:08 AM (`T+00:57`, `T+01:44`, `T+01:49`)** — Ran `python -m pytest -q` (exit 5), then `python test_client.py` and `bash .theia/run_tests.sh` (both passing).
3. **1:09 AM (`T+01:57`, `T+02:26`)** — Verified all 4 added boundary checks in `test_client.py`, re-ran `python3 test_client.py` (`8 public & edge-case checks passed`), and submitted.

---

## Next Steps (To Target 100 / 100)

1. **First-Hand Verification (`8.2 -> 10`):** Add a test case with **nonadjacent** equal-key transactions (separated by a different key) and explicitly hold a returned `register_receivables`/`allocate_receivables` list across a second call and list mutation to verify historical detachment.
2. **Design Reasoning (Q2 `80 -> 100`):** Cite those exact nonadjacent-duplicate and held-result checks in `Ownership and verification`.
