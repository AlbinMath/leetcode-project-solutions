import unittest
from datetime import UTC, datetime, timedelta

from campaigns import (
    Recommender,
    all_of,
    any_of,
    in_metro_area,
    price_under,
    this_weekend,
    within_days,
    within_miles,
)
from models import (
    Campaign,
    Coordinates,
    Customer,
    Event,
    Inventory,
    Listing,
    LocationService,
    RecommendationContext,
)

LOCATIONS = LocationService(
    {
        "philadelphia": Coordinates(39.9526, -75.1652),
        "trenton": Coordinates(40.2206, -74.7597),
        "princeton": Coordinates(40.3573, -74.6672),
        "new-york": Coordinates(40.7128, -74.0060),
        "washington": Coordinates(38.9072, -77.0369),
        "boston": Coordinates(42.3601, -71.0589),
    },
    [("philadelphia", "camden"), ("camden", "cherry-hill")],
)
PAT = Customer("pat", home_city="philadelphia")
SAM = Customer("sam", location=Coordinates(42.3601, -71.0589))


def at(month, day, hour, minute=0, second=0):
    return datetime(2026, month, day, hour, minute, second, tzinfo=UTC)


WEDNESDAY = at(11, 11, 9)


def event(event_id, city, starts_at, name="Live show"):
    return Event(event_id, name, city, starts_at)


def context(customer, now, inventory=None, locations=LOCATIONS):
    return RecommendationContext(customer, now, locations, inventory or Inventory())


def with_tickets(events, price_cents=3000):
    return Inventory(Listing(item.id, price_cents, 5) for item in events)


class CustomNameRule:
    """Example third-party rule implementing the Rule protocol."""

    def __init__(self, keyword: str) -> None:
        self.keyword = keyword.lower()

    def matches(self, ev: Event, ctx: RecommendationContext) -> bool:
        return self.keyword in ev.name.lower()


class Cases(unittest.TestCase):
    def test_within_miles_uses_the_home_city(self):
        ctx = context(PAT, WEDNESDAY)
        self.assertTrue(
            within_miles(60).matches(event("a1", "trenton", at(11, 20, 19)), ctx),
            "Trenton is about 28 miles from Philadelphia",
        )
        self.assertFalse(
            within_miles(60).matches(event("a2", "new-york", at(11, 20, 19)), ctx),
            "New York is about 80 miles from Philadelphia",
        )

    def test_within_miles_prefers_shared_location_over_home_city(self):
        traveler = Customer(
            "traveler",
            home_city="philadelphia",
            location=Coordinates(42.3601, -71.0589),  # Boston
        )
        ctx = context(traveler, WEDNESDAY)
        rule = within_miles(50)
        self.assertTrue(rule.matches(event("m1", "boston", at(11, 20, 19)), ctx))
        self.assertFalse(rule.matches(event("m2", "philadelphia", at(11, 20, 19)), ctx))

    def test_within_miles_missing_locations_and_exact_boundary(self):
        rule = within_miles(0)
        pat_ctx = context(PAT, WEDNESDAY)
        self.assertTrue(
            rule.matches(event("exact", "philadelphia", at(11, 20, 19)), pat_ctx)
        )
        self.assertFalse(
            rule.matches(event("unknown-city", "atlantis", at(11, 20, 19)), pat_ctx)
        )

        no_origin = Customer("anon", home_city="atlantis")
        self.assertFalse(
            within_miles(500).matches(
                event("phl", "philadelphia", at(11, 20, 19)),
                context(no_origin, WEDNESDAY),
            )
        )
        blank = Customer("blank")
        self.assertFalse(
            within_miles(500).matches(
                event("phl", "philadelphia", at(11, 20, 19)),
                context(blank, WEDNESDAY),
            )
        )

    def test_within_miles_is_stateless_across_customers(self):
        rule = within_miles(40)
        phl_show = event("shared-id", "philadelphia", at(11, 20, 19))
        self.assertTrue(rule.matches(phl_show, context(PAT, WEDNESDAY)))
        self.assertFalse(rule.matches(phl_show, context(SAM, WEDNESDAY)))

    def test_in_metro_area_home_adjacent_non_transitive_and_no_home(self):
        rule = in_metro_area()
        pat_ctx = context(PAT, WEDNESDAY)
        self.assertTrue(rule.matches(event("h1", "philadelphia", at(11, 20, 19)), pat_ctx))
        self.assertTrue(rule.matches(event("h2", "camden", at(11, 20, 19)), pat_ctx))
        self.assertFalse(
            rule.matches(event("h3", "cherry-hill", at(11, 20, 19)), pat_ctx),
            "adjacency must not be transitive",
        )
        # Bidirectional adjacency
        camden_ctx = context(Customer("cam", home_city="camden"), WEDNESDAY)
        self.assertTrue(rule.matches(event("h4", "philadelphia", at(11, 20, 19)), camden_ctx))
        # Customer without home_city matches nothing even if location is set
        self.assertFalse(
            rule.matches(event("h5", "boston", at(11, 20, 19)), context(SAM, WEDNESDAY))
        )

    def test_weekend_includes_sunday_evening(self):
        ctx = context(PAT, WEDNESDAY)
        rule = this_weekend()
        self.assertTrue(rule.matches(event("w1", "philadelphia", at(11, 14, 20)), ctx))
        self.assertTrue(
            rule.matches(event("w2", "philadelphia", at(11, 15, 19)), ctx),
            "Sunday 19:00 is part of this weekend",
        )
        self.assertFalse(rule.matches(event("w3", "philadelphia", at(11, 16, 10)), ctx))

    def test_weekend_boundaries_across_week(self):
        rule = this_weekend()
        # From Wednesday Nov 11: Sat Nov 14 00:00 inclusive, Mon Nov 16 00:00 exclusive
        wed_ctx = context(PAT, WEDNESDAY)
        self.assertFalse(rule.matches(event("fri", "philadelphia", at(11, 13, 23, 59, 59)), wed_ctx))
        self.assertTrue(rule.matches(event("sat0", "philadelphia", at(11, 14, 0, 0, 0)), wed_ctx))
        self.assertTrue(rule.matches(event("sun-end", "philadelphia", at(11, 15, 23, 59, 59)), wed_ctx))
        self.assertFalse(rule.matches(event("mon0", "philadelphia", at(11, 16, 0, 0, 0)), wed_ctx))

        # On Saturday afternoon: earlier Saturday excluded, exact now & Sunday included
        sat_ctx = context(PAT, at(11, 14, 15, 0))
        self.assertFalse(rule.matches(event("past-sat", "philadelphia", at(11, 14, 14, 59)), sat_ctx))
        self.assertTrue(rule.matches(event("now-sat", "philadelphia", at(11, 14, 15, 0)), sat_ctx))
        self.assertTrue(rule.matches(event("sun-eve", "philadelphia", at(11, 15, 21, 0)), sat_ctx))

        # On Sunday morning: same weekend in progress, not next week's weekend
        sun_ctx = context(PAT, at(11, 15, 10, 0))
        self.assertFalse(rule.matches(event("past-sun", "philadelphia", at(11, 15, 9, 59)), sun_ctx))
        self.assertTrue(rule.matches(event("sun-pm", "philadelphia", at(11, 15, 18, 0)), sun_ctx))
        self.assertFalse(rule.matches(event("next-sat", "philadelphia", at(11, 21, 18, 0)), sun_ctx))

    def test_within_days_boundaries_and_no_past_events(self):
        ctx = context(PAT, WEDNESDAY)
        rule = within_days(7)
        self.assertFalse(
            rule.matches(event("past", "philadelphia", WEDNESDAY - timedelta(seconds=1)), ctx)
        )
        self.assertTrue(rule.matches(event("now", "philadelphia", WEDNESDAY), ctx))
        self.assertTrue(
            rule.matches(event("end", "philadelphia", WEDNESDAY + timedelta(days=7)), ctx)
        )
        self.assertFalse(
            rule.matches(
                event("after", "philadelphia", WEDNESDAY + timedelta(days=7, seconds=1)),
                ctx,
            )
        )

    def test_price_under_needs_an_available_cheap_listing(self):
        inventory = Inventory(
            [
                Listing("b1", 3500, 10),
                Listing("b2", 6500, 4),
                Listing("b3", 2000, 0),
                Listing("b3", 9000, 2),
                Listing("b4", 5000, 5),
            ]
        )
        ctx = context(PAT, WEDNESDAY, inventory)
        rule = price_under(5000)
        self.assertTrue(rule.matches(event("b1", "trenton", at(11, 20, 19)), ctx))
        self.assertFalse(rule.matches(event("b2", "trenton", at(11, 20, 19)), ctx))
        self.assertFalse(
            rule.matches(event("b3", "trenton", at(11, 20, 19)), ctx),
            "the only ticket under $50 is sold out",
        )
        self.assertFalse(
            rule.matches(event("b4", "trenton", at(11, 20, 19)), ctx),
            "price_under must be strictly below cents",
        )
        self.assertFalse(rule.matches(event("b5", "trenton", at(11, 20, 19)), ctx))

    def test_combinators(self):
        inventory = Inventory(
            [Listing("d1", 2000, 5), Listing("d2", 8000, 5), Listing("d3", 9000, 5)]
        )
        ctx = context(PAT, WEDNESDAY, inventory)
        soon = event("d1", "trenton", at(11, 13, 19))
        weekend = event("d2", "trenton", at(11, 14, 20))
        later = event("d3", "trenton", at(12, 1, 19))
        soon_and_cheap = all_of(within_days(7), price_under(5000))
        self.assertTrue(soon_and_cheap.matches(soon, ctx))
        self.assertFalse(soon_and_cheap.matches(weekend, ctx))
        self.assertFalse(soon_and_cheap.matches(later, ctx))
        weekend_or_cheap = any_of(this_weekend(), price_under(5000))
        self.assertTrue(weekend_or_cheap.matches(weekend, ctx))
        self.assertTrue(weekend_or_cheap.matches(soon, ctx))
        self.assertFalse(weekend_or_cheap.matches(later, ctx))

    def test_combinators_empty_order_independent_and_nested_custom(self):
        inventory = Inventory([Listing("c1", 2000, 5)])
        ctx = context(PAT, WEDNESDAY, inventory)
        jazz = event("c1", "camden", at(11, 20, 19), name="Sunset Jazz")

        self.assertTrue(all_of().matches(jazz, ctx))
        self.assertFalse(any_of().matches(jazz, ctx))

        # Order-independent conjunction: False followed by True must stay False
        false_then_true = all_of(within_days(1), price_under(5000))
        self.assertFalse(false_then_true.matches(jazz, ctx))

        nested = all_of(
            any_of(within_miles(5), in_metro_area()),
            CustomNameRule("jazz"),
            price_under(5000),
        )
        self.assertTrue(nested.matches(jazz, ctx))
        self.assertFalse(nested.matches(jazz, context(SAM, WEDNESDAY, inventory)))

    def test_next_tier_when_the_first_is_empty(self):
        events = [
            event("e1", "trenton", at(11, 17, 19)),
            event("e2", "princeton", at(11, 15, 15)),
            event("e3", "new-york", at(11, 14, 20)),
        ]
        recommender = Recommender(events, with_tickets(events), LOCATIONS)
        campaign = Campaign("close-first", [within_miles(20), within_miles(60)], 3)
        self.assertEqual(
            ["e2", "e1"], list(recommender.recommend(PAT, campaign, WEDNESDAY))
        )

    def test_limit_applied_after_tier_matching_and_tie_breaking(self):
        events = [
            event("early-far-1", "boston", at(11, 12, 18)),
            event("early-far-2", "washington", at(11, 12, 19)),
            event("match-b", "philadelphia", at(11, 15, 20)),
            event("match-a", "philadelphia", at(11, 15, 20)),
            event("match-c", "trenton", at(11, 16, 20)),
        ]
        recommender = Recommender(events, with_tickets(events), LOCATIONS)
        campaign = Campaign("local", [within_miles(50), within_days(30)], 2)
        self.assertEqual(
            ["match-a", "match-b"],
            recommender.recommend(PAT, campaign, WEDNESDAY),
        )

    def test_recommender_filters_past_and_sold_out_and_handles_empty(self):
        events = [
            event("past", "philadelphia", WEDNESDAY - timedelta(minutes=1)),
            event("sold-out", "philadelphia", WEDNESDAY + timedelta(hours=2)),
            event("at-now", "philadelphia", WEDNESDAY),
        ]
        inventory = Inventory(
            [
                Listing("past", 1000, 5),
                Listing("sold-out", 1000, 0),
                Listing("at-now", 1000, 1),
            ]
        )
        recommender = Recommender(events, inventory, LOCATIONS)
        campaign = Campaign("any", [within_days(10)], 5)
        self.assertEqual(["at-now"], recommender.recommend(PAT, campaign, WEDNESDAY))

        empty_rec = Recommender(
            [event("sold-out", "philadelphia", WEDNESDAY + timedelta(hours=2))],
            Inventory([Listing("sold-out", 1000, 0)]),
            LOCATIONS,
        )
        self.assertEqual([], empty_rec.recommend(PAT, campaign, WEDNESDAY))

    def test_last_resort_when_nothing_matches(self):
        events = [
            event("f1", "new-york", at(11, 12, 20)),
            event("f2", "philadelphia", at(11, 13, 19)),
            event("f3", "washington", at(11, 14, 18)),
        ]
        recommender = Recommender(events, with_tickets(events), LOCATIONS)
        campaign = Campaign("very-close", [within_miles(25)], 2)
        self.assertEqual(
            ["f1", "f2"],
            list(recommender.recommend(SAM, campaign, WEDNESDAY)),
            "no event is within 25 miles, so the soonest events come back",
        )
        self.assertEqual(
            ["f1", "f2"],
            list(recommender.recommend(Customer("no-signal"), campaign, WEDNESDAY)),
        )

    def test_readme_example_and_shared_campaign_across_customers(self):
        locations = LocationService(
            {
                "philadelphia": Coordinates(39.9526, -75.1652),
                "camden": Coordinates(39.9259, -75.1196),
            },
            [("philadelphia", "camden")],
        )
        events = [
            Event(
                "e1",
                "Jazz by the River",
                "camden",
                datetime(2026, 11, 8, 20, tzinfo=UTC),
            )
        ]
        recommender = Recommender(events, Inventory([Listing("e1", 3500, 12)]), locations)
        nearby = any_of(within_miles(100), in_metro_area())
        weekend = Campaign(
            "this-weekend",
            [all_of(this_weekend(), nearby), all_of(within_days(30), nearby)],
            5,
        )
        pat = Customer("pat", home_city="philadelphia")
        now = datetime(2026, 11, 5, 9, tzinfo=UTC)
        self.assertEqual(["e1"], recommender.recommend(pat, weekend, now))
        # Reusing the same campaign/rules for a distant customer falls back cleanly
        self.assertEqual(["e1"], recommender.recommend(SAM, weekend, now))


if __name__ == "__main__":
    unittest.main()
