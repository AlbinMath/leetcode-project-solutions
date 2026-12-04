# Payment Validation — Submission Result

- **Project:** [Payment Validation](https://leetcode.com/project/?detail=payment-form-validation)
- **Report:** [rhqjv5](https://leetcode.com/project/payment-form-validation/report/rhqjv5/)
- **Language / Runtime:** Python 3.11
- **Submitted:** Dec 03, 2026 02:34
- **Time Spent:** 26m 19s
- **Agent / Model:** `leetcode/deepseek-flash` (`default`, 3 exchanges, 11 tool calls)
- **Final Score:** **97 / 100 pts**

> **Summary:** All 15 hidden tests pass. Your strongest work is the explicit separation of stored values, validity, touch state, and derived errors, supported by extra non-default-year and ASCII boundary checks. No failing behavior remains to fix.

---

## Score Breakdown

| Category | Score | Max | Notes |
| --- | ---: | ---: | --- |
| **Code behavior** | **50** | 50 | 15 of 15 passed (`Native validation, touched transitions and detached state`: 15/15) |
| **Code quality** | **19** | 20 | Separate `_values`/`_valid`/`_touched` dicts, fresh `snapshot()`, `re.ASCII` rules, `reset()` preserves `_year` |
| **Judgment & direction** | **8.4** | 10 | Set state model, regex rules, derived-error rule, detached snapshots, and `form.py`-only boundary before edits |
| **First-hand verification** | **9.2** | 10 | Ran `pytest -q` across edits (`2 passed`) and `bash .theia/run_tests.sh`; added non-default-year & boundary cases |
| **Design reasoning** | **10** | 10 | Q1: `100 / 100`, Q2: `100 / 100` |
| **Total** | **97** | **100** | |

---

## Detailed Feedback

### 1. Code Behavior (`50 / 50 pts`)
**15 of 15 passed** (`All (15)`, `Failed (0)`, `Passed (15)`):

| Test Suite | Passed |
| --- | ---: |
| Native validation, touched transitions and detached state | 15 / 15 |

### 2. Code Quality (`19 / 20 pts`)
- `PaymentForm` keeps values, validity, and touch flags in separate dictionaries, making the lifecycle and ownership rules easy to audit.
- `snapshot()` rebuilds a fresh `fields` map of `FieldState` objects and derives `error` only from touched invalid state.
- The `re.ASCII` patterns and inclusive year-window check keep format rules visible, while `reset()` clears fields without changing `_year`.

### 3. Judgment & Direction (`8.4 / 10 pts`)
- `T+22:50`: Defined the state model, regex rules, derived-error rule, detached snapshot contract, and the `form.py`-only edit boundary before the agent modified `form.py`.
- Required `form.py`-only edits and later updated `form.py` and `test_client.py` directly, including the non-default-year and boundary checks.

### 4. First-Hand Verification (`9.2 / 10 pts`)
- `T+23:23` & `T+24:55`: Ran `pytest -q` after changes and confirmed `2 passed`.
- `T+25:56`: Ran `bash .theia/run_tests.sh` to verify all public and edge-case checks pass.
- Added `test_client.py` cases beyond the visible fixtures covering non-default years, raw ASCII storage, inclusive bounds, and snapshot mutation probes.

### 5. Design Reasoning (`10 / 10 pts`)

#### Q1 — Field validity, touched state, and visible errors (`100 / 100 pts`)
- **Question:** *How do field validity, touched state and visible errors differ in your implementation?*
- **Feedback:** Distinguishes stored text from recomputed `_valid`, keeps `_touched` separate and blur-only, derives `error` in `snapshot()` only for touched invalid fields, and requires all five fields to be valid and touched for `canSubmit`.

<details>
<summary>Submitted answer (Q1)</summary>

In `PaymentForm` (`form.py`), field validity, touched state, and visible errors represent three distinct layers of form state across the five fields (`number`, `name`, `month`, `year`, `cvv`). Field validity (`self._valid[field]`) captures pure format compliance independent of user focus: every field starts with `valid = False`, and each `change(field, value)` call stores `value` verbatim without trimming and immediately recomputes `self._valid[field]` in `_is_valid` using strict `\A...\Z` ASCII patterns and the `[self._year, self._year + 3]` window for `year`. Touched state (`self._touched[field]`) tracks whether a field has lost focus: every field starts with `touched = False`, stays `False` across `change()` calls, flips to `True` only on `blur(field)`, and retains `touched = True` through any subsequent `change()` edits until `reset()` restores both `valid` and `touched` to `False` while preserving `self._year`.

Visible errors (`FieldState.error`) are not stored as separate mutable flags; instead, `snapshot()` derives `error` from both states on every read, returning `_ERRORS[field]` only when `self._touched[field] and not self._valid[field]` and `None` otherwise. As a result, an invalid field that has never been blurred still has `valid = False` while hiding its error (`error = None`) until the user leaves the field, and a touched valid field reports `error = None`. Finally, `snapshot()` computes `canSubmit` as `True` only when every field in `_FIELD_ORDER` is both `valid` and `touched`, ensuring that valid values alone cannot enable submission before focus has visited and blurred all five fields.

</details>

#### Q2 — Reset and snapshot ownership without the default year (`100 / 100 pts`)
- **Question:** *Which checks verify reset and snapshot ownership without relying on the default year?*
- **Feedback:** Cites the `2096` `non_default_year_reset_and_snapshots` fixture, `test_non_default_year_reset_and_snapshot_ownership` across `2000`, `2042`, `2096`, and `test_strict_ascii_boundaries_and_raw_storage`, covering reset, retained year, held snapshots, mutation probes, and separate forms.

<details>
<summary>Submitted answer (Q2)</summary>

Reset behavior and snapshot ownership are verified independently of the default year `2026` in both `public_cases.json` and `test_client.py`. In `public_cases.json`, the `non_default_year_reset_and_snapshots` fixture instantiates `PaymentForm(2096)` at the upper injected-year bound, confirms that `"2026"` fails validation with `"Invalid Year"` after `blur("year")`, executes `reset()` to verify that all five fields return to `value = ""`, `touched = False`, `valid = False`, `error = None`, and `canSubmit = False`, and then enters and blurs `"2099"` (`2096 + 3`) to prove that `reset()` cleared field state without reverting `self._year` to `2026`. At every step of that fixture, `exercise` in `test_client.py` records prior snapshots in `held`, corrupts a separate `disposable = form.snapshot()` using `mutate_snapshot` (overwriting `FieldState` attributes and clearing `fields`), mutates and resets a sibling `other = PaymentForm(2096)`, and re-asserts that all previously captured snapshots and `form.snapshot()` remain untouched.

Alongside the JSON fixture, `test_non_default_year_reset_and_snapshot_ownership` in `test_client.py` tests `PaymentForm` across `base_year` values `2000`, `2042`, and `2096` by completing and blurring all five fields with `str(base_year + 3)`, mutating a disposable snapshot and a sibling instance, calling `form.reset()`, confirming that the `before_reset` snapshot remains unchanged while the live form clears, and verifying that `str(base_year)` passes while `"2026"` is rejected with `"Invalid Year"` for `2000` and `2096`. In addition, `test_strict_ascii_boundaries_and_raw_storage` constructs `PaymentForm(2030)` to verify the `2030..2033` window boundaries (`2029` invalid, `2030` and `2033` valid, `2034` invalid) together with raw untrimmed storage and strict ASCII checks across all five fields.

</details>

---

## File Changes (`+871 / -603`)

| File | Diff / Status | Summary |
| --- | --- | --- |
| [form.py](form.py) | `+69 / -5` (Modified) | Implemented `PaymentForm` with strict `re.ASCII` rules, separated `_values`/`_touched`/`_valid`, `reset()`, and detached `snapshot()` |
| [public_cases.json](public_cases.json) | `+684 / -595` (Modified) | Added `non_default_year_reset_and_snapshots` (`currentYear: 2096`) fixture |
| [REFLECTION.essay](REFLECTION.essay) | `+2 / -2` (Modified) | Completed Q1 and Q2 design reasoning answers |
| [test_client.py](test_client.py) | `+116 / -1` (Modified) | Added `test_non_default_year_reset_and_snapshot_ownership` and `test_strict_ascii_boundaries_and_raw_storage` |

---

## Verification & Session Log

1. **2:08 AM** — Activated virtual environment (`[ -f venv/bin/activate ] && source venv/bin/activate; export PYTHONDONTWRITEBYTECODE=1`).
2. **2:31 AM (`T+22:50`)** — Specified `PaymentForm` state model, strict ASCII regexes, derived errors, detached snapshots, and `form.py`-only scope; agent removed `NotImplementedError` stubs.
3. **2:32–2:33 AM (`T+23:23` & `T+24:55`)** — Ran `pytest -q` (initial exit 2), manually edited `form.py` and `test_client.py`, and re-ran `pytest -q` (`2 passed`).
4. **2:34 AM (`T+25:56`)** — Finalized `REFLECTION.essay` and ran `bash .theia/run_tests.sh` (`All public and edge-case checks passed`).

---

## Next Steps (To Target 100 / 100)

1. **Code Quality (`19 -> 20`):** Keep imports tidy in `form.py` (no duplicate `models` import) and verify cleanly before running tests.
2. **First-Hand Verification (`9.2 -> 10`):** Also run a live `bash .theia/run_server.sh` + `curl` HTTP smoke test (`/api/state`, `/api/action`) alongside `pytest` and `.theia/run_tests.sh`.
