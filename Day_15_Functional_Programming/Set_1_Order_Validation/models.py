from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Callable, Generic, TypeVar

T = TypeVar("T")
U = TypeVar("U")
E = TypeVar("E")


@dataclass(frozen=True)
class Order:
    """Represents an e-commerce customer order."""

    order_id: str
    amount: float
    pincode: str
    in_stock: bool
    coupon_expiry: datetime | None  # Timezone-aware datetime if a coupon is applied
    payment_mode: str
    state: str


@dataclass(frozen=True)
class Result(Generic[T, E]):
    """Explicit success/failure container replacing silent None returns."""

    value: T | None = None
    error: E | None = None

    @property
    def is_ok(self) -> bool:
        return self.error is None

    @classmethod
    def ok(cls, value: T) -> Result[T, E]:
        return cls(value=value, error=None)

    @classmethod
    def fail(cls, error: E) -> Result[T, E]:
        return cls(value=None, error=error)

    def map(self, fn: Callable[[T], U]) -> Result[U, E]:
        if not self.is_ok or self.value is None:
            return Result.fail(self.error)  # type: ignore[arg-type]
        return Result.ok(fn(self.value))

    def unwrap_or(self, default: T) -> T:
        return self.value if (self.is_ok and self.value is not None) else default