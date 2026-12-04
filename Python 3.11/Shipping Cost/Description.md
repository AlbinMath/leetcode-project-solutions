# Shipping Cost

- **Source:** [LeetCode – Shipping Cost](https://leetcode.com/project/?detail=shipping-cost)
- **Language:** Python 3.11
- **Difficulty:** Medium
- **Time Limit:** 60 min
- **AI Agent:** Allowed

## Background

A shipping service quotes orders from the destination country and product tariffs. Tariffs combine per-unit tiers and fixed-fee brackets.

## Task

Parse and validate batches of tariff rules.

Each country and product needs a gap-free, non-overlapping tier schedule that starts at unit 1 and ends unbounded. Register each batch atomically, replacing only the schedules it touches. To quote an order, merge repeated products, then fill tiers from the first unit and add up the fees of every tier reached. Errors follow a fixed precedence, and totals are checked against an upper bound using exact arithmetic.

## What This Problem Tests

- Tiered pricing and business rules
- Interval validation for tier schedules
- Parsing and error precedence
- Atomic updates and rollback
- Integer overflow checks

## Topics

- Parsing
- Transactions
- Integer Overflow
- Interval Validation
