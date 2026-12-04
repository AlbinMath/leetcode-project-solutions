
# ParcelPolicy: repair a JSON parser and return engine

## Background

ParcelPolicy evaluates one return request per input line. Parser defects and policy boundary mistakes currently produce inconsistent results.

## Task

Fix the parser so it accepts only a flat JSON subset: strict string escapes, 64-bit integers without overflow, and no duplicate keys. Validate the six required request fields, compute the risk score at the stated thresholds, and apply rejection rules in a fixed order. An invalid line must yield an error result without affecting later lines.

## What This Problem Tests

- **Parsing** and grammar enforcement
- **Input validation** and type checking
- **Boundary conditions** and integer overflow
- **Business rule** evaluation order
- **Error handling** and isolation

---

## Next step

This page is a short overview. The full problem statement — detailed requirements, which files to edit, and how to run the tests — is in [README.md](./README.md). Read it before you start.
