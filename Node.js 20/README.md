# Node.js 20 — LeetCode Project Solutions

[← Back to Root Repository](../README.md) · [Python 3.11 Track (14 Projects)](../Python%203.11/README.md) · [Java 21 Track (1 Project)](../Java%2021/README.md) · [C++ 20 Track (1 Project)](../C++%2020/README.md) · [Go Track (1 Project)](../Go/README.md)

This directory contains **Node.js** (JavaScript) LeetCode Project solutions.

---

## Track Summary

- **Projects:** `1` *(implemented; unit checks and live HTTP smoke tests passed locally on `Node v22.15.1`)*
- **Target Runtime:** Node.js (`engines` in `package.json`: `>=24 <25`, ESM `"type": "module"`)

---

## Projects Index

| # | Project | Focus Areas | Implementation Files | Tests | Status | Docs |
| ---: | --- | --- | --- | --- | --- | --- |
| 1 | [Rate Limiter](./Rate%20Limiter) | Sliding Window & Token Bucket LLM API gateway rate limiter, event-loop atomicity | `rate_limiter.js`, `server.js` | `test_client.test.js`, `test_client.js` | Implemented *(local checks passed)* | [README](./Rate%20Limiter/README.md) · [Reflection](./Rate%20Limiter/REFLECTION.essay) · [Description](./Rate%20Limiter/Description.md) |

---

## Standard Project Structure

Each project added to this folder follows the same self-contained layout used in the [Python 3.11](../Python%203.11/README.md) track:

- `Description.md` / `OVERVIEW.md` — Problem summary and tested concepts
- `README.md` — Full specification, run instructions, and API contracts
- `REFLECTION.essay` — Design reasoning and post-implementation reflection
- `result.md` — Submission score breakdown and grader notes
- `package.json` — Scripts and dependencies
- Source & test files

---

## Running Locally

Start the HTTP server with one strategy:

```bash
cd "Rate Limiter"
STRATEGY=policy_a node server.js
# Or select Policy B:
STRATEGY=policy_b node server.js
```

In a second terminal, run the smoke/integration test:

```bash
node test_client.js
# or
npm test
```
