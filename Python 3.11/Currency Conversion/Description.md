# Currency Conversion

- **Source:** [LeetCode – Currency Conversion](https://leetcode.com/project/?detail=currency-conversion)
- **Language:** Python 3.11
- **Difficulty:** Easy
- **Time Limit:** 60 min
- **AI Agent:** Allowed

## Background

A payments service receives directed exchange-rate quotes. Customers need the direct rate, every route through at most one intermediate currency, or the best multi-hop route.

## Task

Parse and validate batches of rate quotes, and register each batch atomically: one invalid record rejects the whole batch. Answer three queries: the direct rate, rates for all routes with at most one intermediate currency, sorted ascending, and the best rate over all simple paths. Within a small tolerance of the maximum, the best route prefers fewer hops, then the alphabetically smallest path. Errors follow a fixed precedence, and results are detached snapshots.

## What This Problem Tests

- Graph algorithms and simple-path search
- Floating-point precision and tolerance
- Parsing and input validation
- Atomic updates and rollback
- Deterministic tie-breaking and error precedence

## Topics

- Graph Algorithms
- Floating-Point Arithmetic
- Parsing
- Input Validation
- Transactions
- Data Isolation
