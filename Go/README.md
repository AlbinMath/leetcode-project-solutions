# Go — LeetCode Project Solutions

[← Back to Root Repository](../README.md) · [Python 3.11 Track (14 Projects)](../Python%203.11/README.md) · [Java 21 Track (1 Project)](../Java%2021/README.md) · [C++ 20 Track (1 Project)](../C++%2020/README.md)

This directory contains **Go** LeetCode Project solutions.

---

## Track Summary

- **Completed Projects:** `1 / 1`
- **Behavior Test Pass Rate:** `100%` (`50 / 50` behavior score)
- **Score:** **93 / 100** (`22 / 22` tests passed)
- **Target Runtime:** Go 1.22+ (`go test ./...`)

---

## Projects Index

| # | Project | Focus Areas | Implementation Files | Tests | Score | Docs & Reports |
| ---: | --- | --- | --- | --- | ---: | --- |
| 1 | [Rate Limiter](./Rate%20Limiter) | Sliding Window & Token Bucket LLM API gateway rate limiter, concurrency | `rate_limiter.go`, `types.go`, `cmd/server/main.go` | `rate_limiter_test.go`, `cmd/test-client/main.go` | **93 / 100** *(22/22)* | [README](./Rate%20Limiter/README.md) · [Result](./Rate%20Limiter/result.md) · [Reflection](./Rate%20Limiter/REFLECTION.essay) · [Description](./Rate%20Limiter/Description.md) |

---

## Standard Project Structure

Each project added to this folder follows the same self-contained layout used in the [Python 3.11](../Python%203.11/README.md) track:

- `Description.md` / `OVERVIEW.md` — Problem summary and tested concepts
- `README.md` — Full specification, run instructions, and API contracts
- `REFLECTION.essay` — Design reasoning and post-implementation reflection
- `result.md` — Submission score breakdown and grader notes
- `go.mod` — Module definition and dependencies
- Source & `*_test.go` files

---

## Running Locally

```bash
cd "Rate Limiter"
go test -v -race -buildvcs=false ./...
```

Optional HTTP smoke test (`cmd/server` on port `8080` + `cmd/test-client`):

```bash
STRATEGY=policy_a go run -buildvcs=false ./cmd/server
# In a second terminal:
go run -buildvcs=false ./cmd/test-client
```
