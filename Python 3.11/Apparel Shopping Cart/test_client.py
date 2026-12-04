from collections.abc import Mapping
from collections.abc import Sequence
import copy
import dataclasses
import json
from pathlib import Path
from cart import ShoppingCart
from models import Product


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
    elif isinstance(expected, list):
        assert isinstance(actual, list) and len(actual) == len(expected)
        for left, right in zip(actual, expected):
            same(left, right)
    else:
        assert type(actual) is type(expected) and actual == expected, (actual, expected)


def exercise(fixture):
    products = [Product(**p) for p in fixture["products"]]
    original_products = plain(products)
    cart = ShoppingCart(products)
    same(plain(products), original_products)
    if products:
        products[0].name = "changed outside"
        products[0].priceCents = 17
        products.clear()
    held = []

    def check(expected):
        result = cart.snapshot()
        same(plain(result), expected)
        for old, old_expected in held:
            same(plain(old), old_expected)
        held.append((result, copy.deepcopy(expected)))
        disposable = cart.snapshot()
        mutate_snapshot(disposable, expected)
        for previous, wanted_previous in held:
            same(plain(previous), wanted_previous)
        same(plain(cart.snapshot()), expected)
        other = ShoppingCart([Product(**p) for p in fixture["products"]])
        if fixture["products"]:
            other.addLine(fixture["products"][0]["id"])
        same(plain(cart.snapshot()), expected)

    check(fixture["initial"])
    for step in fixture["steps"]:
        if step["method"] == "add":
            cart.addLine(step["id"])
        else:
            cart.updateLine(step["id"], step["quantity"])
        check(step["expected"])


if __name__ == "__main__":
    for fixture in json.loads(Path("public_cases.json").read_text()):
        exercise(fixture)
        print(fixture["description"])
