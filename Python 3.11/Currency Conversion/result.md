# Currency Conversion — Submission Result

- **Project:** [Currency Conversion](https://leetcode.com/project/?detail=currency-conversion)
- **Report:** [oz4nzd](https://leetcode.com/project/currency-conversion/report/oz4nzd/)
- **Language / Runtime:** Python 3.11
- **Submitted:** Dec 02, 2026 20:05
- **Time Spent:** 28m 0s
- **Agent / Model:** `leetcode/deepseek-flash` (`default`, 3 exchanges, 13 tool calls)
- **Final Score:** **97 / 100 pts**

> **Summary:** All 24 tests pass. Your strongest work is the staged atomic registration and the simple-path search that anchors epsilon to the global maximum. The one thing to fix is the cut-off final design reasoning answer, which stops mid-sentence.

---

## Score Breakdown

| Category | Score | Max | Notes |
| --- | ---: | ---: | --- |
| **Code behavior** | **50** | 50 | 24 of 24 passed (`Required behavior checks`: 24/24) |
| **Code quality** | **19** | 20 | Clear `service.py` state ownership, staged `register_rates`, and auditable `get_best_rate` |
| **Judgment & direction** | **9** | 10 | Explicit state model, grammar, epsilon rule, error precedence, and test-rewrite choices |
| **First-hand verification** | **9.2** | 10 | Ran `pytest` after each change (`7 passed`) and `bash .theia/run_tests.sh` |
| **Design reasoning** | **9.4** | 10 | Q1: `100 / 100`, Q2: `100 / 100`, Q3: `75 / 100` |
| **Total** | **97** | **100** | |

---

## Detailed Feedback

### 1. Code Behavior (`50 / 50 pts`)
**24 of 24 passed** (`All (24)`, `Failed (0)`, `Passed (24)`):

| Test Suite | Passed |
| --- | ---: |
| Required behavior checks | 24 / 24 |

### 2. Code Quality (`19 / 20 pts`)
- `service.py` is clear and its state ownership is explicit; validation, publishing, and result construction are easy to follow.
- `register_rates` stages `staged_currencies` and `staged_updates` before assigning `_currencies` or `_adj`, so a rejected batch cannot leave partial state.
- `get_best_rate` keeps `max_product` separate from the selected product and returns `list(best_path)`, making the epsilon rule and detached result auditable.

### 3. Judgment & Direction (`9 / 10 pts`)
- Explicit and independent direction: specified the state model, validation grammar, epsilon rule, and error precedence before the agent acted.
- `T+18:08`: Specified `_currencies`, `_adj`, staged updates, the 8-currency cap, and the global-maximum tie rule for `get_best_rate`.
- `T+19:12`: Dictated the added edge cases and chose to rewrite the five tests while keeping the two original cases intact.

### 4. First-Hand Verification (`9.2 / 10 pts`)
- Verified directly and re-ran after changes rather than accepting completion unchecked.
- `T+19:03` & `T+20:47`: Ran `python -m pytest test_client.py -q` after each change and observed `7 passed` each time.
- `T+27:07`: Ran `bash .theia/run_tests.sh` (`7 public & edge-case suites passed`), covering grammar bounds, atomic rejection, duplicate products, and snapshots.

### 5. Design Reasoning (`9.4 / 10 pts`)

#### Q1 — Atomic updates and snapshots (`100 / 100 pts`)
- **Question:** *Explain how invalid batches leave state unchanged and how returned data remains detached. Calls are sequential: distinguish this guarantee from safety under concurrent calls.*
- **Feedback:** Covers staging each record into `staged_currencies` and `staged_updates`, publishing only after the whole batch validates, returning fresh containers at every mutable level, and separating sequential safety from concurrent calls.

<details>
<summary>Submitted answer (Q1)</summary>

In `CurrencyExchangeService.register_rates`, invalid batches leave existing state completely unchanged by strictly separating validation and staging from mutation. Every call begins by checking that `rates_stream` is a nonempty `str`, splitting on `,`, and staging updates into local structures (`staged_currencies = set(self._currencies)` and `staged_updates: list[tuple[str, str, float]]`). Each record is validated—exactly 3 colon-separated fields, 3 to 5 uppercase ASCII letters (`\A[A-Z]{3,5}\Z`), non-reflexive pairs (`src != dst`), complete ASCII rate grammar, finite binary64 conversion within `[1e-12, 1e12]`, and the accumulated `len(staged_currencies) <= 8` bound—before any instance attribute is touched. If any record fails or the currency limit is exceeded, `ServiceError(400, "invalid_input")` is raised and the local staging variables are discarded, ensuring that earlier overwrites and newly introduced currencies from that batch never leak into `self._currencies` or `self._adj`. Only after the entire batch passes validation does the commit phase update `self._currencies` and apply `staged_updates` in order so the last duplicate wins.

Returned data remains detached because every query method (`get_direct_rate`, `get_single_hop_rates`, `get_best_rate`, `list_pairs`) constructs brand-new `dict` and `list` containers (`list(best_path)`, freshly built `rates` list, and new pair dictionaries) holding only immutable `str`, `int`, and `float` scalars. No caller ever receives a reference to `self._adj`, `self._currencies`, or any internal path list, so mutating or clearing a returned response (as verified in `test_client.py`) cannot affect service state or previously captured snapshots, and separate `CurrencyExchangeService` instances share no state.

Because calls on each instance are sequential (and `server.py` serializes `dispatch(...)` with a `threading.Lock`), methods never interleave, making validate-then-commit staging and fresh response copies sufficient for atomicity and snapshot isolation. Under concurrent calls without synchronization, however, this design would not be thread-safe: two concurrent `register_rates` calls could both copy the initial `self._currencies`, individually pass the 8-currency check, and then merge to exceed 8 currencies or cause lost/partial overwrites between `self._currencies` and `self._adj`; similarly, a concurrent reader could observe a torn state mid-commit (e.g., a newly added currency in `self._currencies` before its edges are written to `self._adj`). Concurrent execution would therefore require a mutual-exclusion lock (or copy-on-write immutable graph swap under a lock) around both writes and reads.

</details>

#### Q2 — Routes and numeric comparisons (`100 / 100 pts`)
- **Question:** *Explain simple-path cycle prevention, the cost under the eight-currency bound, and global-maximum epsilon tie selection. Why is the returned product sometimes below the maximum?*
- **Feedback:** Covers per-path `visited` backtracking, the bounded simple-path count under eight currencies, left-to-right products, eligibility against global `M`, shortest then lexicographic selection, and why the returned product can be below `M`.

<details>
<summary>Submitted answer (Q2)</summary>

In `get_best_rate`, cycles are prevented by maintaining a per-path `visited` set during depth-first search (initialized with `{src}` and restored with `visited.remove(nxt)` upon backtracking) and by stopping recursion immediately when `node == dst`. This guarantees that every candidate is a simple directed path where each currency appears at most once and cannot loop through profitable arbitrage cycles (such as `A -> B -> A` with product `> 1`) or detour past the target currency `dst`.

Under the 8-currency bound (`V <= 8`), any simple path between `src` and `dst` has at most `7` edges (at most `6` intermediate nodes). In the worst-case complete directed graph `K_8`, the maximum number of simple paths from `src` to `dst` is `sum(6! / (6 - k)! for k in 0..6) = 1957`. Exhaustive DFS enumeration over at most 1,957 simple paths completes in sub-millisecond time while keeping every product well within finite nonzero binary64 range (`[1e-84, 1e84]`). Full enumeration is also semantically important because multiplicative path optimization with floating-point rounding and an absolute global epsilon rule does not preserve simple-path optimal substructure when profitable cycles exist or when near-ties depend on the global maximum.

Each simple-path product is computed left-to-right in IEEE 754 binary64 arithmetic starting from `1.0`. Once all simple paths are collected, the algorithm determines the global maximum `M = max(product)` and filters to all paths satisfying `M - product <= 1e-5` (anchored strictly to `M`, never chained to an earlier candidate). Among eligible paths, `min(..., key=lambda item: (item[1], item[2]))` selects the fewest edges (`len(path) - 1`), breaking remaining ties by the lexicographically smallest complete currency code sequence in ASCII order.

The returned `best_rate` can be slightly below `M` because any shorter path (fewer hops)—or an equal-hop path with a lexicographically smaller code sequence—whose product `p` satisfies `0 <= M - p <= 1e-5` wins the tie-break over the longer or lexicographically later path that achieved `M`. Since the API returns the selected path's actual left-to-right binary64 product `p` rather than `M`, `best_rate` is legitimately up to `1e-5` below `M`.

</details>

#### Q3 — Scaling the service (`75 / 100 pts`)
- **Question:** *Discuss one design change for larger graphs or live quote feeds, including the semantic tradeoff. This is discussion only; no distributed implementation is required.*
- **Feedback:** Covers hop-bounded Bellman-Ford/DP in log space and names trade-offs for simple-path semantics, global epsilon pruning, and rounding.
- **Missing / Next Time:** The submitted answer cut off mid-sentence (`...edge cases close to the M - product`), leaving the log-arithmetic rounding trade-off unfinished.

<details>
<summary>Submitted answer (Q3)</summary>

For larger currency graphs (for example, V = 100+ currencies), exhaustive simple-path DFS with O((V - 2)!) complexity becomes computationally intractable, particularly when combined with high-frequency live quote feeds. A more scalable approach is to replace exhaustive DFS with a hop-bounded Bellman-Ford / Dynamic Programming algorithm in log-space, using: `weight = -math.log(rate)`. The algorithm limits the search to a fixed maximum hop count K (for example, K = 3 or 4 edges) while retaining the actual exchange rates to recompute the winning path's true binary64 product. Finding the highest-rate route within K hops reduces query complexity from factorial time to polynomial time, specifically O(K * |E|). This makes the service more suitable for large currency networks and frequent exchange-rate updates.

However, this design introduces three important semantic tradeoffs compared to the existing contract:
1. Simple-Path vs. Bounded-Walk Semantics: Standard K-hop Bellman-Ford tracks only the best value for each (hops, node) state without maintaining per-path visited sets. Consequently, when profitable cycles exist (product > 1, corresponding to negative log-weight cycles), a K-hop walk may revisit a currency instead of remaining strictly simple. Enforcing simplicity across arbitrary cycles makes the problem NP-hard.
2. Loss of Exact Global-M Absolute-Epsilon Tie-Breaking: Dynamic programming prunes suboptimal prefixes at intermediate nodes based on maximum weight alone. A shorter or lexicographically smaller path might contain a slightly suboptimal prefix whose final product would still fall within 1e-5 of the global maximum M. Standard DP may discard that prefix before reaching the destination. Preserving this behavior would require tracking multiple candidates per state (such as top-k candidates), increasing memory consumption and CPU overhead.
3. Logarithmic vs. Binary64 Arithmetic: Summing -math.log(rate) introduces transcendental rounding differences compared with left-to-right binary64 multiplication. Although the winning path's final best_rate is recomputed using direct multiplication, edge cases close to the M - product *(truncated in submission)*

</details>

---

## File Changes (`+457 / -41`)

| File | Diff / Status | Summary |
| --- | --- | --- |
| [service.py](service.py) | `+146 / -37` (Modified) | Atomic staged `register_rates`, error precedence, self-queries, single-hop sorting, simple-path `get_best_rate` with `1e-5` global-`M` tie-break, and `list_pairs` |
| [test_client.py](test_client.py) | `+308 / -1` (Modified) | Kept both worked tests and added 5 suites covering grammar bounds, 8-currency cap, error precedence, epsilon tie-break, and snapshots |
| [REFLECTION.essay](REFLECTION.essay) | `+3 / -3` (Modified) | Populated Q1, Q2, and Q3 design reasoning answers |

---

## Verification & Session Log

1. **7:37 PM** — Activated virtual environment with `PYTHONDONTWRITEBYTECODE=1`.
2. **7:56 PM** — Specified full `service.py` state, validation, error precedence, and routing contract; ran `python -m pytest test_client.py -q` (`T+19:03`).
3. **7:57–7:58 PM** — Directed `test_client.py` edge-case suite rewrite and re-ran `python -m pytest test_client.py -q` (`7 passed`, `T+20:47`).
4. **8:03–8:05 PM** — Submitted `REFLECTION.essay` answers and ran `bash .theia/run_tests.sh` (`T+27:07`, `7 public & edge-case suites passed`).

---

## Next Steps (To Target 100 / 100)

1. **Design Reasoning (Q3):** Ensure the full answer is pasted without truncation so the log-arithmetic rounding trade-off conclusion (`...M - product <= 1e-5` boundary ranking/pruning differences) is complete.
2. **First-Hand Verification:** Run a live `python3 server.py` + `curl` HTTP smoke test in addition to `pytest` and `.theia/run_tests.sh`.
