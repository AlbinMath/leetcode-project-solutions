
# Apparel Shopping Cart

---

## What you should know

Mode: Completion.

Suggested Time: Up to 60 minutes

This version uses Python 3.11.

Complete the native cart-state component used by the supplied apparel storefront. The catalogue, browser rendering and HTTP transport are provided.

---

## Scenario

An apparel storefront needs a cart component behind its page. The catalogue, page rendering, and HTTP transport are already provided.

---

## Files

`models.py` supplies fixed types or infrastructure. The `web/` assets and native server are supplied. Public tests are editable; dependency declarations, interfaces, statements and supplied IDE scripts are read-only. Grading tests the native methods directly.

---

## Public API

Implement `cart.py`. Construct a cart with `ShoppingCart(products)`. Its operations are `addLine(productId), updateLine(productId, quantity), snapshot()`. All calls are sequential and use valid existing IDs and quantities; transport validation is supplied.

---

## Requirements

The ordered catalogue has at most 100 products. Each product has a unique ASCII `id`, a nonempty `name` and integer `priceCents` from 0 through 1,000,000. Every product starts at quantity zero. Equal names or prices do not make two products the same.

- Add increments the chosen product by one. A newly nonzero line goes at the end of the cart; an existing line keeps its position.
- Update sets an absolute integer quantity in 0–1,000,000. A positive update may create a line. Zero removes it, or does nothing when it is absent. Removing then re-adding a product places it last.
- Snapshot returns `products` in catalogue order and `items` in cart insertion order. Catalogue entries have `id`, `name`, `priceCents`, `cartQuantity`; cart entries have `id`, `name`, `priceCents`, `quantity`, `lineTotalCents`.
- `lineTotalCents` is price multiplied by quantity. `totalQuantity` sums quantities; `totalPriceCents` sums line totals. `empty` is true exactly when there are no cart lines. Empty totals are zero. Keep integer cents exact, including totals above 32-bit range.
- Copy caller-owned catalogue state. Returned snapshots and separate cart instances must not share mutable state; earlier snapshots remain unchanged after later calls. Immutable snapshots and detached mutable snapshots are both accepted.

Checkout, payment, stock, persistence and synchronization are outside this task.

---

## Implementation checklist

Implement add and update operations for cart lines. New lines go to the end of the cart, and setting a quantity to zero removes the line.
Snapshots list the catalogue in its original order and the cart in insertion order, with exact integer totals that may exceed 32-bit range. Every snapshot is independent, so later changes never affect it.

---

## Running locally

Click **Run** in the IDE to run the public tests.

For integer fields, the supplied HTTP adapter accepts JSON numbers whose exact mathematical values are integers in the stated range, including decimal and exponent notation (`1`, `1.0` and `1e0` are equivalent). Fractional values, booleans and quoted numbers are rejected before changing state.

Each cart receives at most 10,000 mutating calls (add or update). Quantities stay within 0–1,000,000: updates accept that range and add calls keep the result within it. Adding at quantity 999 produces 1000.

Answer the two short design and verification questions in `REFLECTION.essay`. You may add your own public tests.

### Optional: run the app yourself

**Run** does not need this. Run this command from the selected, flattened runtime workspace:

```bash
bash .theia/run_server.sh
```

Open port 8000 for the storefront (`PORT` overrides it). The UI becomes functional as you implement the methods; an incomplete starter may show a server error. The server uses its own synthetic three-product catalogue. `GET /api/state` returns the snapshot; `POST /api/action` accepts `{"action":"add","productId":"cap"}` or `{"action":"update","productId":"cap","quantity":3}`. Invalid actions return 400 without changing state.

---

## Example

Inside a program that imports the supplied API:

```python
cart = ShoppingCart([Product("p1", "Canvas Hat", 1250)])
cart.addLine("p1")
cart.updateLine("p1", 3)
print(cart.snapshot())
```

The resulting snapshot has this JSON representation:

```json
{
  "products": [
    {
      "id": "p1",
      "name": "Canvas Hat",
      "priceCents": 1250,
      "cartQuantity": 3
    }
  ],
  "items": [
    {
      "id": "p1",
      "name": "Canvas Hat",
      "priceCents": 1250,
      "quantity": 3,
      "lineTotalCents": 3750
    }
  ],
  "totalQuantity": 3,
  "totalPriceCents": 3750,
  "empty": false
}
```

With a second product `p2`, adding `p1`, then `p2`, removing `p1` with quantity zero and adding `p1` again produces item order `["p2", "p1"]`; catalogue order stays unchanged.
