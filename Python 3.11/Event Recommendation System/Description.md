# Event Recommendation System (SeatScout)

- **Source:** [LeetCode – Event Recommendation System](https://leetcode.com/project/?detail=event-campaigns)
- **Language:** Python 3.11
- **Mode:** Debugging
- **Time Limit:** 60 min
- **AI Agent:** Allowed

## Background

SeatScout builds event recommendation campaigns from small, reusable rules. Since a rewrite, the rules misbehave:

- Shared locations are ignored in favor of the home city.
- "This weekend" never shows Sunday events.
- Sold-out tickets count as "Under $50".
- Customers receive each other's nearby events.
- Some customers get no recommendations at all.

## Task

Fix the rules and the recommender so every rule matches its definition, rules stay correct when combined or reused, and results follow the campaign's tiers, limit, and fallback.

## What This Problem Tests

- AI collaboration: directing and verifying an agent
- Debugging against written requirements
- Composable design and stateless rules
- Time windows and boundary values
