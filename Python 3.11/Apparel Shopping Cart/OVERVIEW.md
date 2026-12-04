
# Apparel Shopping Cart

## Background

An apparel storefront needs a cart component behind its page. The catalogue, page rendering, and HTTP transport are already provided.

## Task

Implement add and update operations for cart lines. New lines go to the end of the cart, and setting a quantity to zero removes the line.
Snapshots list the catalogue in its original order and the cart in insertion order, with exact integer totals that may exceed 32-bit range. Every snapshot is independent, so later changes never affect it.

## What This Problem Tests

- **State management** and ordered collections
- **Exact integer arithmetic** and overflow
- **Boundary conditions** for quantities
- **Data isolation** and immutable snapshots

---

## Next step

This page is a short overview. The full problem statement — detailed requirements, which files to edit, and how to run the tests — is in [README.md](./README.md). Read it before you start.
