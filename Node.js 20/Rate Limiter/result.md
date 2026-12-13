# Rate Limiter — Submission Result (Node.js)

- **Project:** [Rate Limiter](https://leetcode.com/project/?detail=rate-limiter)
- **Report:** [2ixdut](https://leetcode.com/project/rate-limiter/report/2ixdut/)
- **Language / Runtime:** Node.js 24 (`Node.js 20` track folder)
- **Submitted:** Dec 14, 2026 03:15
- **Time Spent:** 14m 57s
- **Agent / Model:** `leetcode/gpt-6-luna` (`default`, 1 exchange, 5 tool calls)
- **Final Score:** **82 / 100 pts**

> **Summary:** All 22 authoritative tests pass (`50 / 50`), and design reasoning earned full marks (`100 / 100` on both Q1 and Q2). Strongest points are the monotonic `process.hrtime.bigint()` sampling, collision-free JSON keys, capped fractional refill, and single-event-loop / distributed Redis explanations. Main gaps were leaving the IDE session with only `"check it"` (`2 / 10`) and a single `.theia/run_tests.sh` run (`2 / 10`).

---

## Score Breakdown

| Category | Score | Max | Notes |
| --- | ---: | ---: | --- |
| **Code behavior** | **50** | 50 | 22 of 22 passed (`0` failed) |
| **Code quality** | **17.6** | 20 | Clear `Ns` units & typed maps; inactive map allocated & public `policyA`/`policyB` methods |
| **Judgment & direction** | **2** | 10 | Single `"check it"` prompt without specifying rules or reviewing findings |
| **First-hand verification** | **2** | 10 | Single `.theia/run_tests.sh` run; no live `server.js` + `test_client.js` smoke probe |
| **Design reasoning** | **10** | 10 | Q1: `100 / 100`, Q2: `100 / 100` |
| **Total** | **82** | **100** | |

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

### 2. Code Quality (`17.6 / 20 pts`)
- **Strengths:** Small, auditable `rate_limiter.js`: one critical section per `check`, one `process.hrtime.bigint()` time sample, collision-free `JSON.stringify([clientId, endpoint])` keys, and per-policy state maps with explicit `Ns` unit suffixes.
- **Minor gaps (`-2.4 pts`):** Both `windowState` and `bucketState` are allocated in the constructor even though only one is used for the active strategy, and `policyA`/`policyB` are public instance methods with a defaulted `nowNs` parameter, allowing direct calls to bypass `check`'s counters.

### 3. Judgment & Direction (`2 / 10 pts`)
- **Gap:** The logged IDE session contained only `"check it"` with no explicit rule checks, decisions, or follow-up replies.

### 4. First-Hand Verification (`2 / 10 pts`)
- Ran `.theia/run_tests.sh` once at `T+00:22`.
- **Gap:** Did not run additional checks in the IDE session such as live `server.js` + `test_client.js` smoke tests or probing staggered expiry, fractional budgets, or concurrent HTTP bursts.

### 5. Design Reasoning (`10 / 10 pts`)

#### Q1 — `100 / 100 pts`
- **Question:** *Rate-limit checks and statistics reads can interleave. Explain what in your implementation makes each decision and its counter updates atomic, so that every (client, endpoint) state and the aggregate statistics stay consistent; what this approach costs as traffic grows and how you would reduce that cost; and what would change if several server processes on the same machine enforced the same limits.*
- **Feedback:** Names the run-to-completion guarantee of a synchronous `check`, lists everything covered in the critical section including counters, gives event-loop lag and heap-growth costs with ring-buffer, TTL, and `node:cluster` remedies, notes the `Atomics` snapshot trade-off, and covers co-located processes needing a shared owner and shared monotonic time source.

#### Q2 — `100 / 100 pts`
- **Question:** *Explain how this architectural design would need to evolve for a multi-instance, horizontally scaled deployment (e.g., migrating from in-memory state to a distributed cache like Redis or Memcached).*
- **Feedback:** Gives atomic Redis Lua (`EVALSHA`) per policy with a `ZSET` for Policy A and a `Hash` for Policy B, keys with a config version and cluster hash tags (`{clientId:endpoint}:v<configVersion>`), Redis `TIME` as the authoritative clock, replication lag and failover over-admission, Memcached CAS limitations, local token leasing, and timeout/fail-open circuit breaker policy.

---

## File Changes (`+99 / -11`)

| File | Diff | Summary |
| --- | --- | --- |
| [rate_limiter.js](./rate_limiter.js) | `+97 / -9` | Synchronous Sliding Window (`policyA`) & Token Bucket (`policyB`) with `process.hrtime.bigint()` and collision-free JSON keys |
| [REFLECTION.essay](./REFLECTION.essay) | `+2 / -2` | Essay responses for Q1 (`100/100`) and Q2 (`100/100`) |

---

## Verification & Session Log

1. **3:14 AM** — Sent `"check it"` in the IDE session; assistant reviewed `README.md`, `OVERVIEW.md`, and `rate_limiter.js` and listed 7 areas to verify.
2. **3:14 AM** — Ran `bash .theia/run_tests.sh` (`22 / 22` grading tests passed on submission).
