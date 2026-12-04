"""Recommendation rules and the campaign recommender."""

from __future__ import annotations

from calendar import SATURDAY, SUNDAY
from collections.abc import Iterable
from datetime import datetime, timedelta
from itertools import islice

from models import (
    Campaign,
    Coordinates,
    Customer,
    Event,
    Inventory,
    LocationService,
    RecommendationContext,
    Rule,
)


# ---------------------------------------------------------------------------
# 1. Location rules
# ---------------------------------------------------------------------------


class WithinMiles:
    """Stateless rule matching events within ``miles`` of the customer's origin."""

    def __init__(self, miles: float) -> None:
        self.miles = miles

    def matches(self, event: Event, context: RecommendationContext) -> bool:
        origin = _origin(context.customer, context.locations)
        target = context.locations.coordinates_of(event.city)
        if origin is None or target is None:
            return False
        return context.locations.distance_miles(origin, target) <= self.miles


def _origin(customer: Customer, locations: LocationService) -> Coordinates | None:
    """Resolve customer origin: explicit GPS location first, else known home city."""
    if customer.location is not None:
        return customer.location
    if customer.home_city is not None:
        return locations.coordinates_of(customer.home_city)
    return None


class InMetroArea:
    """Matches events in the customer's home city or a directly adjacent city."""

    def matches(self, event: Event, context: RecommendationContext) -> bool:
        home = context.customer.home_city
        if home is None:
            return False
        return (
            event.city == home
            or event.city in context.locations.adjacent_cities(home)
        )


# ---------------------------------------------------------------------------
# 2. Time rules (all datetimes are timezone-aware UTC)
# ---------------------------------------------------------------------------


class ThisWeekend:
    """Matches upcoming events in [Saturday 00:00, Monday 00:00) for this weekend."""

    def matches(self, event: Event, context: RecommendationContext) -> bool:
        saturday = _weekend_start(context.now)
        monday = saturday + timedelta(days=2)
        return context.now <= event.starts_at and saturday <= event.starts_at < monday


def _weekend_start(now: datetime) -> datetime:
    midnight = now.replace(hour=0, minute=0, second=0, microsecond=0)
    if now.weekday() == SUNDAY:
        return midnight - timedelta(days=1)
    return midnight + timedelta(days=SATURDAY - now.weekday())


class WithinDays:
    """Matches events starting in the closed interval [now, now + days * 24h]."""

    def __init__(self, days: int) -> None:
        self.days = days

    def matches(self, event: Event, context: RecommendationContext) -> bool:
        return context.now <= event.starts_at <= context.now + timedelta(days=self.days)


# ---------------------------------------------------------------------------
# 3. Price rule
# ---------------------------------------------------------------------------


class PriceUnder:
    """Matches events with at least one in-stock listing strictly below ``cents``."""

    def __init__(self, cents: int) -> None:
        self.cents = cents

    def matches(self, event: Event, context: RecommendationContext) -> bool:
        return any(
            listing.quantity > 0 and listing.price_cents < self.cents
            for listing in context.inventory.listings_for(event.id)
        )


# ---------------------------------------------------------------------------
# Combinators & public rule constructors
# ---------------------------------------------------------------------------


class AllOf:
    """Conjunction combinator: True when all child rules match (vacuously True if empty)."""

    def __init__(self, rules: Iterable[Rule]) -> None:
        self.rules = tuple(rules)

    def matches(self, event: Event, context: RecommendationContext) -> bool:
        return all(rule.matches(event, context) for rule in self.rules)


class AnyOf:
    """Disjunction combinator: True when any child rule matches (False if empty)."""

    def __init__(self, rules: Iterable[Rule]) -> None:
        self.rules = tuple(rules)

    def matches(self, event: Event, context: RecommendationContext) -> bool:
        return any(rule.matches(event, context) for rule in self.rules)


def within_miles(miles: float) -> Rule:
    return WithinMiles(miles)


def in_metro_area() -> Rule:
    return InMetroArea()


def price_under(cents: int) -> Rule:
    return PriceUnder(cents)


def this_weekend() -> Rule:
    return ThisWeekend()


def within_days(days: int) -> Rule:
    return WithinDays(days)


def all_of(*rules: Rule) -> Rule:
    return AllOf(rules)


def any_of(*rules: Rule) -> Rule:
    return AnyOf(rules)


# ---------------------------------------------------------------------------
# Campaign Recommender
# ---------------------------------------------------------------------------


class Recommender:
    """Evaluates tiered campaign rules over eligible events with a universal fallback."""

    def __init__(
        self,
        events: Iterable[Event],
        inventory: Inventory,
        locations: LocationService,
    ) -> None:
        self._events = list(events)
        self._inventory = inventory
        self._locations = locations

    def recommend(
        self, customer: Customer, campaign: Campaign, now: datetime
    ) -> list[str]:
        context = RecommendationContext(customer, now, self._locations, self._inventory)
        eligible = sorted(
            (event for event in self._events if self._eligible(event, now)),
            key=lambda event: (event.starts_at, event.id),
        )
        for tier in campaign.tiers:
            matched = list(
                islice(
                    (event.id for event in eligible if tier.matches(event, context)),
                    campaign.limit,
                )
            )
            if matched:
                return matched
        return [event.id for event in eligible[: campaign.limit]]

    def _eligible(self, event: Event, now: datetime) -> bool:
        return event.starts_at >= now and any(
            listing.quantity > 0 for listing in self._inventory.listings_for(event.id)
        )
