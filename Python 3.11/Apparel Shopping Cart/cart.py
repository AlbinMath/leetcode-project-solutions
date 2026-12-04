from models import CartItem
from models import CartSnapshot
from models import CatalogProduct
from models import Product


class ShoppingCart:
    def __init__(self, products: list[Product]):
        self._products: list[Product] = [
            Product(id=p.id, name=p.name, priceCents=int(p.priceCents))
            for p in products
        ]
        self._by_id: dict[str, Product] = {p.id: p for p in self._products}
        self._lines: dict[str, int] = {}

    def addLine(self, productId: str) -> None:
        if productId not in self._by_id:
            raise KeyError(productId)
        self._lines[productId] = self._lines.get(productId, 0) + 1

    def updateLine(self, productId: str, quantity: int) -> None:
        if productId not in self._by_id:
            raise KeyError(productId)
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity < 0:
            raise ValueError(f"Invalid quantity: {quantity!r}")
        if quantity == 0:
            self._lines.pop(productId, None)
        else:
            self._lines[productId] = quantity

    def snapshot(self) -> CartSnapshot:
        catalog_products = [
            CatalogProduct(
                id=product.id,
                name=product.name,
                priceCents=product.priceCents,
                cartQuantity=self._lines.get(product.id, 0),
            )
            for product in self._products
        ]

        items: list[CartItem] = []
        total_quantity = 0
        total_price_cents = 0

        for product_id, quantity in self._lines.items():
            product = self._by_id[product_id]
            line_total = product.priceCents * quantity
            items.append(
                CartItem(
                    id=product.id,
                    name=product.name,
                    priceCents=product.priceCents,
                    quantity=quantity,
                    lineTotalCents=line_total,
                )
            )
            total_quantity += quantity
            total_price_cents += line_total

        return CartSnapshot(
            products=catalog_products,
            items=items,
            totalQuantity=total_quantity,
            totalPriceCents=total_price_cents,
            empty=(len(items) == 0),
        )