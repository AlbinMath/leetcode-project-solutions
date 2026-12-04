
# Sales Reporting

## Background

A sales database records purchases by registered customers, and one customer may appear in many sales. The business needs a report for a date range, with optional filters.

## Task

Validate the request's date range, top-k size, and optional status, region, and item filters. Use parameterized queries to compute the number of distinct active customers, total quantity, and total spend, plus top-k rankings by customer quantity, customer spend, and item quantity, with deterministic tie-breaking.
Filtering, grouping, sorting, and limiting must run in the database, and the total number of returned rows is capped.

## What This Problem Tests

- **SQL aggregation** and grouping
- **Top-k queries** with tie-breaking
- **Parameterized queries** and injection safety
- **Input validation** for dates and filters
- **Query efficiency** under a row budget

---

## Next step

This page is a short overview. The full problem statement — detailed requirements, which files to edit, and how to run the tests — is in [README.md](./README.md). Read it before you start.
