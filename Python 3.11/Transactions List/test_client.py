from collections.abc import Mapping
from collections.abc import Sequence
import dataclasses
import json
from pathlib import Path
from transactions import TransactionsList
from models import Location
from models import Transaction


def records(values):
    return [
        Transaction(
            t["id"], t["date"], t["txnType"], t["amount"], Location(**t["location"])
        )
        for t in values
    ]


def tamper(values):
    if values:
        values[0].location.address = "changed outside"
        values[0].amount = "changed outside"
        values.clear()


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
        return (
            ("debit" if expected != "debit" else "all")
            if expected in {"all", "credit", "debit"}
            else expected + "#"
        )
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


def shape(value):
    if isinstance(value, dict):
        return f"keys {list(value)}"
    if isinstance(value, list):
        return f"list of length {len(value)}"
    return repr(value)


def same(actual, expected):
    if isinstance(expected, dict):
        assert isinstance(actual, dict) and actual.keys() == expected.keys(), (
            f"expected {shape(expected)}, got {shape(actual)}"
        )
        for key in expected:
            same(actual[key], expected[key])
    elif isinstance(expected, list):
        assert isinstance(actual, list) and len(actual) == len(expected), (
            f"expected {shape(expected)}, got {shape(actual)}"
        )
        for left, right in zip(actual, expected):
            same(left, right)
    else:
        assert type(actual) is type(expected) and actual == expected, (actual, expected)


def exercise(fixture):
    values = records(fixture["transactions"])
    original_values = plain(values)
    view = TransactionsList(values)
    same(plain(values), original_values)
    tamper(values)
    held = []

    def check(expected):
        result = view.snapshot()
        same(plain(result), expected)
        for old, wanted in held:
            same(plain(old), wanted)
        held.append((result, expected))
        disposable = view.snapshot()
        mutate_snapshot(disposable, expected)
        for previous, wanted_previous in held:
            same(plain(previous), wanted_previous)
        same(plain(view.snapshot()), expected)
        other = TransactionsList(records(fixture["transactions"]))
        other.selectFilter("credit")
        other.replaceTransactions([])
        same(plain(view.snapshot()), expected)

    check(fixture["initial"])
    for step in fixture["steps"]:
        if step["method"] == "filter":
            view.selectFilter(step["filter"])
        else:
            values = records(step["transactions"])
            original_values = plain(values)
            view.replaceTransactions(values)
            same(plain(values), original_values)
            tamper(values)
        check(step["expected"])


def test_nested_input_and_snapshot_isolation():
    """Verify nested input mutations, empty initial lists, and historical snapshots."""
    empty_view = TransactionsList([])
    empty_snap = empty_view.snapshot()
    assert empty_snap.activeFilter == "all"
    assert empty_snap.items == []
    assert [(f.filter, f.active) for f in empty_snap.filters] == [
        ("all", True),
        ("credit", False),
        ("debit", False),
    ]

    loc1 = Location(10, " 100 Alpha Ave ", "Austin", 78701)
    loc2 = Location(20, "200 Beta Blvd", "Boston", 2108)
    txn1 = Transaction(1, "2026-02-01", "credit", "$10.00", loc1)
    txn2 = Transaction(2, "2026-02-02", "debit", "$20.00", loc2)
    initial_input = [txn1, txn2]

    view = TransactionsList(initial_input)
    # Mutate nested inputs and list after construction.
    loc1.address = "MUTATED"
    loc1.city = "MUTATED"
    txn1.amount = "$999.99"
    txn1.date = "1999-01-01"
    txn1.txnType = "debit"
    initial_input.clear()

    snap_initial = view.snapshot()
    snap_initial_plain = plain(snap_initial)
    assert [item["id"] for item in snap_initial_plain["items"]] == [1, 2]
    assert snap_initial_plain["items"][0]["address"] == " 100 Alpha Ave "
    assert snap_initial_plain["items"][0]["amount"] == "$10.00"

    # Repeated filter selection and replacement retain filter and isolate snapshots.
    view.selectFilter("credit")
    view.selectFilter("credit")
    snap_credit = view.snapshot()
    snap_credit_plain = plain(snap_credit)
    assert snap_credit_plain["activeFilter"] == "credit"
    assert [item["id"] for item in snap_credit_plain["items"]] == [1]

    rep_loc = Location(30, "300 Gamma Rd", "Chicago", 60601)
    rep_txn = Transaction(3, "2026-02-03", "credit", "$30.00", rep_loc)
    rep_list = [rep_txn]
    view.replaceTransactions(rep_list)
    rep_loc.address = "CORRUPTED"
    rep_txn.amount = "$0.00"
    rep_list.clear()

    snap_replaced = view.snapshot()
    snap_replaced_plain = plain(snap_replaced)
    assert snap_replaced_plain["activeFilter"] == "credit"
    assert snap_replaced_plain["items"] == [
        {
            "id": 3,
            "address": "300 Gamma Rd",
            "city": "Chicago",
            "amount": "$30.00",
            "date": "2026-02-03",
        }
    ]

    # Mutate disposable snapshot and confirm all historical snapshots stay intact.
    disposable = view.snapshot()
    mutate_snapshot(disposable, snap_replaced_plain)
    view.replaceTransactions([])
    view.selectFilter("debit")

    same(plain(snap_initial), snap_initial_plain)
    same(plain(snap_credit), snap_credit_plain)
    same(plain(snap_replaced), snap_replaced_plain)
    assert view.snapshot().activeFilter == "debit"
    assert view.snapshot().items == []


if __name__ == "__main__":
    cases_path = Path(__file__).resolve().parent / "public_cases.json"
    for fixture in json.loads(cases_path.read_text(encoding="utf-8")):
        exercise(fixture)
        print(fixture["description"])
    test_nested_input_and_snapshot_isolation()
    print("All public and edge-case checks passed")
