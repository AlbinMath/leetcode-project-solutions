# Split the Bill (tutorial)

---

## What you should know

A practice problem that walks you through a full Project run. Basic Python is enough.

---

## Scenario

A small app splits restaurant bills, with every amount in cents. `apply_tip` is not written yet, and `split_evenly` has a bug.

---

## Files

| File | Purpose |
| --- | --- |
| `split.py` | The two functions you work on |
| `test_split.py` | Public tests (read-only) |
| `REFLECTION.essay` | One question about your decision |

---

## Public API

```python
def apply_tip(subtotal_cents: int, percent: int) -> int: ...
def split_evenly(total_cents: int, people: int) -> list[int]: ...
```

---

## Requirements

### 1. `apply_tip` (to build)

- Return `subtotal_cents` plus a `percent`% tip.
- Round the tip half up to the nearest cent: a tip of 100.5 cents becomes 101.
- Inputs are non-negative integers; `percent` is 0–100.

### 2. `split_evenly` (to fix)

- Return one share per person (`people >= 1`, `total_cents >= 0`).
- Shares must add up to exactly `total_cents`. Today 1000 split 3 ways gives 999.
- No two shares may differ by more than one cent, and the same input must always give the same split.
- Who gets the leftover cents is your decision. Explain it in `REFLECTION.essay`.

---

## Implementation checklist

- [x] Both public tests pass when you click **Run**
- [x] `REFLECTION.essay` is answered
- [x] You click **Submit**

---

## Estimated completion time

15 minutes.

---

## Running locally

Click **Run** in the IDE to run the public tests.

---

## Example

```python
>>> apply_tip(1000, 15)
1150
>>> split_evenly(900, 3)
[300, 300, 300]
>>> sum(split_evenly(1000, 3))
1000
```
