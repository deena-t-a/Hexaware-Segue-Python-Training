
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from functools import total_ordering
from typing import Generic, Iterator, TypeVar


@total_ordering
@dataclass
class Product:
    sku: str
    name: str
    category: str
    stock: int
    reorder_threshold: int = 10

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Product):
            return NotImplemented
        return (self.category, -self.stock, self.name, self.sku) == (
            other.category,
            -other.stock,
            other.name,
            other.sku,
        )

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Product):
            return NotImplemented
        return (self.category, -self.stock, self.name, self.sku) < (
            other.category,
            -other.stock,
            other.name,
            other.sku,
        )


@dataclass
class Supplier:
    supplier_id: str
    name: str
    lead_time_days: int


T = TypeVar("T")


class Repository(Generic[T]):
    """Generic in-memory repository supporting item storage and iteration."""

    def __init__(self) -> None:
        self._items: dict[str, T] = {}

    def save(self, key: str, item: T) -> None:
        self._items[key] = item

    def get(self, key: str) -> T | None:
        return self._items.get(key)

    def delete(self, key: str) -> bool:
        return self._items.pop(key, None) is not None

    def all(self) -> list[T]:
        return list(self._items.values())

    def __iter__(self) -> Iterator[T]:
        return iter(self._items.values())

    def __len__(self) -> int:
        return len(self._items)


class RetailInventoryManager:
    """Manages stock by SKU with O(1) lookup, sorting, alerts, and recent activity."""

    def __init__(self, activity_limit: int = 10) -> None:
        self._stock_by_sku: dict[str, Product] = {}
        self._activity_log: deque[str] = deque(maxlen=activity_limit)

    def _log(self, message: str) -> None:
        self._activity_log.append(message)

    def add_product(self, product: Product) -> None:
        if product.sku in self._stock_by_sku:
            raise ValueError(f"SKU '{product.sku}' already exists. Use update_stock instead.")
        self._stock_by_sku[product.sku] = product
        self._log(f"ADD {product.sku} ({product.name}) qty={product.stock}")

    def update_stock(self, sku: str, delta: int) -> Product:
        if sku not in self._stock_by_sku:
            raise KeyError(f"SKU '{sku}' not found.")
        product = self._stock_by_sku[sku]
        new_stock = product.stock + delta
        if new_stock < 0:
            raise ValueError(f"Insufficient stock for {sku}: current={product.stock}, delta={delta}")
        product.stock = new_stock
        self._log(f"UPDATE {sku} delta={delta:+d} -> stock={product.stock}")
        return product

    def remove_product(self, sku: str) -> Product:
        if sku not in self._stock_by_sku:
            raise KeyError(f"SKU '{sku}' not found.")
        removed = self._stock_by_sku.pop(sku)
        self._log(f"REMOVE {sku} ({removed.name})")
        return removed

    def get_by_sku(self, sku: str) -> Product | None:
        return self._stock_by_sku.get(sku)

    def low_stock_alerts(self) -> list[Product]:
        return [p for p in self._stock_by_sku.values() if p.stock <= p.reorder_threshold]

    def sorted_by_tuple_key(self) -> list[Product]:
        # Sort by category asc, stock desc (-p.stock), then name asc
        return sorted(
            self._stock_by_sku.values(),
            key=lambda p: (p.category.lower(), -p.stock, p.name.lower()),
        )

    def sorted_via_total_ordering(self) -> list[Product]:
        return sorted(self._stock_by_sku.values())

    def recent_activity(self) -> list[str]:
        return list(self._activity_log)


def demonstrate_integer_caching_and_identity() -> None:
    print("\n--- Integer Caching & `is` vs `==` ---")
    # CPython pre-allocates small integers (-5 to 256)
    a = 200
    b = 200
    print(f"a=200, b=200 -> a == b: {a == b}, a is b: {a is b}")

    # Larger integers created separately may be distinct objects in memory
    x = int("10000")
    y = int("10000")
    print(f"x=int('10000'), y=int('10000') -> x == y: {x == y}, x is y: {x is y}")


def run_demo() -> None:
    mgr = RetailInventoryManager(activity_limit=10)

    initial_products = [
        Product("SKU-101", "Wireless Mouse", "Electronics", 25, 10),
        Product("SKU-102", "USB-C Cable", "Electronics", 6, 15),
        Product("SKU-103", "Mechanical Keyboard", "Electronics", 25, 8),
        Product("SKU-201", "Ceramic Mug", "Home", 40, 12),
        Product("SKU-202", "Desk Lamp", "Home", 4, 5),
        Product("SKU-301", "Notebook A5", "Stationery", 18, 10),
    ]

    for item in initial_products:
        mgr.add_product(item)

    mgr.update_stock("SKU-102", +6)   # 6 -> 12 (still below reorder_threshold=15)
    mgr.update_stock("SKU-201", -32)  # 40 -> 8 (below reorder_threshold=12)
    mgr.add_product(Product("SKU-302", "Gel Pen Pack", "Stationery", 5, 10))
    mgr.remove_product("SKU-103")

    # Push extra movements to verify deque(maxlen=10) keeps only the last 10 entries
    for idx in range(1, 5):
        mgr.update_stock("SKU-301", -1 if idx % 2 else +1)

    print("--- Sorted by Tuple Key (category asc, stock desc, name asc) ---")
    for p in mgr.sorted_by_tuple_key():
        print(f"  {p.category:<12} | stock={p.stock:>3} | {p.name:<20} ({p.sku})")

    print("\n--- Sorted via @total_ordering ---")
    for p in mgr.sorted_via_total_ordering():
        print(f"  {p.category:<12} | stock={p.stock:>3} | {p.name:<20} ({p.sku})")

    print("\n--- Low-Stock Alerts (stock <= threshold) ---")
    for p in mgr.low_stock_alerts():
        print(f"  ALERT: {p.sku} - {p.name}: stock={p.stock} (threshold={p.reorder_threshold})")

    print("\n--- Recent Activity Log (Last 10 Movements) ---")
    for entry in mgr.recent_activity():
        print(f"  {entry}")

    # Generic Repository[T] for Product and Supplier
    product_repo: Repository[Product] = Repository()
    supplier_repo: Repository[Supplier] = Repository()

    for p in mgr.sorted_by_tuple_key():
        product_repo.save(p.sku, p)

    supplier_repo.save("SUP-1", Supplier("SUP-1", "Apex Distributors", 4))
    supplier_repo.save("SUP-2", Supplier("SUP-2", "Nova Wholesale", 7))

    print("\n--- Generic Repository[T] Iteration ---")
    print(f"Products in repo ({len(product_repo)}): {[p.sku for p in product_repo]}")
    print(f"Suppliers in repo ({len(supplier_repo)}): {[s.name for s in supplier_repo]}")

    demonstrate_integer_caching_and_identity()


if __name__ == "__main__":
    run_demo()