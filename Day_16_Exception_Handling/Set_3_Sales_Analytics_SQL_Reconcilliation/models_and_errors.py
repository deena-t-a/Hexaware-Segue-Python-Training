"""Domain models and custom DataQualityError exception for sales analytics."""

from __future__ import annotations

from dataclasses import dataclass


class DataQualityError(Exception):
    """Raised when a sales record violates required data quality constraints (e.g., missing price)."""


@dataclass(frozen=True)
class SalesRecord:
    order_id: str
    order_date: str        # YYYY-MM-DD
    customer_id: str
    customer_name: str
    category: str
    region: str
    city: str
    quantity: int
    unit_price: float      # Guaranteed > 0 after validation

    @property
    def line_total(self) -> float:
        return round(self.quantity * self.unit_price, 2)

    @property
    def order_month(self) -> str:
        return self.order_date[:7]
