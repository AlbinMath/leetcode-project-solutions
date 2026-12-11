# Java 21 — LeetCode Project Solutions

[← Back to Root Repository](../README.md) · [Python 3.11 Track (14 Projects)](../Python%203.11/README.md)

This directory contains **Java 21** LeetCode Project solutions.

---

## Track Summary

- **Completed Projects:** `1 / 1`
- **Behavior Test Pass Rate:** `100%` (`50 / 50` behavior score)
- **Score:** **96 / 100** (`22 / 22` tests passed)
- **Target Runtime:** Java 21 LTS (Maven + JUnit 5)

---

## Projects Index

| # | Project | Focus Areas | Implementation Files | Tests | Score | Docs & Reports |
| ---: | --- | --- | --- | --- | ---: | --- |
| 1 | [Rate Limiter](./Rate%20Limiter) | Sliding Window & Token Bucket LLM API gateway rate limiter, concurrency | `RateLimiter.java`, `Server.java`, `Decision.java`, `Stats.java` | `PublicContractTest.java`, `RateLimiterTest.java`, `TestClient.java` | **96 / 100** *(22/22)* | [README](./Rate%20Limiter/README.md) · [Result](./Rate%20Limiter/result.md) · [Reflection](./Rate%20Limiter/REFLECTION.essay) · [Description](./Rate%20Limiter/Description.md) |

---

## Standard Project Structure

Each project added to this folder follows the same self-contained layout used in the [Python 3.11](../Python%203.11/README.md) track:

- `Description.md` / `OVERVIEW.md` — Problem summary and tested concepts
- `README.md` — Full specification, build instructions, and API contracts
- `REFLECTION.essay` — Design reasoning and post-implementation reflection
- `result.md` — Submission score breakdown and grader notes
- `pom.xml` — Maven build and JUnit 5 dependency configuration
- `src/main/java/` & `src/test/java/` — Implementation and test suites

---

## Running Locally

```bash
cd "Rate Limiter"
mvn test
```

Optional HTTP smoke test (`Server` on port `8080` + `TestClient.java`):

```bash
mvn -q compile
STRATEGY=policy_a java -cp target/classes ratelimiter.Server
# In a second terminal:
java TestClient.java
```
