import math
from collections.abc import Mapping, Sequence
from service import CurrencyExchangeService
from models import ServiceError


def equal(actual, expected, floating=False):
    if isinstance(expected, bool) or expected is None:
        assert type(actual) is type(expected) and actual == expected, (actual, expected)
    elif isinstance(expected, str):
        assert isinstance(actual, str) and actual == expected, (actual, expected)
    elif isinstance(expected, (int, float)):
        assert (
            isinstance(actual, (int, float))
            and not isinstance(actual, bool)
            and math.isfinite(actual)
            and (
                math.isclose(actual, expected, rel_tol=1e-12, abs_tol=1e-100)
                if floating
                else actual == expected
            )
        ), (actual, expected)
    elif isinstance(expected, dict):
        assert isinstance(actual, Mapping) and set(actual) == set(expected), (
            actual,
            expected,
        )
        for key in expected:
            equal(actual[key], expected[key], key in {"rate", "rates", "best_rate"})
    else:
        assert (
            isinstance(actual, Sequence)
            and not isinstance(actual, (str, bytes))
            and len(actual) == len(expected)
        ), (actual, expected)
        for a, e in zip(actual, expected):
            equal(a, e, floating)


def changed(value):
    if isinstance(value, Mapping):
        result = dict(value)
        if result:
            key = next(iter(result))
            result[key] = changed(result[key])
        return result
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes)):
        result = list(value)
        if result:
            result[0] = changed(result[0])
        return result
    return "ZZZ" if isinstance(value, str) else 123


def mutate(value):
    if isinstance(value, Mapping):
        for key in list(value):
            mutate(value[key])
            try:
                value[key] = changed(value[key])
            except Exception:
                pass
    elif isinstance(value, Sequence) and not isinstance(value, (str, bytes)):
        for item in list(value):
            mutate(item)
        if value:
            try:
                value[0] = changed(value[0])
            except Exception:
                pass
        try:
            value.clear()
        except Exception:
            pass


def scenario(events):
    service = CurrencyExchangeService()
    snapshots = {}
    for event in events:
        method = event["method"]
        if method == "new":
            service = CurrencyExchangeService()
            continue
        if method == "check_snapshot":
            held = snapshots[event["args"][0]]
            equal(held, event["result"])
            mutate(held)
            continue
        try:
            actual = getattr(service, method)(*event["args"])
        except ServiceError as error:
            assert "error" in event, (method, error)
            equal(error.status, event["error"]["status"])
            equal(error.code, event["error"]["code"])
        else:
            assert "error" not in event, event
            if (
                method == "register_rates"
                and event.get("check_registered_count") is False
            ):
                equal(actual[0], event["result"][0])
            else:
                equal(actual, event["result"])
            if "snapshot" in event:
                snapshots[event["snapshot"]] = actual


def test_worked_conversion():
    "Exercise the documented direct, one-hop and best-route example."
    scenario(
        [
            {
                "method": "register_rates",
                "args": ["USD:EUR:0.9,EUR:CAD:1.5,USD:CAD:1.2"],
                "result": [201, {"registered_count": 3}],
            },
            {
                "method": "get_direct_rate",
                "args": ["USD", "CAD"],
                "result": [200, {"from": "USD", "to": "CAD", "rate": 1.2}],
            },
            {
                "method": "get_single_hop_rates",
                "args": ["USD", "CAD"],
                "result": [200, {"from": "USD", "to": "CAD", "rates": [1.2, 1.35]}],
            },
            {
                "method": "get_best_rate",
                "args": ["USD", "CAD"],
                "result": [
                    200,
                    {
                        "from": "USD",
                        "to": "CAD",
                        "best_rate": 1.35,
                        "path": ["USD", "EUR", "CAD"],
                    },
                ],
            },
        ]
    )


def test_worked_errors():
    "A rejected stream leaves previously registered rates unchanged."
    scenario(
        [
            {
                "method": "register_rates",
                "args": ["GBP:JPY:180"],
                "result": [201, {"registered_count": 1}],
            },
            {
                "method": "register_rates",
                "args": ["GBP:JPY:200,JPY:usd:2"],
                "error": {"status": 400, "code": "invalid_input"},
            },
            {
                "method": "get_direct_rate",
                "args": ["GBP", "JPY"],
                "result": [200, {"from": "GBP", "to": "JPY", "rate": 180}],
            },
            {
                "method": "get_direct_rate",
                "args": ["JPY", "GBP"],
                "error": {"status": 404, "code": "route_not_found"},
            },
        ]
    )


def test_validation_and_bounds():
    "Grammar tokens and inclusive range bounds are accepted; bad records roll back the batch."
    accepted = [
        ("USD:EUR:1.", "USD", "EUR", 1.0),
        ("EUR:GBP:.5", "EUR", "GBP", 0.5),
        ("GBP:CAD:+2.5e-1", "GBP", "CAD", 0.25),
        ("CAD:AUD:1e-12", "CAD", "AUD", 1e-12),
        ("AUD:CHF:1e12", "AUD", "CHF", 1e12),
    ]
    events = []
    for stream, src, dst, rate in accepted:
        events.append(
            {
                "method": "register_rates",
                "args": [stream],
                "result": [201, {"registered_count": 1}],
            }
        )
        events.append(
            {
                "method": "get_direct_rate",
                "args": [src, dst],
                "result": [200, {"from": src, "to": dst, "rate": rate}],
            }
        )
    bad_streams = [
        None,
        "",
        "USD:EUR\n:1",
        "USD:USD:1",
        "USD:EUR:1,",
        "USD:EUR:1e-13",
        "USD:EUR:1e400",
        "USD:EUR:NaN",
        "USD:EUR:1_000",
    ]
    for bad in bad_streams:
        events.append(
            {
                "method": "register_rates",
                "args": [f"USD:EUR:9,{bad}"] if isinstance(bad, str) and bad else [bad],
                "error": {"status": 400, "code": "invalid_input"},
            }
        )
    # The leading "USD:EUR:9" overwrite in every rejected batch must not take effect.
    events.append(
        {
            "method": "get_direct_rate",
            "args": ["USD", "EUR"],
            "result": [200, {"from": "USD", "to": "EUR", "rate": 1.0}],
        }
    )
    scenario(events)


def test_eight_currency_limit_and_duplicate_overwrites():
    "Enforce the 8-currency graph cap atomically while allowing duplicate pair updates."
    scenario(
        [
            {
                "method": "register_rates",
                "args": ["AAA:BBB:1,BBB:CCC:1,CCC:DDD:1,DDD:EEE:1,EEE:FFF:1,FFF:GGG:1,GGG:HHH:1,AAA:BBB:2"],
                "result": [201, {"registered_count": 8}],
            },
            {
                "method": "get_direct_rate",
                "args": ["AAA", "BBB"],
                "result": [200, {"from": "AAA", "to": "BBB", "rate": 2}],
            },
            # Adding a 9th currency after an in-batch overwrite rejects the whole batch.
            {
                "method": "register_rates",
                "args": ["AAA:BBB:5,HHH:III:1"],
                "error": {"status": 400, "code": "invalid_input"},
            },
            {
                "method": "get_direct_rate",
                "args": ["AAA", "BBB"],
                "result": [200, {"from": "AAA", "to": "BBB", "rate": 2}],
            },
            {
                "method": "get_direct_rate",
                "args": ["HHH", "III"],
                "error": {"status": 404, "code": "currency_not_found"},
            },
            # Duplicates inside the cap still succeed, and both records are counted.
            {
                "method": "register_rates",
                "args": ["AAA:BBB:3,AAA:BBB:4"],
                "result": [201, {"registered_count": 2}],
            },
            {
                "method": "get_direct_rate",
                "args": ["AAA", "BBB"],
                "result": [200, {"from": "AAA", "to": "BBB", "rate": 4}],
            },
        ]
    )


def test_error_precedence_self_queries_and_list_pairs():
    "Format validation runs before existence checks; self-queries and target-only listings work."
    scenario(
        [
            {"method": "list_pairs", "args": [], "result": [200, []]},
            {
                "method": "list_pairs",
                "args": ["bad"],
                "error": {"status": 400, "code": "invalid_input"},
            },
            {
                "method": "register_rates",
                "args": ["USD:EUR:0.9,USD:CAD:1.2"],
                "result": [201, {"registered_count": 2}],
            },
            # Bad format takes precedence even when the other code is unknown.
            {
                "method": "get_direct_rate",
                "args": ["UNKN", "bad"],
                "error": {"status": 400, "code": "invalid_input"},
            },
            {
                "method": "get_single_hop_rates",
                "args": ["bad", "UNKN"],
                "error": {"status": 400, "code": "invalid_input"},
            },
            {
                "method": "get_best_rate",
                "args": ["UNKN", None],
                "error": {"status": 400, "code": "invalid_input"},
            },
            # Unknown equal codes still yield currency_not_found.
            {
                "method": "get_direct_rate",
                "args": ["UNKN", "UNKN"],
                "error": {"status": 404, "code": "currency_not_found"},
            },
            # Target-only known currency self-queries return identity rate 1.
            {
                "method": "get_direct_rate",
                "args": ["EUR", "EUR"],
                "result": [200, {"from": "EUR", "to": "EUR", "rate": 1}],
            },
            {
                "method": "get_single_hop_rates",
                "args": ["EUR", "EUR"],
                "result": [200, {"from": "EUR", "to": "EUR", "rates": [1]}],
            },
            {
                "method": "get_best_rate",
                "args": ["EUR", "EUR"],
                "result": [200, {"from": "EUR", "to": "EUR", "best_rate": 1, "path": ["EUR"]}],
            },
            # Target-only filter returns empty list; unfiltered list is sorted by source then target.
            {"method": "list_pairs", "args": ["EUR"], "result": [200, []]},
            {
                "method": "list_pairs",
                "args": [],
                "result": [
                    200,
                    [
                        {"from_currency": "USD", "to_currency": "CAD", "rate": 1.2},
                        {"from_currency": "USD", "to_currency": "EUR", "rate": 0.9},
                    ],
                ],
            },
        ]
    )


def test_single_hop_duplicates_cycles_and_epsilon_tie_breaking():
    "Single-hop keeps duplicate values; best route avoids cycles and anchors epsilon to M."
    scenario(
        [
            {
                "method": "register_rates",
                "args": [
                    "AAA:BBB:2,BBB:ZZZ:1,"
                    "AAA:CCC:1,CCC:ZZZ:2,"
                    "BBB:AAA:2,"  # profitable cycle AAA <-> BBB
                    "AAA:DDD:1.000001,DDD:ZZZ:2.0,"  # 2 hops, 2.000002 (within 1e-5 of 2.000008)
                    "AAA:EEE:1.000004,EEE:FFF:1.0,FFF:ZZZ:2.0"  # 3 hops, M = 2.000008
                ],
                "result": [201, {"registered_count": 10}],
            },
            {
                "method": "get_single_hop_rates",
                "args": ["AAA", "ZZZ"],
                "result": [
                    200,
                    {"from": "AAA", "to": "ZZZ", "rates": [2.0, 2.0, 2.000002]},
                ],
            },
            # 2-hop paths: BBB (2.0, diff 8e-6 <= 1e-5), CCC (2.0, diff 8e-6 <= 1e-5),
            # DDD (2.000002, diff 6e-6 <= 1e-5). Fewest hops (2) then lexicographically smallest -> BBB!
            {
                "method": "get_best_rate",
                "args": ["AAA", "ZZZ"],
                "result": [
                    200,
                    {
                        "from": "AAA",
                        "to": "ZZZ",
                        "best_rate": 2.0,
                        "path": ["AAA", "BBB", "ZZZ"],
                    },
                ],
            },
        ]
    )


def test_detached_snapshots_and_instance_isolation():
    "Mutating returned snapshots never alters service state or other instances."
    scenario(
        [
            {
                "method": "register_rates",
                "args": ["USD:EUR:0.9,EUR:CAD:1.5,USD:CAD:1.2"],
                "result": [201, {"registered_count": 3}],
            },
            {
                "method": "get_single_hop_rates",
                "args": ["USD", "CAD"],
                "result": [200, {"from": "USD", "to": "CAD", "rates": [1.2, 1.35]}],
                "snapshot": "single",
            },
            {
                "method": "get_best_rate",
                "args": ["USD", "CAD"],
                "result": [
                    200,
                    {
                        "from": "USD",
                        "to": "CAD",
                        "best_rate": 1.35,
                        "path": ["USD", "EUR", "CAD"],
                    },
                ],
                "snapshot": "best",
            },
            {
                "method": "list_pairs",
                "args": ["USD"],
                "result": [
                    200,
                    [
                        {"from_currency": "USD", "to_currency": "CAD", "rate": 1.2},
                        {"from_currency": "USD", "to_currency": "EUR", "rate": 0.9},
                    ],
                ],
                "snapshot": "pairs",
            },
            {
                "method": "check_snapshot",
                "args": ["single"],
                "result": [200, {"from": "USD", "to": "CAD", "rates": [1.2, 1.35]}],
            },
            {
                "method": "check_snapshot",
                "args": ["best"],
                "result": [
                    200,
                    {
                        "from": "USD",
                        "to": "CAD",
                        "best_rate": 1.35,
                        "path": ["USD", "EUR", "CAD"],
                    },
                ],
            },
            {
                "method": "check_snapshot",
                "args": ["pairs"],
                "result": [
                    200,
                    [
                        {"from_currency": "USD", "to_currency": "CAD", "rate": 1.2},
                        {"from_currency": "USD", "to_currency": "EUR", "rate": 0.9},
                    ],
                ],
            },
            # Re-query after mutating all held snapshots to confirm service state is intact.
            {
                "method": "get_best_rate",
                "args": ["USD", "CAD"],
                "result": [
                    200,
                    {
                        "from": "USD",
                        "to": "CAD",
                        "best_rate": 1.35,
                        "path": ["USD", "EUR", "CAD"],
                    },
                ],
            },
            {"method": "new"},
            {"method": "list_pairs", "args": [], "result": [200, []]},
        ]
    )


if __name__ == "__main__":
    test_worked_conversion()
    test_worked_errors()
    test_validation_and_bounds()
    test_eight_currency_limit_and_duplicate_overwrites()
    test_error_precedence_self_queries_and_list_pairs()
    test_single_hop_duplicates_cycles_and_epsilon_tie_breaking()
    test_detached_snapshots_and_instance_isolation()
    print("7 public & edge-case suites passed")
