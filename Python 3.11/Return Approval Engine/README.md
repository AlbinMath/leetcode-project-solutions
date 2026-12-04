
# ParcelPolicy: repair a JSON parser and return engine

## What you should know

Mode: Debugging.

Use Python 3.11 with its standard library.

---

## Scenario

ParcelPolicy reads one return request per line, but parser defects and policy-boundary mistakes produce inconsistent results. Repair the Python parser and policy modules without replacing the supplied driver.

---

## Files

Edit `json_parser.py`, `policy.py` and `REFLECTION.essay`. Keep the public names, signatures and supplied fixed files unchanged. You may add helper modules and your own regression tests.

---

## Public API

```text
parse(text: str) -> dict[str, int | bool | str]
evaluate(request: dict[str, int | bool | str]) -> Decision
# models.Decision is a frozen dataclass with these fields:
eligible: bool
reason: str
risk: int
```

---

## Requirements

### 1. Supported JSON subset

- The supported JSON subset is one flat object with ASCII string keys and values of signed-64-bit integer, boolean or ASCII string.
- Outside strings, allow space, tab, CR and LF as whitespace.
- Inside strings, allow unescaped ASCII characters 32..126 except double quote and backslash, and the escapes `\"`, `\\`, `\/`, `\b`, `\f`, `\n`, `\r`, `\t`.
- Escaped controls are allowed in decoded strings.
- Reject `\u`, raw controls, non-ASCII bytes, arrays, nested objects, `null`, decimals and exponent notation.
- This is deliberately a subset, not a general JSON implementation.

### 2. Syntax and parser errors

- Objects may be empty; syntax requires quoted keys, colons and comma-separated entries, with no trailing comma.
- Reject duplicate decoded keys, truncated input and any trailing non-whitespace.
- Numbers match `-?(0|[1-9][0-9]*)` and fit the signed 64-bit range; reject leading plus/zeros and overflow, accept -0 and both signed limits.
- Booleans remain booleans, distinct from integers.
- Parser errors raise `ValueError("invalid_json")`.

### 3. Request validation

- The policy requires exactly six fields: rating (integer 1..5), `value_cents`, `account_age_days`, `days_since_purchase` (nonnegative signed 64-bit integers), opened and `final_sale` (booleans).
- Missing/extra fields, wrong types or invalid ranges raise `ValueError("invalid_request")`.
- Validate all six fields before policy decisions.

### 4. Risk calculation

- Risk is `(5-rating)*10` plus value points (0 below 10000 cents; 15 from 10000 through 49999; 30 at/above 50000) plus age points (25 below 30 days; 10 from 30 through 179; 0 at/above 180).
- Return the calculated risk even for ineligible requests.

### 5. Rejection order

- Apply rejection rules in order: `final_sale` -> reason `"final_sale"`; `days_since_purchase > 30` -> `"window_expired"`; opened and `value_cents >= 10000` -> `"opened_high_value"`; `risk >= 60` -> `"high_risk"`.
- Otherwise `eligible=true`, `reason="eligible"`.
- All rejections have `eligible=false`.
- Day 30 is inside the return window.

### 6. Input and output

- The fixed executable reads one complete request per physical input line and writes one JSON object per line: `{eligible, reason, risk}` or `{error: "invalid_json" | "invalid_request"}`.
- Blank input lines are `invalid_json`; empty `stdin` yields no results.
- An invalid line must not prevent later lines.
- No diagnostic text belongs on `stdout`.
- `parse` itself accepts CR/LF whitespace inside its string argument; the command-line driver does not join physical lines.
- Run with Python 3.11 and only the standard library.

---

## Implementation checklist

Each task is required.

1. Parse the supported object grammar and reject duplicate decoded keys.
2. Parse signed integers without accepting invalid syntax or overflow.
3. Validate all request fields and their types.
4. Calculate risk points using the stated thresholds.
5. Apply eligibility rules in order and keep errors isolated to the affected input line.

---

## Estimated completion time

75 minutes, including investigation, implementation, regression testing and the reflection answers.

---

## Running locally

Click **Run** in the IDE to run the public tests.

Some tests will fail against the starter code. After making changes, check the test results as well as whether the process starts. The visible tests cover part of the contract; your implementation must satisfy all the rules above. Tests have time limits and use temporary state.

After completing the code, fill in each question’s `answer` field in `REFLECTION.essay`. The questions ask you to explain your approach and discuss possible future changes. You do not need to implement the proposed extensions.

---

## Example

First line: input. Second line: output.

```json
{"rating":5,"value_cents":0,"account_age_days":180,"days_since_purchase":30,"opened":false,"final_sale":false}
{"eligible":true,"reason":"eligible","risk":0}
```

Run the line-oriented driver with `venv/bin/python -B cli.py`.
Python integers must still fit the signed 64-bit contract. A boolean is not an integer field: `True` must not be accepted as a rating or amount. The evaluator must validate its input even when called directly without the parser.
