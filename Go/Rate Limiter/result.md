# Rate Limiter — Submission Result (Go)

- **Project:** [Rate Limiter](https://leetcode.com/project/?detail=rate-limiter)
- **Report:** [2v4k72](https://leetcode.com/project/rate-limiter/report/2v4k72/)
- **Language / Runtime:** Go
- **Submitted:** Dec 12, 2026 23:01
- **Time Spent:** 35m 41s
- **Agent / Model:** `leetcode/gpt-6-luna` (`default`, 3 exchanges, 5 tool calls)
- **Final Score:** **93 / 100 pts**

> **Summary:** All 22 tests pass, including both policies, isolation, stats, and concurrency (`50 / 50`). `Check` samples one monotonic time under `limiter.mutex`, keeps each decision and counter update atomic, and separates Policy A and Policy B cleanly (`19.2 / 20` code quality, `9.5 / 10` design reasoning). Deductions came from confirming only Policy B's invariant directly in the review (`5.5 / 10`) and initially testing `PORT=8081` while `cmd/test-client` defaulted to `8080` before rerunning (`8.5 / 10`).

---

## Score Breakdown

| Category | Score | Max | Notes |
| --- | ---: | ---: | --- |
| **Code behavior** | **50** | 50 | 22 of 22 passed (`0` failed) |
| **Code quality** | **19.2** | 20 | Clear `limiterKey`, typed `windowState`/`bucketState`, monotonic `time.Now()` under one lock |
| **Judgment & direction** | **5.5** | 10 | Set fixed-file boundaries & 4 review targets; verified Policy B invariant directly |
| **First-hand verification** | **8.5** | 10 | Ran `go test -race`, `cmd/test-client` for both policies, and `run_tests.sh` |
| **Design reasoning** | **9.5** | 10 | Q1: `90 / 100`, Q2: `100 / 100` |
| **Total** | **93** | **100** | |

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

### 2. Code Quality (`19.2 / 20 pts`)
- **Strengths:**
  - `Check` samples `time.Now()` once under `limiter.mutex` and delegates to `policyA` or `policyB`, while `Stats` acquires the same lock so counters and active keys stay consistent.
  - `limiterKey` plus separate `windowState` and `bucketState` maps make per-pair state explicit, and Policy A slice compaction (`copy`) and Policy B token clamping are easy to audit.

### 3. Judgment & Direction (`5.5 / 10 pts`)
- Set review boundaries prohibiting edits to `types.go`, `go.mod`, `rate_limiter_test.go`, `cmd/server/main.go`, and `cmd/test-client/main.go`, and specified 4 review targets plus race and smoke checks at `T+01:05`.
- **Gap:** Supplied direct code diagnosis only for Policy B (`T+16:56`), leaving the other three invariants verified by the assistant rather than user diagnosis.

### 4. First-Hand Verification (`8.5 / 10 pts`)
- Ran `go test -race -count=1 .` (`T+01:19`, `1.028s`), exercised `cmd/test-client` against both policies (`T+17:11`), and re-ran `bash .theia/run_tests.sh` (`T+17:17`).
- **Gap:** Initially treated a `cmd/test-client` run defaulting to port `8080` as a Policy B pass while the Policy B server was started on `8081`, before catching and rerunning against Policy B.

### 5. Design Reasoning (`9.5 / 10 pts`)

#### Q1 — `90 / 100 pts`
- **Question:** *Rate-limit checks and statistics reads can interleave. Explain what in your implementation makes each decision and its counter updates atomic, so that every (client, endpoint) state and the aggregate statistics stay consistent; what this approach costs as traffic grows and how you would reduce that cost; and what would change if several server processes on the same machine enforced the same limits.*
- **Feedback:** Explains the single `sync.Mutex` covering `Check` and `Stats`, monotonic `time.Now()`, contention cost, sharding and atomic counters (with point-in-time snapshot trade-off), and multi-process shared state.
- **Missing / Next Time:** Explicitly note that the critical section performs only short CPU-only work with no waiting or I/O inside it.

#### Q2 — `100 / 100 pts`
- **Question:** *Explain how this architectural design would need to evolve for a multi-instance, horizontally scaled deployment (e.g., migrating from in-memory state to a distributed cache like Redis or Memcached).*
- **Feedback:** Gives concrete Redis Lua atomicity per policy (`ZSET` / `Hash`), `{clientID:endpoint}:v<config_version>` key and config-version design, `PEXPIRE` TTL, Redis `TIME`, Memcached CAS limitations, replication lag and failure handling, and local token leasing trade-offs.

---

## File Changes (`+130 / -13`)

| File | Diff | Summary |
| --- | --- | --- |
| [rate_limiter.go](./rate_limiter.go) | `+128 / -11` | Thread-safe Sliding Window (`policyA`) & Token Bucket (`policyB`) with monotonic `time.Now()` and typed per-policy maps |
| [REFLECTION.essay](./REFLECTION.essay) | `+2 / -2` | Essay responses for Q1 (`90/100`) and Q2 (`100/100`) |

---

## Verification & Session Log

1. **10:43 PM** — Ran `bash .theia/run_tests.sh` (`ok example.com/rate-limiter 0.009s`).
2. **10:44 PM** — Directed review of monotonic clock sampling, Policy A compaction, Policy B fractional tokens, and `sync.Mutex` atomicity; ran `go test -race -count=1 .` (`1.028s`).
3. **10:57–11:00 PM** — Verified `cmd/test-client` live HTTP smoke checks (`HTTP smoke test passed`), corrected port/policy check for Policy B, and re-ran `bash .theia/run_tests.sh`.
