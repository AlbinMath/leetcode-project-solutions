# Rate Limiter — Submission Result (Java 21)

- **Project:** [Rate Limiter](https://leetcode.com/project/?detail=rate-limiter)
- **Report:** [2muyb3](https://leetcode.com/project/rate-limiter/report/2muyb3/)
- **Language / Runtime:** Java 21
- **Submitted:** Dec 12, 2026 02:05
- **Time Spent:** 34m 58s
- **Agent / Model:** `leetcode/gpt-6-luna` (`default`, 3 exchanges, 10 tool calls)
- **Final Score:** **96 / 100 pts**

> **Summary:** All 22 tests pass, and `RateLimiter` keeps each decision and its stats update atomic under one lock while isolating state by a structured key. The strongest work is the implementation itself, including the fractional token handling and the added 32-thread concurrency tests. The main remaining gap is first-hand verification of the live `TestClient` HTTP smoke run against both strategies in the IDE session.

---

## Score Breakdown

| Category | Score | Max | Notes |
| --- | ---: | ---: | --- |
| **Code behavior** | **50** | 50 | 22 of 22 passed (`0` failed) |
| **Code quality** | **19** | 20 | Clear, auditable single-lock design keyed by `Key(clientId, endpoint)` |
| **Judgment & direction** | **9.5** | 10 | User-led scope, file boundaries, exact test list, and compiler diagnosis |
| **First-hand verification** | **8.8** | 10 | Re-ran `mvn test` / `run_tests.sh` after fixes; live `TestClient` not shown in session |
| **Design reasoning** | **9** | 10 | Q1: `85 / 100`, Q2: `94 / 100` |
| **Total** | **96** | **100** | |

---

## Detailed Feedback

### 1. Code Behavior (`50 / 50 pts`)
**22 of 22 passed** (`All (22)`, `Failed (0)`, `Passed (22)`):

| Test Suite | Passed |
| --- | ---: |
| Isolation And Stats Tests | 7 / 7 |
| Concurrency Tests | 3 / 3 |
| Policy A Tests | 6 / 6 |
| Policy B Tests | 6 / 6 |

### 2. Code Quality (`19 / 20 pts`)
- **Strengths:**
  - Per-policy state is keyed by the structured `Key(clientId, endpoint)` record, and one critical section (`synchronized (lock)`) owns both the decision and its counter update.
  - Policy A computes `resetAfterMs` from the oldest active timestamp (`System.nanoTime()`), while Policy B preserves fractional tokens, caps refill at `capacity`, and returns non-negative waits.
  - `stats()` reads the active policy state and both aggregate counters under the same lock so the returned `Stats` snapshot matches tracked keys and decisions.

### 3. Judgment & Direction (`9.5 / 10 pts`)
- Set the editable file boundary and full test specification upfront at `T+00:00`, keeping `RateLimiter.java`, `Server.java`, `Decision.java`, `Stats.java`, `PublicContractTest.java`, and `pom.xml` protected.
- Diagnosed compilation failures at `T+02:49` (`RateLimiter.java`) and `T+03:51` (`RateLimiterTest.java`) by line and drove the repair sequence directly without accepting an agent rewrite.

### 4. First-Hand Verification (`8.8 / 10 pts`)
- Observed the initial build failure at `T+00:11`, re-ran `mvn -B -q -ntp -o test` / `bash .theia/run_tests.sh` after each fix at `T+03:02` and `T+04:37`, and verified 32-thread concurrent bursts, Policy B capacity cap, and zero-refill behavior.
- **Gap:** The IDE session log did not include running the live `TestClient.java` HTTP smoke check against `Server` for both `STRATEGY=policy_a` and `STRATEGY=policy_b`.

### 5. Design Reasoning (`9 / 10 pts`)

#### Q1 — `85 / 100 pts`
- **Question:** *Rate-limit checks and statistics reads can interleave. Explain what in your implementation makes each decision and its counter updates atomic, so that every (client, endpoint) state and the aggregate statistics stay consistent; what this approach costs as traffic grows and how you would reduce that cost; and what would change if several server processes on the same machine enforced the same limits.*
- **Feedback:** Covers the single-monitor read-modify-write, `stats()` under the same lock, monotonic `System.nanoTime()`, coarse-lock contention cost, per-key / striped-lock improvement, and multi-process shared state alternatives.
- **Missing / Next Time:** A shared time source across processes and noting the loss of a single-instant `stats()` snapshot when counters move off the lock (`LongAdder`).

#### Q2 — `94 / 100 pts`
- **Question:** *Explain how this architectural design would need to evolve for a multi-instance, horizontally scaled deployment (e.g., migrating from in-memory state to a distributed cache like Redis or Memcached).*
- **Feedback:** Gives atomic Redis Lua designs for both policies (`ZSET` for Policy A, `Hash` for Policy B), `{clientId:endpoint}` hash tags, `PEXPIRE` TTL handling, Redis `TIME`, Memcached CAS limitations, local token leasing, and fail-open/circuit-breaker handling.
- **Missing / Next Time:** Include a policy or config version in the key so changed limits are not applied to stale cached state.

---

## File Changes (`+228 / -40`)

| File | Diff | Summary |
| --- | --- | --- |
| [src/main/java/ratelimiter/RateLimiter.java](./src/main/java/ratelimiter/RateLimiter.java) | `+78 / -35` | Thread-safe Sliding Window (`policy_a`) & Token Bucket (`policy_b`) with `System.nanoTime()` and typed per-policy maps |
| [src/test/java/ratelimiter/RateLimiterTest.java](./src/test/java/ratelimiter/RateLimiterTest.java) | `+148 / -3` | Added strategy validation, expiry recovery, partial/capped/zero refill, and 32-thread concurrency tests |
| [REFLECTION.essay](./REFLECTION.essay) | `+2 / -2` | Essay responses for Q1 (locking, scaling, IPC) and Q2 (Redis Lua scripts, Memcached CAS, resilience) |

---

## Verification & Session Log

1. **1:59 AM** — Directed `RateLimiterTest.java` coverage requirements (`null`/invalid strategy, initial stats, Policy A expiry, Policy B partial/capped/zero refill, 32-thread concurrency) while keeping `RateLimiter.java` and fixed files untouched.
2. **1:59 AM** — Ran `bash .theia/run_tests.sh` (exit `1`: `RateLimiter.java:[62,5] illegal start of expression`).
3. **2:02 AM** — Fixed `RateLimiter.java` structure and re-ran `mvn -B -q -ntp -o test` (exit `1`: `RateLimiterTest.java` brace error starting at line 21).
4. **2:03–2:04 AM** — Fixed `RateLimiterTest.java` and ran `bash .theia/run_tests.sh` (all 22 grading tests passed on submission).
