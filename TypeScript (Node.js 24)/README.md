# TypeScript (Node.js 24) — LeetCode Project Solutions

[← Back to Root Repository](../README.md) · [Python 3.11 Track (14 Projects)](../Python%203.11/README.md) · [Java 21 Track (1 Project)](../Java%2021/README.md) · [C++ 20 Track (1 Project)](../C++%2020/README.md) · [Go Track (1 Project)](../Go/README.md) · [Node.js 20 Track (1 Project)](../Node.js%2020/README.md)

This directory contains **TypeScript (Node.js 24)** LeetCode Project solutions.

---

## Track Summary

- **Completed Projects:** `1 / 1`
- **Behavior Test Pass Rate:** `100%` (`50 / 50` behavior score)
- **Score:** **90 / 100** (`22 / 22` grading tests passed)
- **Target Runtime:** Node.js 24 + TypeScript (`engines` in `package.json`: `>=24 <25`, ESM `"type": "module"`)

---

## Projects Index

| # | Project | Focus Areas | Implementation Files | Tests | Score | Docs & Reports |
| ---: | --- | --- | --- | --- | ---: | --- |
| 1 | [Rate Limiter](./Rate%20Limiter) | Sliding Window & Token Bucket LLM API gateway rate limiter, typed active-only state | `src/rate_limiter.ts`, `src/types.ts`, `server.js` | `test_client.test.js`, `test_client.js` | **90 / 100** *(22/22)* | [README](./Rate%20Limiter/README.md) · [Result](./Rate%20Limiter/result.md) · [Reflection](./Rate%20Limiter/REFLECTION.essay) · [Description](./Rate%20Limiter/Description.md) |

---

## Standard Project Structure

Each project added to this folder follows the same self-contained layout used in the [Python 3.11](../Python%203.11/README.md) track:

- `Description.md` / `OVERVIEW.md` — Problem summary and tested concepts
- `README.md` — Full specification, build/test instructions, and API contracts
- `REFLECTION.essay` — Design reasoning and post-implementation reflection
- `result.md` — Submission score breakdown and grader notes
- `package.json` & `tsconfig.json` — TypeScript configuration and dependencies
- `src/` & test files

---

## Running Locally

```bash
cd "Rate Limiter"
npm ci
npm test
```

Optional HTTP smoke test (`server.js` on port `8080` + `test_client.js`):

```bash
STRATEGY=policy_a npm start
# Or select Policy B:
STRATEGY=policy_b npm start

# In a second terminal:
node test_client.js
```
