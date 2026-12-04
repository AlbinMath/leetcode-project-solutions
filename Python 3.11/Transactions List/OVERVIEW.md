
# Transactions List

## Background

A transaction history view shows each transaction's location, amount, and date, and lets users switch between all transactions, credits, and debits. The UI and HTTP adapter are already provided.

## Task

Turn each transaction into a display item, keeping input order and copying display strings exactly.
Filter by all, credit, or debit, with exactly one filter active at a time. When a new transaction list arrives, replace the old one entirely and keep the current filter. Snapshots must be independent of inputs, of later operations, and of each other.

## What This Problem Tests

- **State management** and filtering
- **Data transformation** for display
- **Data isolation** and snapshots
- **Edge cases** such as empty lists

---

## Next step

This page is a short overview. The full problem statement — detailed requirements, which files to edit, and how to run the tests — is in [README.md](./README.md). Read it before you start.
