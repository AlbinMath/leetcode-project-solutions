# C++ 20 — LeetCode Project Solutions

[← Back to Root Repository](../README.md) · [Python 3.11 Track (14 Projects)](../Python%203.11/README.md) · [Java 21 Track (1 Project)](../Java%2021/README.md)

This directory contains **C++ 20** LeetCode Project solutions.

---

## Track Summary

- **Completed Projects:** `1 / 1`
- **Behavior Test Pass Rate:** `100%` (`50 / 50` behavior score)
- **Score:** **85 / 100** (`22 / 22` tests passed)
- **Target Standard:** C++20 (`-std=c++20`, CMake + CTest)

---

## Projects Index

| # | Project | Focus Areas | Implementation Files | Tests | Score | Docs & Reports |
| ---: | --- | --- | --- | --- | ---: | --- |
| 1 | [Rate Limiter](./Rate%20Limiter) | Sliding Window & Token Bucket LLM API gateway rate limiter, concurrency | `include/rate_limiter.hpp`, `include/types.hpp`, `include/http.hpp`, `server.cpp` | `tests/test_client.cpp`, `test_client.cpp` | **85 / 100** *(22/22)* | [README](./Rate%20Limiter/README.md) · [Result](./Rate%20Limiter/result.md) · [Reflection](./Rate%20Limiter/REFLECTION.essay) · [Description](./Rate%20Limiter/Description.md) |

---

## Standard Project Structure

Each project added to this folder follows the same self-contained layout used in the [Python 3.11](../Python%203.11/README.md) track:

- `Description.md` / `OVERVIEW.md` — Problem summary and tested concepts
- `README.md` — Full specification, build instructions, and API contracts
- `REFLECTION.essay` — Design reasoning and post-implementation reflection
- `result.md` — Submission score breakdown and grader notes
- `CMakeLists.txt` — C++20 build and CTest configuration
- `include/`, `server.cpp`, `tests/` — Implementation, HTTP server, and test suites

---

## Running Locally (Linux / POSIX)

```bash
cd "Rate Limiter"
cmake -S . -B build
cmake --build build --parallel 2
ctest --test-dir build --output-on-failure
```

Optional HTTP smoke test (`server` on port `8080` + `test_client`):

```bash
STRATEGY=policy_a ./build/server
# In a second terminal:
./build/test_client
```
