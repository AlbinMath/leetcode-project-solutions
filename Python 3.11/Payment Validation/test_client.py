from collections.abc import Mapping
from collections.abc import Sequence
import dataclasses
import json
from pathlib import Path
from form import PaymentForm


def plain(value):
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        return {
            field.name: plain(getattr(value, field.name))
            for field in dataclasses.fields(value)
        }
    if isinstance(value, Mapping):
        return {key: plain(item) for key, item in value.items()}
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray)):
        return [plain(item) for item in value]
    return value


def replacement(expected):
    if isinstance(expected, bool):
        return not expected
    if isinstance(expected, int):
        return expected - 1 if expected > 1 else expected + 1
    if isinstance(expected, str):
        return expected + "#"
    if isinstance(expected, dict):
        return {} if expected else {"_mutation_probe_": None}
    if isinstance(expected, list):
        return [] if expected else [None]
    return "changed output"


def mutate_snapshot(value, expected):
    if dataclasses.is_dataclass(value):
        for field in dataclasses.fields(value):
            if field.name not in expected:
                continue
            mutate_snapshot(getattr(value, field.name), expected[field.name])
            try:
                setattr(value, field.name, replacement(expected[field.name]))
            except Exception:
                pass
    elif isinstance(value, Mapping):
        for key, item in list(value.items()):
            if key not in expected:
                continue
            mutate_snapshot(item, expected[key])
            try:
                value[key] = replacement(expected[key])
            except Exception:
                pass
        try:
            value.clear()
        except Exception:
            pass
        try:
            value["_mutation_probe_"] = None
        except Exception:
            pass
    elif isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray)):
        for index, item in enumerate(list(value)):
            if index >= len(expected):
                break
            mutate_snapshot(item, expected[index])
            try:
                value[index] = replacement(expected[index])
            except Exception:
                pass
        try:
            value.clear()
        except Exception:
            pass
        try:
            value.append(None)
        except Exception:
            pass


def same(actual, expected):
    if isinstance(expected, dict):
        assert isinstance(actual, dict) and actual.keys() == expected.keys()
        for key in expected:
            same(actual[key], expected[key])
    else:
        assert type(actual) is type(expected) and actual == expected, (actual, expected)


def exercise(fixture):
    form = PaymentForm(fixture["currentYear"])
    held = []

    def check(expected):
        result = form.snapshot()
        same(plain(result), expected)
        for old, wanted in held:
            same(plain(old), wanted)
        held.append((result, expected))
        disposable = form.snapshot()
        mutate_snapshot(disposable, expected)
        for previous, wanted_previous in held:
            same(plain(previous), wanted_previous)
        same(plain(form.snapshot()), expected)
        other = PaymentForm(fixture["currentYear"])
        other.change("number", "9999999999999999")
        other.blur("name")
        other.reset()
        same(plain(form.snapshot()), expected)

    check(fixture["initial"])
    for step in fixture["steps"]:
        if step["method"] == "change":
            form.change(step["field"], step["value"])
        elif step["method"] == "blur":
            form.blur(step["field"])
        else:
            form.reset()
        check(step["expected"])


def test_non_default_year_reset_and_snapshot_ownership():
    """Verify reset preserves non-default years and snapshots remain detached."""
    for base_year in (2000, 2042, 2096):
        form = PaymentForm(base_year)
        other = PaymentForm(base_year)

        # Fill all 5 fields cleanly for the injected year, blur them, and capture snapshot.
        form.change("number", "0000111122223333")
        form.change("name", "Alice")
        form.change("month", "01")
        form.change("year", str(base_year + 3))
        form.change("cvv", "007")
        for field in ("number", "name", "month", "year", "cvv"):
            form.blur(field)

        before_reset = form.snapshot()
        before_reset_plain = plain(before_reset)
        assert before_reset_plain["canSubmit"] is True
        assert before_reset_plain["fields"]["year"]["value"] == str(base_year + 3)

        # Mutate a separate disposable snapshot and mutate the sibling form.
        disposable = form.snapshot()
        mutate_snapshot(disposable, before_reset_plain)
        other.change("year", str(base_year))
        other.blur("year")
        other.reset()
        same(plain(before_reset), before_reset_plain)
        same(plain(form.snapshot()), before_reset_plain)

        # Reset clears all fields and touched flags while keeping the injected base_year.
        form.reset()
        after_reset = form.snapshot()
        after_reset_plain = plain(after_reset)
        assert after_reset_plain["canSubmit"] is False
        for field in ("number", "name", "month", "year", "cvv"):
            assert after_reset_plain["fields"][field] == {
                "value": "",
                "touched": False,
                "valid": False,
                "error": None,
            }
        # Previously captured snapshot remains unchanged after reset.
        same(plain(before_reset), before_reset_plain)

        # Confirm base_year..base_year+3 window still applies after reset (and 2026 fails for 2000/2096).
        form.change("year", str(base_year))
        form.blur("year")
        assert form.snapshot().fields["year"].valid is True
        assert form.snapshot().fields["year"].error is None

        if base_year != 2026:
            form.change("year", "2026")
            snap_2026 = form.snapshot()
            assert snap_2026.fields["year"].touched is True
            assert snap_2026.fields["year"].valid is False
            assert snap_2026.fields["year"].error == "Invalid Year"


def test_strict_ascii_boundaries_and_raw_storage():
    """Verify untrimmed storage, touched-after-blur persistence, and strict ASCII rules."""
    form = PaymentForm(2030)

    # Change stores raw untrimmed input and keeps touched=False until blur.
    form.change("name", " JoDoe ")
    snap = form.snapshot()
    assert snap.fields["name"].value == " JoDoe "
    assert snap.fields["name"].touched is False
    assert snap.fields["name"].valid is False
    assert snap.fields["name"].error is None

    # Blur reveals exact error; subsequent invalid/valid changes keep touched=True.
    form.blur("name")
    assert form.snapshot().fields["name"].error == "Invalid Card Name"
    form.change("name", "JoDoe")
    assert form.snapshot().fields["name"].touched is True
    assert form.snapshot().fields["name"].valid is True
    assert form.snapshot().fields["name"].error is None
    form.change("name", "José")
    assert form.snapshot().fields["name"].touched is True
    assert form.snapshot().fields["name"].valid is False
    assert form.snapshot().fields["name"].error == "Invalid Card Name"

    cases = [
        ("number", "1234567890123456", True, None),
        ("number", "123456789012345", False, "Invalid Card Number"),
        ("number", "1234567890123456\n", False, "Invalid Card Number"),
        ("number", "١234567890123456", False, "Invalid Card Number"),
        ("month", "01", True, None),
        ("month", "12", True, None),
        ("month", "00", False, "Invalid Month"),
        ("month", "13", False, "Invalid Month"),
        ("month", "4", False, "Invalid Month"),
        ("year", "2029", False, "Invalid Year"),
        ("year", "2030", True, None),
        ("year", "2033", True, None),
        ("year", "2034", False, "Invalid Year"),
        ("year", "+2030", False, "Invalid Year"),
        ("cvv", "007", True, None),
        ("cvv", "7", False, "Invalid CVV"),
        ("cvv", "0007", False, "Invalid CVV"),
    ]
    for field, value, expected_valid, expected_error in cases:
        form.blur(field)
        form.change(field, value)
        state = form.snapshot().fields[field]
        assert state.value == value
        assert state.touched is True
        assert state.valid is expected_valid
        assert state.error == expected_error


if __name__ == "__main__":
    cases_path = Path(__file__).resolve().parent / "public_cases.json"
    for fixture in json.loads(cases_path.read_text(encoding="utf-8")):
        exercise(fixture)
        print(fixture["description"])
    test_non_default_year_reset_and_snapshot_ownership()
    test_strict_ascii_boundaries_and_raw_storage()
    print("All public and edge-case checks passed")
