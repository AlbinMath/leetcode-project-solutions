
# SeatScout: composable event campaigns

---

## What you should know

Mode: Debugging.

This is an **AI Coding** task: you work with a coding agent, and how you direct and verify its changes is part of the assessment.

Suggested Time: Up to 60 minutes

Use Python 3.11 with the standard library. The visible tests need no pip installation.

You will need a working knowledge of:

- Small objects that share one interface and are combined into larger ones
- `datetime` and `timedelta` arithmetic in UTC
- Testing boundary values

---

## Scenario

SeatScout, a ticket marketplace, sends recommendation campaigns such as "Near you", "This weekend" and "Under $50". A campaign is not code: it is a list of tiers, and each tier is a rule built from small reusable rules, so marketing can create a campaign by combining rules without touching the recommender. Analytics found that customers engage most with events within 100 miles of home, with tickets under $50, and with events this weekend or in the next 30 days, and that campaigns returning any relevant events perform better than campaigns returning none.

Since the rules were rewritten, product has reported these problems:

- Customers who share their exact location still get events around their home city.
- "This weekend" never shows Sunday events.
- "Under $50" highlights events whose cheap tickets are sold out.
- When one campaign goes out to many customers, later customers get the first customer's nearby events.
- Some customers get no recommendations at all, although upcoming events have tickets.

Fix the rules and the recommender in `campaigns.py` so they follow the requirements below. Keep the design composable: a campaign is a combination of rules, and the recommender treats every campaign and every customer the same way.

---

## Files

Edit `campaigns.py` and `REFLECTION.essay`. `models.py` holds the data types and services the rules use; it is fixed. Keep the public names and signatures listed below. You may add helper modules and your own tests.

---

## Public API

```text
models.py (fixed)
  Coordinates(latitude: float, longitude: float)
  Customer(id: str, home_city: str | None = None, location: Coordinates | None = None)
  Event(id: str, name: str, city: str, starts_at: datetime)
  Listing(event_id: str, price_cents: int, quantity: int)
  Inventory(listings: Iterable[Listing] = ())
      .listings_for(event_id) -> list[Listing]
  LocationService(cities: dict[str, Coordinates], adjacent: Iterable[tuple[str, str]] = ())
      .coordinates_of(city) -> Coordinates | None
      .adjacent_cities(city) -> frozenset[str]
      .distance_miles(origin, target) -> float
  RecommendationContext(customer, now, locations, inventory)
  Rule: any object with matches(event, context) -> bool
  Campaign(name: str, tiers: Sequence[Rule], limit: int)

campaigns.py (yours)
  within_miles(miles: float) -> Rule
  in_metro_area() -> Rule
  price_under(cents: int) -> Rule
  this_weekend() -> Rule
  within_days(days: int) -> Rule
  all_of(*rules: Rule) -> Rule
  any_of(*rules: Rule) -> Rule
  Recommender(events: Iterable[Event], inventory: Inventory, locations: LocationService)
      .recommend(customer: Customer, campaign: Campaign, now: datetime) -> list[str]
```

The model classes are frozen dataclasses. A rule is evaluated with `rule.matches(event, context)`, where the context carries the customer, the current time `now`, the location service and the inventory.

---

## Requirements

### 1. Data

- Every `datetime` is timezone-aware UTC. Weeks run from Monday to Sunday.
- Prices are integer cents. A listing with `quantity` 0 is sold out.
- City names are exact strings. `LocationService` knows the coordinates of some cities and which pairs of cities are adjacent; adjacency works in both directions.

### 2. Location rules

- A customer's origin is their `location` when it is set. Otherwise it is the coordinates of their `home_city`, when the location service knows that city. Otherwise the customer has no origin.
- `within_miles(miles)` matches an event when the customer has an origin, the event's city has coordinates, and `distance_miles(origin, city coordinates)` is at most `miles`.
- With no origin, or an event city without coordinates, `within_miles` does not match. It never raises for missing locations.
- `in_metro_area()` matches events in the customer's home city or in a city directly adjacent to it; adjacency is not transitive. It matches no event for a customer without a home city.

### 3. Time rules

- `within_days(days)` matches events that start no earlier than `now` and no later than `now` plus `days` × 24 hours. Both ends are included.
- `this_weekend()` matches events that start no earlier than `now`, at or after 00:00 on this weekend's Saturday, and before 00:00 on the Monday after it. On Saturday and Sunday this weekend is the one in progress; from Monday to Friday it is the coming one.

### 4. Price rule

- `price_under(cents)` matches an event that has at least one listing with `quantity` above 0 and `price_cents` strictly below `cents`.

### 5. Combining and reusing rules

- `all_of(*rules)` matches when every rule matches; with no rules it matches every event.
- `any_of(*rules)` matches when at least one rule matches; with no rules it matches no event.
- Combinators accept built-in rules, other combinators and rules written elsewhere (any object with `matches(event, context)`), nested to any depth.
- A rule's answer depends only on the event and the context it receives. The same rule object can serve many campaigns, many customers and many calls.

### 6. Recommendations

- `recommend` considers only eligible events: events that start no earlier than `now` and have at least one listing with `quantity` above 0.
- Eligible events are ordered by `starts_at`, then by `id`.
- Tiers are tried in order. The first tier that matches at least one eligible event gives the result: its matching events in that order, at most `campaign.limit` of them. Later tiers are not used.
- When no tier matches any eligible event, `recommend` returns the first `campaign.limit` eligible events, for every customer. The result is empty only when no event is eligible.
- Every campaign has at least one tier and a `limit` of at least 1.

---

## Implementation checklist

Each task is required.

1. Make the location rules follow the origin and metro-area definitions.
2. Make the time rules follow the weekend and next-days windows.
3. Make the price rule count only tickets a customer can buy.
4. Make combined and reused rules give every customer their own correct answer.
5. Make recommendations follow the tiers, the limit and the last resort.

---

## Running locally

Click **Run** in the IDE to run the public tests.

Some visible tests fail against the starter code. The visible tests cover part of the contract; your implementation must satisfy every rule above.

After completing the code, fill in each question's `answer` field in `REFLECTION.essay`. The questions ask you to explain your approach and discuss future changes; you do not need to implement those changes.

---

## Example

The values below describe a correct implementation.

```python
from datetime import UTC, datetime

from campaigns import Recommender, all_of, any_of, in_metro_area, this_weekend, within_days, within_miles
from models import Campaign, Coordinates, Customer, Event, Inventory, Listing, LocationService

locations = LocationService(
    {"philadelphia": Coordinates(39.9526, -75.1652), "camden": Coordinates(39.9259, -75.1196)},
    [("philadelphia", "camden")],
)
events = [Event("e1", "Jazz by the River", "camden", datetime(2026, 11, 8, 20, tzinfo=UTC))]
recommender = Recommender(events, Inventory([Listing("e1", 3500, 12)]), locations)

nearby = any_of(within_miles(100), in_metro_area())
weekend = Campaign("this-weekend", [all_of(this_weekend(), nearby), all_of(within_days(30), nearby)], 5)

pat = Customer("pat", home_city="philadelphia")
recommender.recommend(pat, weekend, datetime(2026, 11, 5, 9, tzinfo=UTC))  # ["e1"]
```
