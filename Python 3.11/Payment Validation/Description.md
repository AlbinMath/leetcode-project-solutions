# Payment Validation

- **Source:** [LeetCode – Payment Validation](https://leetcode.com/project/?detail=payment-form-validation)
- **Language:** Python 3.11
- **Difficulty:** Medium
- **Time Limit:** 60 min
- **AI Agent:** Allowed

## Background

A payment form needs a component that validates its five fields: card number, name, month, year, and CVV. The page and HTTP transport are already provided.

## Task

Store each field's value exactly as entered and recheck its validity on every change. A field is marked touched when it loses focus, and its error message appears only after it has been touched. Each field follows a strict format rule; the year must fall within a window based on an injected current year. Submission is allowed only when all five fields are valid and touched. Reset clears every field, and every snapshot is independent.

## What This Problem Tests

- Input validation with strict format rules
- Form state management and touched tracking
- Boundary conditions for dates and lengths
- Data isolation and snapshots

## Topics

- Input Validation
- State Management
- Boundary Conditions
- Form Handling
