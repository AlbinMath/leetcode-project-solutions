# Aggregate Transactions

- **Source:** [LeetCode – Aggregate Transactions](https://leetcode.com/project/?detail=receivable-allocation)
- **Language:** Python 3.11
- **Difficulty:** Medium
- **Time Limit:** 60 min
- **AI Agent:** Allowed

## Background

A card payout can combine transactions from several customers, and a merchant can assign part of a payout to contracts. The data types and CSV input/output are already provided.

## Task

Group transactions by merchant, card type, and payout date, and sum their amounts. Then allocate each receivable to contracts in input order. A fixed contract requests an exact amount; a percentage contract requests a share of the original amount, rounded down. Each contract receives at most what remains. Output a row for every contract that receives funds, plus a merchant remainder row for every receivable, even when the remainder is zero.

## What This Problem Tests

- Data aggregation by composite keys
- Allocation rules in sequence
- Exact integer arithmetic and rounding
- Edge cases such as zero remainders

## Topics

- Data Aggregation
- Business Rules
- Integer Arithmetic
- Boundary Conditions
