# Event Recommendation System (SeatScout) — Submission Result

- **Project:** [Event Recommendation System](https://leetcode.com/project/?detail=event-campaigns)
- **Report:** [ooiv87](https://leetcode.com/project/event-campaigns/report/ooiv87/)
- **Language / Runtime:** Python 3.11
- **Submitted:** Dec 01, 2026 19:20
- **Time Spent:** 55m 57s
- **Agent / Model:** 5 exchanges
- **Final Score:** **97 / 100 pts**

> **Summary:** All 11 hidden tests and 16 local tests passed (`50 / 50 pts`), backed by strong code quality (`19.6 / 20 pts`), exact behavior specifications (`9.2 / 10 pts`), and repeated `unittest` verification (`9.6 / 10 pts`). Design reasoning (`8.7 / 10 pts`) had minor gaps in Q2 and Q3 that were subsequently addressed in `REFLECTION.essay`.

---

## Score Breakdown

| Category | Score | Max | Notes |
| --- | ---: | ---: | --- |
| **Code behavior** | **50** | 50 | 11 / 11 hidden tests passed |
| **Code quality** | **19.6** | 20 | Clean, stateless rules and clear recommender pipeline |
| **Judgment & direction** | **9.2** | 10 | Exact behavior specifications and regression test direction |
| **First-hand verification** | **9.6** | 10 | Repeated full-suite and targeted `unittest` runs |
| **Design reasoning** | **8.7** | 10 | Q1: `100 / 100`, Q2: `78 / 100`, Q3: `80 / 100` |
| **Total** | **97** | **100** | |

---

## Detailed Feedback

### 1. Code Behavior (`50 / 50 pts`)
**11 of 11 passed** (`0` failed):

| Test Suite | Passed |
| --- | ---: |
| Location rules | 3 / 3 |
| Time rules | 2 / 2 |
| Price rule | 2 / 2 |
| Composing and reusing rules | 2 / 2 |
| Tiers, limits and the last resort | 2 / 2 |

### 2. Code Quality (`19.6 / 20 pts`)
- Stateless `WithinMiles`, `_origin` precedence (`location` > known `home_city` > `None`), and `InMetroArea` (home city + direct bidirectional adjacency).
- Exact UTC weekend window `[Saturday 00:00, Monday 00:00)` in `ThisWeekend` and closed `[now, now + days * 24h]` in `WithinDays`.
- In-stock strict `< cents` filtering (`quantity > 0 and price_cents < cents`) in `PriceUnder`.
- Short-circuiting, order-independent `AllOf`/`AnyOf` combinators supporting arbitrary nesting and custom `Rule` objects.
- `Recommender.recommend` pipeline: eligibility filtering, `(starts_at, id)` sorting, `limit` applied via `islice` **after** tier matching, and unconditional fallback for every customer.

### 3. Judgment & Direction (`9.2 / 10 pts`)
- Provided exact behavior specifications and targeted regression test direction across 5 agent exchanges.

### 4. First-Hand Verification (`9.6 / 10 pts`)
- Ran repeated full-suite runs and targeted `unittest` checks covering all 16 local tests in `test_client.py`.

### 5. Design Reasoning (`8.7 / 10 pts`)

#### Q1 — `100 / 100 pts`
- **Feedback:** Covered the `Rule.matches(event, context)` protocol, data-only `Campaign` tiers, combinators, experimental rule insertion, and stateless reuse guarantees.

#### Q2 — `78 / 100 pts` *(Updated post-review in `REFLECTION.essay`)*
- **Missing / Added Post-Review:**
  1. **Deterministic assignment** via consistent hash-based bucketing (`hash(customer.id + experiment_id)`).
  2. **Structured attribution logging** of `campaign`, `variant`, and `serving_tier` on every impression/click/conversion.
  3. **Pre-set decision rules** defined prior to launch (sample size, runtime window, primary lift threshold, and automated guardrail rollback triggers).

#### Q3 — `80 / 100 pts` *(Updated post-review in `REFLECTION.essay`)*
- **Missing / Added Post-Review:**
  1. Removed conflicting popularity re-ranking of the final fallback so the last resort strictly preserves the `(starts_at, id)` ordering contract.
  2. Added **narrow-to-broad tier ordering** so campaigns step down from strict rules to broad signal-independent tiers before reaching the raw `(starts_at, id)` last resort.
  3. Preserved structured fallback telemetry (`campaign.name`, `matched_tier_index`, `customer_signal_state`, `eligible_count`).

---

## File Changes

| File | Diff / Status | Summary |
| --- | --- | --- |
| [campaigns.py](campaigns.py) | Verified (`0` post-review edits needed) | Stateless rules, combinators, and `Recommender.recommend` pipeline |
| [test_client.py](test_client.py) | Verified (`16 / 16` local tests) | Local regression suite covering rules, tiers, limits, and fallback |
| [REFLECTION.essay](REFLECTION.essay) | Updated post-review | Kept Q1 (`100/100`); updated Q2 and Q3 to address grader feedback |

---

## Verification & Session Log

- All 11 hidden grading tests and all 16 local tests in [test_client.py](test_client.py) passed via repeated full-suite and targeted `unittest` runs.

---

## Next Steps (To Target 100 / 100)

1. **Design Reasoning:** Ensure experimental rollout answers include deterministic bucketing, attribution logging, and pre-set rollback thresholds upfront, and keep fallback designs aligned with the `(starts_at, id)` contract.
