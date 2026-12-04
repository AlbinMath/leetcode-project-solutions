"""Data types and services that campaign rules work with."""

from __future__ import annotations

import math
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import datetime
from typing import Protocol

EARTH_RADIUS_MILES = 3958.8


@dataclass(frozen=True)
class Coordinates:
    latitude: float
    longitude: float


@dataclass(frozen=True)
class Customer:
    id: str
    home_city: str | None = None
    location: Coordinates | None = None


@dataclass(frozen=True)
class Event:
    id: str
    name: str
    city: str
    starts_at: datetime


@dataclass(frozen=True)
class Listing:
    event_id: str
    price_cents: int
    quantity: int


class Inventory:
    """Ticket listings, looked up by event."""

    def __init__(self, listings: Iterable[Listing] = ()) -> None:
        self._by_event: dict[str, list[Listing]] = {}
        for listing in listings:
            self._by_event.setdefault(listing.event_id, []).append(listing)

    def listings_for(self, event_id: str) -> list[Listing]:
        return list(self._by_event.get(event_id, ()))


class LocationService:
    """City coordinates and which cities are adjacent to each other."""

    def __init__(
        self,
        cities: dict[str, Coordinates],
        adjacent: Iterable[tuple[str, str]] = (),
    ) -> None:
        self._cities = dict(cities)
        self._adjacent: dict[str, set[str]] = {}
        for first, second in adjacent:
            self._adjacent.setdefault(first, set()).add(second)
            self._adjacent.setdefault(second, set()).add(first)

    def coordinates_of(self, city: str) -> Coordinates | None:
        return self._cities.get(city)

    def adjacent_cities(self, city: str) -> frozenset[str]:
        return frozenset(self._adjacent.get(city, ()))

    def distance_miles(self, origin: Coordinates, target: Coordinates) -> float:
        """Great-circle distance between two points."""
        lat1 = math.radians(origin.latitude)
        lat2 = math.radians(target.latitude)
        dlat = lat2 - lat1
        dlon = math.radians(target.longitude - origin.longitude)
        h = (
            math.sin(dlat / 2) ** 2
            + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
        )
        # Roundoff can move the haversine outside its mathematical [0, 1] range.
        h = min(1.0, max(0.0, h))
        return 2 * EARTH_RADIUS_MILES * math.atan2(math.sqrt(h), math.sqrt(1 - h))


@dataclass(frozen=True)
class RecommendationContext:
    """What a rule may consult about the customer it is evaluated for."""

    customer: Customer
    now: datetime
    locations: LocationService
    inventory: Inventory


class Rule(Protocol):
    def matches(self, event: Event, context: RecommendationContext) -> bool: ...


@dataclass(frozen=True)
class Campaign:
    """A named campaign: tiers of rules tried in order, and a result limit."""

    name: str
    tiers: Sequence[Rule]
    limit: int

    def __post_init__(self) -> None:
        object.__setattr__(self, "tiers", tuple(self.tiers))
