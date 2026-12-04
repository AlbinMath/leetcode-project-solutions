
# Payment Form Validation

---

## What you should know

Mode: Completion.

Suggested Time: Up to 45 minutes

This version uses Python 3.11.

Complete the native field-validation component behind the supplied payment form. This exercise uses simplified field rules and does not process payments.

---

## Scenario

A payment form needs a component that validates its five fields: card number, name, month, year, and CVV. The page and HTTP transport are already provided.

---

## Files

Public tests are editable; supplied models, `server.py`, `web/`, dependency declarations and IDE scripts are read-only. Grading calls native methods directly.

---

## Public API

Implement `form.py`. Construct with `PaymentForm(currentYear)` where `currentYear` is an injected integer from 2000 through 2096. Operations: `change(field, value), blur(field), reset(), snapshot()`. The supplied models are `models.py`. Calls are sequential; field names are always one of `number`, `name`, `month`, `year`, `cvv`, and values are strings.

---

## Requirements

All fields start empty and untouched. Change stores the supplied string exactly, without trimming, and recomputes validity. Change does not mark a field touched. Blur marks that field touched; further changes keep its touched flag. Reset clears every value and touched flag while keeping the injected year.

Snapshot returns `fields`, a map from each of the five field names to `value`, `touched`, `valid`, `error`, plus `canSubmit`. An untouched field has null error even when invalid. A touched invalid field has its exact message below; a touched valid field has null error. `canSubmit` is true only when all five fields are valid and touched. Earlier snapshots remain unchanged after later operations; separate forms and returned data must not share mutable state. Immutable results and detached mutable results are accepted.

| Field | Valid value | Error |
| --- | --- | --- |
| number | Exactly 16 ASCII digits | Invalid Card Number |
| name | One or more ASCII A–Z or a–z letters, with no spaces | Invalid Card Name |
| month | Exactly two ASCII digits, 01 through 12 | Invalid Month |
| year | Exactly four ASCII digits, currentYear through currentYear+3 inclusive | Invalid Year |
| cvv | Exactly three ASCII digits | Invalid CVV |

Reject whitespace, newlines, signs and Unicode digits or letters outside those ranges. Preserve leading zeros. Month and year are independent; no current-month rule applies. Luhn checks, payment processing, persistence and synchronization are outside the task.

---

## Implementation checklist

Store each field's value exactly as entered and recheck its validity on every change. A field is marked touched when it loses focus, and its error message appears only after it has been touched.
Each field follows a strict format rule; the year must fall within a window based on an injected current year. Submission is allowed only when all five fields are valid and touched. Reset clears every field, and every snapshot is independent.

---

## Running locally

Click **Run** in the IDE to run the public tests.

Answer the two short design and verification questions in `REFLECTION.essay`. You may add your own public tests.

### Optional: run the server yourself

**Run** does not need this. Run from the selected, flattened runtime workspace:

```bash
bash .theia/run_server.sh
```

Open port 8000 (`PORT` overrides it). The fixed demo uses injected year 2026 and the supplied data-test-id names. Incomplete methods may show an error until implemented. `GET /api/state` returns the snapshot; `POST /api/action` accepts `{"action":"change","field":"name","value":"JoDoe"}`, `{"action":"blur","field":"name"}` or `{"action":"reset"}`. Malformed actions return 400 without changing state.

---

## Example

Inside a program importing the supplied API:

```
from form import PaymentForm
form = PaymentForm(2026)
form.change("name", "Jo Doe")
form.blur("name")
print(form.snapshot())
```

The snapshot has this JSON representation:

```json
{
  "fields": {
    "number": {
      "value": "",
      "touched": false,
      "valid": false,
      "error": null
    },
    "name": {
      "value": "Jo Doe",
      "touched": true,
      "valid": false,
      "error": "Invalid Card Name"
    },
    "month": {
      "value": "",
      "touched": false,
      "valid": false,
      "error": null
    },
    "year": {
      "value": "",
      "touched": false,
      "valid": false,
      "error": null
    },
    "cvv": {
      "value": "",
      "touched": false,
      "valid": false,
      "error": null
    }
  },
  "canSubmit": false
}
```

After reset, every field again has empty value, touched=false, valid=false and error=null; canSubmit remains false. With year 2026, filling number `1234567890123456`, name `JoDoe`, month `04`, year `2028`, cvv `007` and blurring all five fields makes canSubmit true. Editing cvv to `7` disables submission immediately.
