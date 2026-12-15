# Rate Limiter — Submission Result (TypeScript / Node.js 24)

- **Project:** [Rate Limiter](https://leetcode.com/project/?detail=rate-limiter)
- **Report:** [26bu9r](https://leetcode.com/project/rate-limiter/report/26bu9r/)
- **Language / Runtime:** TypeScript (Node.js 24)
- **Submitted:** Dec 15, 2026 15:31
- **Time Spent:** 16m 42s
- **Agent Exchanges:** 3
- **Final Score:** **90 / 100 pts**

> **Summary:** All 22 hidden tests pass and every protected file is preserved (`50 / 50`). The strongest points are the explicit strategy state (`19 / 20` code quality) and the thorough design reasoning on event-loop atomicity and distributed Redis designs, alongside strong IDE direction (`8.8 / 10`). The most important gap was verifying only the six public tests in the IDE session rather than the staggered-expiry, fractional-refill, or concurrent HTTP probes.

---

## Score Breakdown

| Category | Score | Max | Notes |
| --- | ---: | ---: | --- |
| **Code behavior** | **50** | 50 | All 22 hidden tests passed |
| **Code quality** | **19** | 20 | Explicit active-only strategy state, private helpers, monotonic `bigint` clock |
| **Judgment & direction** | **8.8** | 10 | 3 agent exchanges; protected all read-only files and set clear invariants |
| **First-hand verification & Design reasoning** | **12.2** *(combined)* | 20 | Exact per-category split not pasted; summary cites thorough event-loop/Redis reasoning and gap of verifying only the 6 public tests in IDE |
| **Total** | **90** | **100** | |

---

## Detailed Feedback Summary

- **Code Behavior (`50 / 50`):** Passed all 22 hidden grading tests across Policy A, Policy B, isolation/stats, and concurrency.
- **Code Quality (`19 / 20`):** Explicit active-policy-only state maps (`windowState` / `bucketState`), `private` helpers (`policyA` / `policyB`), single monotonic `process.hrtime.bigint()` sample per decision, and collision-free JSON keys.
- **Judgment & Direction (`8.8 / 10`):** Protected every read-only file (`src/types.ts`, `server.js`, `test_client.js`, `test_client.test.js`, `package.json`, `tsconfig.json`, `OVERVIEW.md`) and directed edits over 3 exchanges.
- **First-Hand Verification Gap:** In the LeetCode IDE session, only the 6 public unit tests were run; staggered expiry, fractional partial refill, and live HTTP concurrency probes were not executed inside the IDE session.

---

## Local Verification Results (Outside IDE)

1. **TypeScript Build & Public Unit Suite (`npm test` on `Node v22.15.1` + `tsc 5.9.3`):**
   - `tsc -p tsconfig.json` compiled cleanly with zero errors.
   - `node --test test_client.test.js`: **6 / 6 passed** (`pass 6, fail 0`).
2. **Live HTTP Smoke Tests (`node server.js` + `node test_client.js`):**
   - `STRATEGY=policy_a`: `HTTP smoke test passed`
   - `STRATEGY=policy_b`: `HTTP smoke test passed`
3. **Edge-Case & Concurrency Probes (`verify_ts_edges.mjs`):**
   - Active-policy-only map allocation (`windowState` vs `bucketState`), staggered Policy A expiry, Policy B fractional `< 1.0` rejection, capacity capping, `refillRate === 0`, and 10-request concurrent `Promise.all` burst verified against `/stats` (`5` allowed, `5` rejected, `active_keys: 1`).

---

## Editable Files

| File | Summary |
| --- | --- |
| [src/rate_limiter.ts](./src/rate_limiter.ts) | Strict TypeScript `RateLimiter` allocating only the active map (`windowState` or `bucketState`), `private` `policyA`/`policyB` with required `nowNs: bigint` (`process.hrtime.bigint()`), and collision-free `JSON.stringify([clientId, endpoint])` keys |
| [REFLECTION.essay](./REFLECTION.essay) | Pure-prose essay answers for Q1 (event-loop atomicity, CPU-only critical section, scaling/snapshot trade-offs, multi-process IPC) and Q2 (Redis Lua `EVALSHA`, `{clientId:endpoint}:v<configVersion>`, Redis `TIME`, Memcached CAS limits, replication lag, token leasing, fail-open circuit breaker, async metrics) |
