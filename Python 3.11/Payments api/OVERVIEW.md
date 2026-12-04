
# Payments API

## Background

A small account service records payments and reports each account's balance. The HTTP server and database schema are already provided.

## Task

Implement three database operations: create an account, look up an account with its balance, and record a payment.
An account’s balance is the sum of its payment amounts, including both positive and negative amounts. Recording a payment for a missing account changes nothing and consumes no ID. All data, including ID sequences, must survive closing and reopening the database, and separate databases share no state.

## What This Problem Tests

- **SQL** queries and aggregation
- **Data persistence** across restarts
- **CRUD** operations
- **Missing-resource handling**

---

## Next step

This page is a short overview. The full problem statement — detailed requirements, which files to edit, and how to run the tests — is in [README.md](./README.md). Read it before you start.
