"""Adversarial regression suite for the ParcelPolicy parser and policy engine.

Every expectation here comes from README.md, not from the current code:
  §1 supported subset, §2 syntax/parser errors, §3 request validation,
  §4 risk points, §5 rejection order, §6 line-oriented driver.

Run with:  python -m unittest test_adversarial -v
"""

import json
import os
import subprocess
import sys
import unittest

from json_parser import parse
from models import Decision
from policy import evaluate

HERE = os.path.dirname(os.path.abspath(__file__))
MAX_INT = 2**63 - 1
MIN_INT = -(2**63)


def request(**overrides):
    """A valid request body; keyword overrides replace single fields."""
    body = {
        "rating": 5,
        "value_cents": 0,
        "account_age_days": 180,
        "days_since_purchase": 0,
        "opened": False,
        "final_sale": False,
    }
    body.update(overrides)
    return body


class InvalidJsonAssertions(unittest.TestCase):
    def assertInvalidJson(self, text):
        with self.assertRaises(ValueError) as caught:
            parse(text)
        self.assertEqual(str(caught.exception), "invalid_json", msg=repr(text))


class ParserNumericTests(InvalidJsonAssertions):
    """README §2: numbers are -?(0|[1-9][0-9]*) inside the signed 64-bit range."""

    def test_signed_limits_accepted(self):
        self.assertEqual(parse('{"a":%d}' % MAX_INT), {"a": MAX_INT})
        self.assertEqual(parse('{"a":%d}' % MIN_INT), {"a": MIN_INT})

    def test_minus_zero_accepted_as_zero(self):
        parsed = parse('{"a":-0}')
        self.assertEqual(parsed, {"a": 0})
        self.assertIs(type(parsed["a"]), int)

    def test_limits_plus_one_rejected(self):
        self.assertInvalidJson('{"a":%d}' % (MAX_INT + 1))
        self.assertInvalidJson('{"a":%d}' % (MIN_INT - 1))

    def test_hundred_digit_number_rejected_without_digit_limit_error(self):
        # int_max_str_digits must not be what raises here: the message has to be
        # "invalid_json", and nothing may be returned as 0.
        self.assertInvalidJson('{"a":' + "9" * 100 + "}")
        self.assertInvalidJson('{"a":-' + "9" * 100 + "}")

    def test_leading_zeros_and_leading_plus_rejected(self):
        for text in ('{"a":00}', '{"a":01}', '{"a":-01}', '{"a":+1}'):
            self.assertInvalidJson(text)

    def test_decimals_and_exponents_rejected(self):
        for text in ('{"a":1.0}', '{"a":1.}', '{"a":1e3}', '{"a":1E3}', '{"a":-2.5}'):
            self.assertInvalidJson(text)

    def test_bare_sign_and_empty_number_rejected(self):
        for text in ('{"a":-}', '{"a":}', '{"a":--1}'):
            self.assertInvalidJson(text)


class ParserStringTests(InvalidJsonAssertions):
    """README §1: printable ASCII 32..126 minus quote/backslash, listed escapes only."""

    def test_allowed_escapes_decode(self):
        self.assertEqual(parse('{"k":"a\\tb"}'), {"k": "a\tb"})
        self.assertEqual(parse('{"k":"\\"\\\\\\/\\b\\f\\n\\r\\t"}'), {"k": '"\\/\b\f\n\r\t'})

    def test_unicode_escape_rejected(self):
        self.assertInvalidJson('{"k":"\\u0041"}')

    def test_raw_controls_rejected(self):
        for code in list(range(0x00, 0x20)):
            self.assertInvalidJson('{"k":"a' + chr(code) + 'b"}')

    def test_del_and_non_ascii_rejected(self):
        self.assertInvalidJson('{"k":"a\x7fb"}')
        self.assertInvalidJson('{"k":"caf\u00e9"}')

    def test_unknown_escape_rejected(self):
        self.assertInvalidJson('{"k":"a\\xb"}')

    def test_unescaped_quote_and_trailing_backslash_rejected(self):
        self.assertInvalidJson('{"k":"a"b"}')
        self.assertInvalidJson('{"k":"abc\\')


class ParserStructureTests(InvalidJsonAssertions):
    """README §1/§2: flat object only, no trailing input, no duplicate decoded keys."""

    def test_empty_object_accepted(self):
        self.assertEqual(parse("{}"), {})
        self.assertEqual(parse(" \t\r\n{ \t\r\n} \t\r\n"), {})

    def test_whitespace_outside_strings_restricted(self):
        self.assertEqual(parse('{ "a" : 1 , "b" : 2 }'), {"a": 1, "b": 2})
        for text in ('\x0b{}', '\x0c{}', '{}\u00a0', '{\u00a0}'):
            self.assertInvalidJson(text)

    def test_escaped_vs_unescaped_duplicate_key_rejected(self):
        self.assertInvalidJson('{"a/b":1,"a\\/b":2}')
        self.assertInvalidJson('{"a\\/b":1,"a/b":2}')

    def test_duplicate_key_via_control_escape_rejected(self):
        self.assertInvalidJson('{"a\\tb":1,"a\tb":2}')

    def test_duplicate_plain_key_rejected(self):
        self.assertInvalidJson('{"a":1,"a":2}')

    def test_trailing_commas_rejected(self):
        for text in ('{"a":1,}', '{,}', '{,"a":1}'):
            self.assertInvalidJson(text)

    def test_truncated_input_rejected(self):
        for text in ('', '   ', '{', '{"a"', '{"a":', '{"a":1', '{"a":1,'):
            self.assertInvalidJson(text)

    def test_trailing_non_whitespace_rejected(self):
        for text in ('{} {}', '{"a":1} x', '{"a":1}}', '{"a":1}{}'):
            self.assertInvalidJson(text)

    def test_truefalse_and_bare_words_rejected(self):
        for text in ('{"a":truefalse}', '{"a":True}', '{"a":tru}', '{"a":null}'):
            self.assertInvalidJson(text)

    def test_arrays_and_nested_objects_rejected(self):
        for text in ('[]', '{"a":[]}', '{"a":{}}', '{"a":{"b":1}}', '[1]'):
            self.assertInvalidJson(text)


class EvaluateSchemaTests(unittest.TestCase):
    """README §3: exact six fields, type() identity checks, ranges, before any policy."""

    def assertInvalidRequest(self, request_value):
        with self.assertRaises(ValueError) as caught:
            evaluate(request_value)
        self.assertEqual(str(caught.exception), "invalid_request")

    def test_valid_request_returns_decision(self):
        self.assertEqual(evaluate(request()), Decision(True, "eligible", 0))

    def test_missing_field_rejected(self):
        body = request()
        del body["final_sale"]
        self.assertInvalidRequest(body)

    def test_extra_field_rejected(self):
        self.assertInvalidRequest(request(note="hello"))
        self.assertInvalidRequest(request(risk=0))

    def test_bool_in_integer_fields_rejected(self):
        self.assertInvalidRequest(request(rating=True))
        self.assertInvalidRequest(request(value_cents=True))
        self.assertInvalidRequest(request(account_age_days=True))
        self.assertInvalidRequest(request(days_since_purchase=True))

    def test_int_in_boolean_fields_rejected(self):
        self.assertInvalidRequest(request(opened=0))
        self.assertInvalidRequest(request(final_sale=1))

    def test_out_of_range_values_rejected(self):
        self.assertInvalidRequest(request(rating=0))
        self.assertInvalidRequest(request(rating=6))
        self.assertInvalidRequest(request(value_cents=-1))
        self.assertInvalidRequest(request(account_age_days=-1))
        self.assertInvalidRequest(request(days_since_purchase=-1))
        self.assertInvalidRequest(request(value_cents=MAX_INT + 1))

    def test_minus_one_sentinels_rejected(self):
        self.assertInvalidRequest(request(value_cents=-1))
        self.assertInvalidRequest(request(days_since_purchase=-1))

    def test_wrong_container_rejected(self):
        self.assertInvalidRequest({})

        class SubDict(dict):
            pass

        self.assertInvalidRequest(SubDict(request()))

    def test_validation_precedes_rejection_rules(self):
        # Invalid field must win over final_sale: the reason may never be computed.
        self.assertInvalidRequest(request(rating=0, final_sale=True))
        self.assertInvalidRequest(request(rating=True, final_sale=True))
        self.assertInvalidRequest(request(value_cents=-5, final_sale=True))
        self.assertInvalidRequest(request(days_since_purchase=-1, final_sale=True))


class PolicyBoundaryTests(unittest.TestCase):
    """README §4/§5: risk points at exact thresholds, and rejection order."""

    def test_value_points_thresholds(self):
        for amount, points in ((0, 0), (9999, 0), (10000, 15), (49999, 15), (50000, 30)):
            with self.subTest(amount=amount):
                decision = evaluate(request(value_cents=amount))
                self.assertEqual(decision.risk, points)
                self.assertTrue(decision.eligible)

    def test_age_points_thresholds(self):
        for age, points in ((0, 25), (29, 25), (30, 10), (179, 10), (180, 0), (5000, 0)):
            with self.subTest(age=age):
                self.assertEqual(evaluate(request(account_age_days=age)).risk, points)

    def test_risk_formula_accumulates(self):
        # (5-1)*10 + 15 (value) + 10 (age)
        self.assertEqual(evaluate(request(rating=1, value_cents=10000, account_age_days=30)).risk, 65)

    def test_risk_just_below_high_risk_threshold_is_eligible(self):
        # 30 + 15 + 10 == 55
        decision = evaluate(request(rating=2, value_cents=10000, account_age_days=30))
        self.assertEqual(decision, Decision(True, "eligible", 55))

    def test_risk_at_high_risk_threshold_is_rejected(self):
        # 30 + 30 + 0 == 60
        decision = evaluate(request(rating=2, value_cents=50000, account_age_days=180))
        self.assertEqual(decision, Decision(False, "high_risk", 60))

    def test_high_risk_keeps_computed_risk(self):
        decision = evaluate(request(rating=1, value_cents=50000, account_age_days=0))
        self.assertEqual(decision.risk, 95)
        self.assertFalse(decision.eligible)
        self.assertEqual(decision.reason, "high_risk")

    def test_window_day_30_inside_day_31_outside(self):
        self.assertTrue(evaluate(request(days_since_purchase=30)).eligible)
        self.assertEqual(
            evaluate(request(days_since_purchase=31)),
            Decision(False, "window_expired", 0),
        )

    def test_window_rejection_keeps_risk(self):
        self.assertEqual(
            evaluate(request(rating=2, value_cents=10000, account_age_days=30, days_since_purchase=31)),
            Decision(False, "window_expired", 55),
        )

    def test_opened_high_value_at_10000_not_9999(self):
        self.assertTrue(evaluate(request(opened=True, value_cents=9999)).eligible)
        self.assertEqual(
            evaluate(request(opened=True, value_cents=10000)),
            Decision(False, "opened_high_value", 15),
        )

    def test_opened_low_value_not_rejected_for_opened(self):
        self.assertEqual(evaluate(request(opened=True, value_cents=0)).reason, "eligible")

    def test_final_sale_wins_over_every_later_rule(self):
        decision = evaluate(
            request(rating=1, value_cents=50000, account_age_days=0, days_since_purchase=99, opened=True, final_sale=True)
        )
        self.assertEqual(decision, Decision(False, "final_sale", 95))

    def test_window_wins_over_opened_and_risk(self):
        decision = evaluate(
            request(rating=1, value_cents=50000, account_age_days=0, days_since_purchase=31, opened=True)
        )
        self.assertEqual(decision, Decision(False, "window_expired", 95))

    def test_opened_wins_over_high_risk(self):
        decision = evaluate(
            request(rating=1, value_cents=50000, account_age_days=0, opened=True)
        )
        self.assertEqual(decision, Decision(False, "opened_high_value", 95))

    def test_decision_is_frozen(self):
        decision = evaluate(request())
        with self.assertRaises(Exception):
            decision.reason = "tampered"


class CliIsolationTests(unittest.TestCase):
    """README §6: one result per physical line, errors isolated, nothing else on stdout."""

    def run_cli(self, stdin_bytes):
        completed = subprocess.run(
            [sys.executable, "-B", "cli.py"],
            input=stdin_bytes,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=HERE,
            timeout=60,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr.decode("utf-8", "replace"))
        lines = completed.stdout.decode("utf-8").splitlines()
        return [json.loads(line) for line in lines]

    def test_empty_stdin_yields_no_output(self):
        self.assertEqual(self.run_cli(b""), [])

    def test_blank_line_is_invalid_json(self):
        self.assertEqual(self.run_cli(b"\n"), [{"error": "invalid_json"}])

    def test_invalid_line_does_not_block_later_lines(self):
        valid = b'{"rating":5,"value_cents":0,"account_age_days":180,"days_since_purchase":30,"opened":false,"final_sale":false}'
        stdin = b"\n".join([b"not json", valid, b"{}", valid]) + b"\n"
        self.assertEqual(
            self.run_cli(stdin),
            [
                {"error": "invalid_json"},
                {"eligible": True, "reason": "eligible", "risk": 0},
                {"error": "invalid_request"},
                {"eligible": True, "reason": "eligible", "risk": 0},
            ],
        )

    def test_non_ascii_line_is_invalid_json_and_isolated(self):
        valid = b'{"rating":5,"value_cents":0,"account_age_days":180,"days_since_purchase":30,"opened":false,"final_sale":false}'
        stdin = b"\n".join([valid, b'{"a":"caf\xc3\xa9"}', valid]) + b"\n"
        self.assertEqual(
            self.run_cli(stdin),
            [
                {"eligible": True, "reason": "eligible", "risk": 0},
                {"error": "invalid_json"},
                {"eligible": True, "reason": "eligible", "risk": 0},
            ],
        )

    def test_rejection_output_shape(self):
        stdin = b'{"rating":5,"value_cents":0,"account_age_days":180,"days_since_purchase":31,"opened":false,"final_sale":false}\n'
        self.assertEqual(
            self.run_cli(stdin),
            [{"eligible": False, "reason": "window_expired", "risk": 0}],
        )

    def test_stdout_carries_only_json_lines(self):
        stdin = b'nope\n{"rating":0,"value_cents":0,"account_age_days":0,"days_since_purchase":0,"opened":false,"final_sale":false}\n'
        completed = subprocess.run(
            [sys.executable, "-B", "cli.py"],
            input=stdin,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=HERE,
            timeout=60,
        )
        for line in completed.stdout.decode("utf-8").splitlines():
            json.loads(line)


if __name__ == "__main__":
    unittest.main()
