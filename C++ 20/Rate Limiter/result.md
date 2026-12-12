# Rate Limiter — Submission Result (C++ 20)

- **Project:** [Rate Limiter](https://leetcode.com/project/?detail=rate-limiter)
- **Report:** [2newxv](https://leetcode.com/project/rate-limiter/report/2newxv/)
- **Language / Runtime:** C++20
- **Submitted:** Dec 12, 2026 16:31
- **Time Spent:** 20m 53s
- **Agent / Model:** `default` (0 exchanges, 0 tool calls)
- **Final Score:** **85 / 100 pts**

> **Summary:** All 22 unit, concurrency, and isolation tests pass with zero functional failures (`50 / 50`), and design reasoning earned full marks (`100 / 100` on both Q1 and Q2). Deductions came from completing all edits manually in the editor without directing the in-IDE assistant (`0 / 10`) and running only the supplied public test suite without live `test_client.cpp` HTTP smoke verification (`6 / 10`).

---

## Score Breakdown

| Category | Score | Max | Notes |
| --- | ---: | ---: | --- |
| **Code behavior** | **50** | 50 | 22 of 22 passed (`0` failed) |
| **Code quality** | **19** | 20 | Clean per-policy maps, single `Clock::now()` sample, strict unit naming |
| **Judgment & direction** | **0** | 10 | Manual editor edits only (`0` exchanges with the in-IDE assistant) |
| **First-hand verification** | **6** | 10 | Ran `bash .theia/run_tests.sh`; no live `server` + `test_client` smoke run |
| **Design reasoning** | **10** | 10 | Q1: `100 / 100`, Q2: `100 / 100` |
| **Total** | **85** | **100** | |

---

## Detailed Feedback

### 1. Code Behavior (`50 / 50 pts`)
**22 of 22 passed** (`All (22)`, `Failed (0)`, `Passed (22)`):

| Test Suite | Passed |
| --- | ---: |
| Policy A | 6 / 6 |
| Policy B | 6 / 6 |
| Isolation and statistics | 7 / 7 |
| Concurrency | 3 / 3 |

### 2. Code Quality (`19 / 20 pts`)
- **Strengths:**
  - Clean structure, strongly typed per-policy maps (`window_state_` and `bucket_state_`), and clear control flow.
  - A single `Clock::now()` (`std::chrono::steady_clock`) sample is passed through each check, and both policies maintain strict read-modify-write atomicity alongside accurate stats inside one critical section (`std::lock_guard<std::mutex>`).
  - Variable naming across `policy_a_limit` and `policy_b_limit` makes explicit distinctions between nanoseconds, milliseconds, seconds, and token quantities.

### 3. Judgment & Direction (`0 / 10 pts`)
- **Gap:** The session log contained `0` exchanges with the in-IDE assistant; all edits were applied manually in the editor and only automated test runs were executed.

### 4. First-Hand Verification (`6 / 10 pts`)
- Ran `bash .theia/run_tests.sh` at `T+00:00` (compile failure from interleaved edit) and re-ran at `T+01:25` confirming all public test cases passed.
- **Gap:** Did not run additional checks such as executing `test_client.cpp` against the running HTTP `server` binary or testing edge cases beyond the public suite.

### 5. Design Reasoning (`10 / 10 pts`)

#### Q1 — `100 / 100 pts`
- **Question:** *Rate-limit checks and statistics reads can interleave. Explain what in your implementation makes each decision and its counter updates atomic, so that every (client, endpoint) state and the aggregate statistics stay consistent; what this approach costs as traffic grows and how you would reduce that cost; and what would change if several server processes on the same machine enforced the same limits.*
- **Feedback:** Thoroughly explained the full read-modify-write critical section under `mutex_`, `Clock::now()` sampling, coarse-lock serialization cost, lock-striping + `std::atomic` snapshot trade-offs, and cross-process shared-memory / daemon + shared monotonic clock requirements.

#### Q2 — `100 / 100 pts`
- **Question:** *Explain how this architectural design would need to evolve for a multi-instance, horizontally scaled deployment (e.g., migrating from in-memory state to a distributed cache like Redis or Memcached).*
- **Feedback:** Detailed an atomic Redis Lua (`EVALSHA`) architecture using `{client_id:endpoint}:v<config_version>` cluster hash tags, sorted sets (`ZSET`) for Policy A, hashes for Policy B, Redis `TIME` authority, Memcached CAS limitations, primary-replica replication lag considerations, and production safeguards like local token leasing and circuit breakers.

---

## File Changes (`+105 / -15`)

| File | Diff | Summary |
| --- | --- | --- |
| [include/rate_limiter.hpp](./include/rate_limiter.hpp) | `+103 / -13` | Thread-safe Sliding Window (`policy_a`) & Token Bucket (`policy_b`) with `steady_clock` and typed per-policy maps |
| [REFLECTION.essay](./REFLECTION.essay) | `+2 / -2` | Essay responses for Q1 (`100/100`) and Q2 (`100/100`) |

---

## Verification & Session Log

1. **4:29 PM** — Ran `bash .theia/run_tests.sh` (exit `2`: compile error from interleaved starter lines in `include/rate_limiter.hpp`).
2. **4:30 PM** — Replaced `include/rate_limiter.hpp` cleanly and re-ran `bash .theia/run_tests.sh` (all build targets compiled and all 22 grading tests passed on submission).
