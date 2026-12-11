# Collection Selection Note – Set 2: Retail Inventory Manager

## Overview

Each data structure in the Retail Inventory Manager is selected to match the access pattern, ordering requirement, or capacity constraint of its corresponding task.

## Requirement-by-Requirement Collection Choices

1. **Stock Lookup, Add, Update, and Remove by SKU (`dict[str, Product]`)**
   * **Chosen Collection:** Python `dict` keyed by `sku` (`str`) with `Product` values.
   * **Reason:** Provides $O(1)$ average-time lookup, insertion, quantity updates, and deletion by unique SKU without scanning the full catalog.

2. **Multi-Field Sorting & Natural Ordering (`list` via `sorted()`, `tuple` key, and `@total_ordering`)**
   * **Chosen Collection / Mechanism:** `sorted()` returning a `list[Product]` with a `tuple` sort key `(category.lower(), -stock, name.lower())`, alongside `@functools.total_ordering` on `Product`.
   * **Reason:** Tuples compare elements lexicographically from left to right, enabling ascending category, descending stock count (`-stock`), and ascending product name in a single key; `@total_ordering` fills in the remaining rich comparison methods (`<=`, `>`, `>=`) from `__eq__` and `__lt__`.

3. **Low-Stock Reorder Alerts (`list` comprehension / filtered sequence)**
   * **Chosen Collection:** `list[Product]` filtered where `stock <= reorder_threshold`.
   * **Reason:** Preserves insertion/iteration order of items needing replenishment and makes it straightforward to iterate, count, or pass alerts to downstream reporting.

4. **Recent Activity Log of Last 10 Stock Movements (`collections.deque(maxlen=10)`)**
   * **Chosen Collection:** Bounded `collections.deque` with `maxlen=10`.
   * **Reason:** Appending at the right end runs in $O(1)$ time and automatically evicts the oldest movement from the left once 10 entries are stored.

5. **Generic Repository & Iteration (`Repository[T]` backed by `dict[str, T]` + Iterator Protocol)**
   * **Chosen Collection / Pattern:** Generic `Repository[T]` (`Generic[T]` and `TypeVar("T")`) storing items in `dict[str, T]` and implementing `__iter__` (and `__len__`).
   * **Reason:** Keeps storage keyed by identifier across distinct entity types (`Product` and `Supplier`) while exposing clean iteration via `for` loops.