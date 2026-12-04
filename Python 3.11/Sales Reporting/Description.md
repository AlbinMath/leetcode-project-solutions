# Sales Reporting

- **Source:** [LeetCode – Sales Reporting](https://leetcode.com/project/?detail=sales-reporting)
- **Language:** Python 3.11
- **Difficulty:** Medium
- **Time Limit:** 60 min
- **AI Agent:** Allowed

## Background

A sales database records purchases by registered customers, and one customer may appear in many sales. The business needs a report for a date range, with optional filters.

## Task

Validate the request's date range, top-k size, and optional status, region, and item filters. Use parameterized queries to compute the number of distinct active customers, total quantity, and total spend, plus top-k rankings by customer quantity, customer spend, and item quantity, with deterministic tie-breaking. Filtering, grouping, sorting, and limiting must run in the database, and the total number of returned rows is capped.

## What This Problem Tests

- SQL aggregation and grouping
- Top-k queries with tie-breaking
- Parameterized queries and injection safety
- Input validation for dates and filters
- Query efficiency under a row budget

## Topics

- Parameterized Queries
- SQL
- Database
- Data Aggregation
- Input Validation
