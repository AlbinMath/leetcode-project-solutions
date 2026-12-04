import unittest
from service import ShippingService
from models import ServiceError


class Cases(unittest.TestCase):
    """Visible behavior checks for shipping tariffs."""

    def error(self, expected_status, code, fn, *args, **kwargs):
        with self.assertRaises(ServiceError) as ctx:
            fn(*args, **kwargs)
        self.assertEqual(
            (ctx.exception.status, ctx.exception.code), (expected_status, code)
        )

    def test_register_rules_success(self):
        """Atomically registers a valid rate card batch."""
        service = ShippingService()
        rules = [
            "US,mouse,incremental,1,*,550",
            "US,keyboard,incremental,1,2,800",
            "US,keyboard,incremental,3,*,600",
        ]
        status, res = service.register_rules(rules)
        self.assertEqual(status, 201)
        self.assertEqual(res, {"registered_count": 3})

    def test_register_rules_invalid_input(self):
        """Rejects malformed tokens, bad country codes, and non-positive costs with 400."""
        service = ShippingService()

        # Invalid country code (lowercase)
        self.error(
            400,
            "invalid_input",
            service.register_rules,
            ["us,mouse,incremental,1,*,550"],
        )

        # Non-positive cost
        self.error(
            400,
            "invalid_input",
            service.register_rules,
            ["US,mouse,incremental,1,*,0"],
        )

        # Malformed tokens count
        self.error(
            400,
            "invalid_input",
            service.register_rules,
            ["US,mouse,incremental,1,550"],
        )

    def test_register_rules_continuity_gap_and_anchor(self):
        """Rejects non-unit-1 anchors and broken tier progressions with 422."""
        service = ShippingService()

        # First tier does not start at 1
        self.error(
            422,
            "invalid_rules",
            service.register_rules,
            ["US,laptop,fixed,0,2,1000", "US,laptop,incremental,3,*,900"],
        )

        # Gap between tiers: [1, 2] followed by [4, *] (misses 3)
        self.error(
            422,
            "invalid_rules",
            service.register_rules,
            ["US,laptop,fixed,1,2,1000", "US,laptop,incremental,4,*,900"],
        )

        # Missing unbounded terminal tier
        self.error(
            422,
            "invalid_rules",
            service.register_rules,
            ["US,laptop,fixed,1,5,1000"],
        )

    def test_calculate_shipping_mixed_pricing(self):
        """Calculates tiered delivery charges mixing incremental and fixed brackets."""
        service = ShippingService()
        service.register_rules(
            [
                "US,monitor,incremental,1,*,400",
                "US,keyboard,incremental,1,2,800",
                "US,keyboard,fixed,3,5,1500",
                "US,keyboard,incremental,6,*,600",
            ]
        )

        # 10 monitors (10 * 400 = 4000)
        # 7 keyboards:
        #   [1, 2] incremental: 2 * 800 = 1600
        #   [3, 5] fixed:       flat 1500
        #   [6, *] incremental: 2 * 600 = 1200
        #   Keyboard subtotal = 4300
        # Grand total = 8300
        status, quote = service.calculate_shipping("US", ["monitor,10", "keyboard,7"])
        self.assertEqual(status, 200)
        self.assertEqual(quote["total_cost"], 8300)
        self.assertEqual(quote["country"], "US")
        self.assertEqual(len(quote["breakdown"]), 2)
        # Deterministic lexicographical sorting by product name
        self.assertEqual(quote["breakdown"][0]["product"], "keyboard")
        self.assertEqual(quote["breakdown"][0]["cost"], 4300)
        self.assertEqual(quote["breakdown"][1]["product"], "monitor")
        self.assertEqual(quote["breakdown"][1]["cost"], 4000)

    def test_calculate_shipping_item_aggregation(self):
        """Consolidates duplicate products in the manifest before applying tiers."""
        service = ShippingService()
        service.register_rules(
            [
                "US,keyboard,incremental,1,2,800",
                "US,keyboard,fixed,3,5,1500",
                "US,keyboard,incremental,6,*,600",
            ]
        )

        # Split across two lines: 3 + 4 = 7 keyboards total
        status, quote = service.calculate_shipping("US", ["keyboard,3", "keyboard,4"])
        self.assertEqual(status, 200)
        self.assertEqual(quote["total_cost"], 4300)
        self.assertEqual(len(quote["breakdown"]), 1)
        self.assertEqual(quote["breakdown"][0]["quantity"], 7)
        self.assertEqual(quote["breakdown"][0]["cost"], 4300)

    def test_calculate_shipping_missing_country_and_product(self):
        """Returns 404 when country or requested product is missing from rate ledger."""
        service = ShippingService()
        service.register_rules(["US,mouse,incremental,1,*,500"])

        # Missing country
        self.error(
            404,
            "country_not_found",
            service.calculate_shipping,
            "CA",
            ["mouse,1"],
        )

        # Missing product in registered country
        self.error(
            404,
            "product_not_found",
            service.calculate_shipping,
            "US",
            ["laptop,1"],
        )

    def test_calculate_shipping_invalid_quantity(self):
        """Rejects zero or negative quantities in the order manifest."""
        service = ShippingService()
        service.register_rules(["US,mouse,incremental,1,*,500"])

        self.error(
            400,
            "invalid_input",
            service.calculate_shipping,
            "US",
            ["mouse,0"],
        )
        self.error(
            400,
            "invalid_input",
            service.calculate_shipping,
            "US",
            ["mouse,-5"],
        )

    def test_list_rules_deterministic_order(self):
        """Lists registered rules sorted deterministically by country, product, and min_quantity."""
        service = ShippingService()
        service.register_rules(
            [
                "US,mouse,incremental,1,*,550",
                "CA,mouse,incremental,1,*,750",
                "US,laptop,fixed,1,2,1000",
                "US,laptop,incremental,3,*,900",
            ]
        )

        status, rules = service.list_rules()
        self.assertEqual(status, 200)
        self.assertEqual(len(rules), 4)

        # CA comes before US
        self.assertEqual(rules[0]["country"], "CA")
        self.assertEqual(rules[0]["product"], "mouse")

        # Under US: laptop comes before mouse; laptop tiers sorted by min_quantity
        self.assertEqual(rules[1]["country"], "US")
        self.assertEqual(rules[1]["product"], "laptop")
        self.assertEqual(rules[1]["min_quantity"], 1)

        self.assertEqual(rules[2]["country"], "US")
        self.assertEqual(rules[2]["product"], "laptop")
        self.assertEqual(rules[2]["min_quantity"], 3)

        self.assertEqual(rules[3]["country"], "US")
        self.assertEqual(rules[3]["product"], "mouse")

    def test_atomic_rollback_and_detached_state(self):
        """Rejected batches preserve prior schedules and returned results stay detached."""
        service = ShippingService()
        other = ShippingService()
        rules_input = ["US,mouse,incremental,1,*,500", "CA,crate,fixed,1,*,900"]
        status, reg = service.register_rules(rules_input)
        self.assertEqual((status, reg), (201, {"registered_count": 2}))

        # Mutate caller input list after registration.
        rules_input.append("US,mouse,incremental,1,*,9999")
        rules_input.clear()

        _, initial_rules = service.list_rules()
        _, initial_quote = service.calculate_shipping("US", ["mouse,2"])
        expected_rules_snapshot = [dict(row) for row in initial_rules]
        expected_quote_snapshot = {
            "total_cost": initial_quote["total_cost"],
            "country": initial_quote["country"],
            "breakdown": [dict(row) for row in initial_quote["breakdown"]],
        }

        # Failed batch overwriting (US, mouse) and adding (GB, crate) rolls back completely.
        self.error(
            422,
            "invalid_rules",
            service.register_rules,
            [
                "US,mouse,incremental,1,*,999",
                "GB,crate,incremental,1,2,100",
            ],
        )
        self.error(
            400,
            "invalid_input",
            service.register_rules,
            [
                "US,mouse,incremental,1,*,999",
                "GB,crate,incremental,1,*,bad",
            ],
        )

        # Mutate previously returned containers to verify detachment.
        initial_rules[0]["cost_cents"] = 1
        initial_rules.clear()
        initial_quote["breakdown"][0]["cost"] = 1
        initial_quote["breakdown"].clear()
        initial_quote["total_cost"] = -1

        _, current_rules = service.list_rules()
        _, current_quote = service.calculate_shipping("US", ["mouse,2"])
        self.assertEqual(current_rules, expected_rules_snapshot)
        self.assertEqual(current_quote, expected_quote_snapshot)
        self.error(404, "country_not_found", service.calculate_shipping, "GB", [])
        self.error(404, "country_not_found", other.calculate_shipping, "US", [])

        # Partial replacement updates only touched (US, mouse) and leaves (CA, crate) intact.
        service.register_rules(["US,mouse,fixed,1,*,777"])
        _, after_replace = service.list_rules()
        self.assertEqual(
            after_replace,
            [
                {
                    "country": "CA",
                    "product": "crate",
                    "type": "fixed",
                    "min_quantity": 1,
                    "max_quantity": None,
                    "cost_cents": 900,
                },
                {
                    "country": "US",
                    "product": "mouse",
                    "type": "fixed",
                    "min_quantity": 1,
                    "max_quantity": None,
                    "cost_cents": 777,
                },
            ],
        )

    def test_syntax_precedence_leading_zeros_and_schedule_errors(self):
        """Enforce syntax-before-schedule precedence, leading zeros, and overlap/order checks."""
        service = ShippingService()
        # Out-of-order rules with leading zeros succeed.
        status, res = service.register_rules(
            [
                "GB,crate,fixed,004,*,0250",
                "GB,crate,incremental,001,003,0120",
            ]
        )
        self.assertEqual((status, res), (201, {"registered_count": 2}))
        _, quote = service.calculate_shipping("GB", ["crate,004"])
        self.assertEqual(quote["total_cost"], 3 * 120 + 250)

        # Schedule error on line 0 + syntax error on line 1 must yield 400 invalid_input.
        self.error(
            400,
            "invalid_input",
            service.register_rules,
            [
                "US,a,incremental,1,2,100",
                "US,b,incremental,1,*,bad",
            ],
        )

        bad_syntax = [
            [],
            ["US,a,incremental,1,*,1000001"],
            ["US,a,incremental,1,*,100\n"],
            ["US,a,incremental,1,*,+100"],
            ["US,a,incremental,1,*,١00"],
            ["US," + ("x" * 33) + ",incremental,1,*,100"],
            [" US,a,incremental,1,*,100"],
        ]
        for batch in bad_syntax:
            self.error(400, "invalid_input", service.register_rules, batch)

        bad_schedules = [
            # Overlap: [1, 3] and [3, *]
            ["US,a,incremental,1,3,100", "US,a,incremental,3,*,200"],
            # Repeated start
            ["US,a,incremental,1,*,100", "US,a,fixed,1,*,200"],
            # Tier after *
            ["US,a,incremental,1,*,100", "US,a,fixed,2,*,200"],
            # max < min
            ["US,a,incremental,1,2,100", "US,a,fixed,5,3,200", "US,a,fixed,4,*,100"],
        ]
        for batch in bad_schedules:
            self.error(422, "invalid_rules", service.register_rules, batch)

    def test_quote_precedence_empty_order_list_filter_and_overflow_bound(self):
        """Verify 5-step quote error precedence, empty orders, list filtering, and 32-bit cap."""
        service = ShippingService()
        service.register_rules(
            [
                "US,p1,incremental,1,*,1000",
                "US,p2,incremental,1,*,1000",
                "US,p3,incremental,1,*,1",
            ]
        )

        # 1. Invalid country syntax precedes missing country; 2. missing country precedes bad items.
        self.error(400, "invalid_input", service.calculate_shipping, "us", [])
        self.error(404, "country_not_found", service.calculate_shipping, "CA", [])
        self.error(404, "country_not_found", service.calculate_shipping, "CA", ["bad"])

        # Empty order on known country returns 0.
        self.assertEqual(
            service.calculate_shipping("US", []),
            (200, {"total_cost": 0, "country": "US", "breakdown": []}),
        )

        # 3. Malformed item precedes 4. missing product.
        self.error(
            400,
            "invalid_input",
            service.calculate_shipping,
            "US",
            ["missing,1", "bad_item"],
        )
        # Aggregate quantity overflow > 1,000,000.
        self.error(
            400,
            "invalid_input",
            service.calculate_shipping,
            "US",
            ["p1,600000", "p1,400001"],
        )

        # Exact 2,147,483,647 upper bound succeeds; 2,147,483,648 and single-product overflow fail.
        service.register_rules(
            [
                "US,p1,incremental,1,*,1000",
                "US,p2,incremental,1,*,1000",
                "US,p3,incremental,1,*,147483",
                "US,p4,incremental,1,*,647",
                "US,p_over,incremental,1,*,1000000",
            ]
        )
        status, exact_max = service.calculate_shipping(
            "US", ["p1,1000000", "p2,1000000", "p3,1000", "p4,1"]
        )
        self.assertEqual(status, 200)
        self.assertEqual(exact_max["total_cost"], 2_147_483_647)
        self.error(
            400,
            "invalid_input",
            service.calculate_shipping,
            "US",
            ["p_over,2148"],
        )

        service.register_rules(["US,p5,incremental,1,*,1"])
        self.error(
            400,
            "invalid_input",
            service.calculate_shipping,
            "US",
            ["p1,1000000", "p2,1000000", "p3,1000", "p4,1", "p5,1"],
        )

        # Unmatched or malformed list_rules filter returns 200 [] without creating a country.
        self.assertEqual(service.list_rules("ZZ"), (200, []))
        self.assertEqual(service.list_rules(""), (200, []))
        self.assertEqual(service.list_rules("bad"), (200, []))
        self.error(404, "country_not_found", service.calculate_shipping, "ZZ", [])


if __name__ == "__main__":
    unittest.main()
