
# SeatScout: composable event campaigns

## Background

SeatScout builds event recommendation campaigns from small, reusable rules. Since a rewrite, the rules misbehave:
- Shared locations are ignored in favor of the home city.
- "This weekend" never shows Sunday events.
- Sold-out tickets count as "Under $50".
- Customers receive each other's nearby events.
- Some customers get no recommendations at all.

## Task

Fix the rules and the recommender so every rule matches its definition, rules stay correct when combined or reused, and results follow the campaign's tiers, limit, and fallback.

This is an **AI Coding** task: you work with a coding agent, and how you direct and verify its changes is part of the assessment.

## What This Problem Tests

- **AI collaboration**: directing and verifying an agent
- **Debugging** against written requirements
- **Composable design** and stateless rules
- **Time windows** and boundary values

---

## Next step

This page is a short overview. The full problem statement — detailed requirements, which files to edit, and how to run the tests — is in [README.md](./README.md). Read it before you start.
