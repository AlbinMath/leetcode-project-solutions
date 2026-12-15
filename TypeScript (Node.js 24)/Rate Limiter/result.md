# Rate Limiter — Submission Result (TypeScript / Node.js 24)

- **Project:** [Rate Limiter](https://leetcode.com/project/?detail=rate-limiter)
- **Language / Runtime:** TypeScript (`5.9.3`) / Node.js 24 (`engines`: `>=24 <25`; verified locally on `Node v22.15.1`)
- **Status:** **Pending LeetCode submission report** *(local implementation & verification complete)*

> **Note:** A LeetCode submission report URL/score breakdown has not been provided yet. The sections below record the verified local build, unit tests, HTTP smoke runs, and edge-case probes; paste the LeetCode report link and scores to populate the official grading breakdown.

---

## Score Breakdown

| Category | Score | Max | Notes |
| --- | ---: | ---: | --- |
| **Code behavior** | *Pending* | 50 | Local public suite: `6 / 6` passed |
| **Code quality** | *Pending* | 20 | Active-policy-only map allocation, private helpers, monotonic `bigint` clock |
| **Judgment & direction** | *Pending* | 10 | Awaiting LeetCode IDE session report |
| **First-hand verification** | *Pending* | 10 | Local `npm test`, `policy_a`/`policy_b` HTTP smoke, and edge probes passed |
| **Design reasoning** | *Pending* | 10 | `REFLECTION.essay` completed in pure prose for Q1 and Q2 |
| **Total** | *Pending* | **100** | |

---

## Local Verification Results

1. **TypeScript Build & Public Unit Suite (`npm test`):**
   - `tsc -p tsconfig.json` compiled cleanly with zero errors.
   - `node --test test_client.test.js`: **6 / 6 passed** (`pass 6, fail 0`).
2. **Live HTTP Smoke Tests (`node server.js` + `node test_client.js`):**
   - `STRATEGY=policy_a`: `HTTP smoke test passed`
   - `STRATEGY=policy_b`: `HTTP smoke test passed`
3. **Edge-Case & Concurrency Probes (`verify_ts_edges.mjs`):**
   - Active-policy-only map allocation (`windowState` vs `bucketState`).
   - Staggered Policy A window expiration (`limit = 2, windowMs = 120`: oldest expires while second remains live).
   - Policy B fractional budget `< 1.0` rejected, capacity capping at `capacity`, and `refillRate === 0`.
   - 10-request concurrent `Promise.all` burst against `POST /v1/chat` verified with `GET /stats` (`total_allowed: 5`, `total_rejected: 5`, `active_keys: 1`).

---

## Editable Files Updated

| File | Summary |
| --- | --- |
| [src/rate_limiter.ts](./src/rate_limiter.ts) | Strict TypeScript `RateLimiter` allocating only the active map (`windowState` or `bucketState`), `private` `policyA`/`policyB` with required `nowNs: bigint` (`process.hrtime.bigint()`), and collision-free `JSON.stringify([clientId, endpoint])` keys |
| [REFLECTION.essay](./REFLECTION.essay) | Pure-prose essay answers for Q1 (event-loop atomicity, CPU-only critical section, scaling/snapshot trade-offs, multi-process IPC) and Q2 (Redis Lua `EVALSHA`, `{clientId:endpoint}:v<configVersion>`, Redis `TIME`, Memcached CAS limits, replication lag, token leasing, fail-open circuit breaker, async metrics) |
