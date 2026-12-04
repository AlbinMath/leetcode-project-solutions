from dataclasses import dataclass


@dataclass
class Product:
    id: str
    name: str
    priceCents: int


@dataclass
class CatalogProduct(Product):
    cartQuantity: int


@dataclass
class CartItem(Product):
    quantity: int
    lineTotalCents: int


@dataclass
class CartSnapshot:
    products: list[CatalogProduct]
    items: list[CartItem]
    totalQuantity: int
    totalPriceCents: int
    empty: bool
