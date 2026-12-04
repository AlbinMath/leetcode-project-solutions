import unittest

from json_parser import parse
from models import Decision
from policy import evaluate


class PublicTests(unittest.TestCase):
    """Visible parser and return-window examples."""

    def test_malformed(self):
        """Malformed object syntax is reported as invalid_json."""
        with self.assertRaisesRegex(ValueError, "^invalid_json$"):
            parse("{oops}")

    def test_day_thirty(self):
        """Day thirty remains inside the return window."""
        request = parse(
            '{"rating":5,"value_cents":0,"account_age_days":180,"days_since_purchase":30,"opened":false,"final_sale":false}'
        )
        self.assertEqual(evaluate(request), Decision(True, "eligible", 0))


if __name__ == "__main__":
    unittest.main()
