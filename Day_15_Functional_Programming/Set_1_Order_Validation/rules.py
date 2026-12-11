from __future__ import annotations

from datetime import datetime
from functools import partial
from typing import Callable
from zoneinfo import ZoneInfo

from models import Order, Result

Rule = Callable[[Order], bool]


# ---------------------------------------------------------------------------
# Task 1: Five validation rules expressed as small callables
# (Demonstrating lambdas, callable classes, and bound methods)
# ---------------------------------------------------------------------------

# 1. Lambda callable: Amount must be strictly positive
is_amount_positive: Rule = lambda order: order.amount > 0


# 2. Callable class: Validates 6-digit Indian pincodes starting with allowed prefixes
class PincodeValidator:
    """Callable class checking pincode format and serviceable prefix."""

    def __init__(self, allowed_prefixes: tuple[str, ...]) -> None:
        self.allowed_prefixes = allowed_prefixes

    def __call__(self, order: Order) -> bool:
        return (
            len(order.pincode) == 6
            and order.pincode.isdigit()
            and order.pincode.startswith(self.allowed_prefixes)
        )


# 3. Lambda callable: Item stock must be available
is_stock_available: Rule = lambda order: order.in_stock


# 4. Callable class with zoneinfo: Coupon (if present) must not be expired
class CouponValidityChecker:
    """Callable class validating timezone-aware coupon expiration timestamps."""

    def __init__(self, tz_name: str = "Asia/Kolkata") -> None:
        self.tz = ZoneInfo(tz_name)

    def __call__(self, order: Order) -> bool:
        if order.coupon_expiry is None:
            return True  # Guard clause: no coupon applied counts as valid
        if order.coupon_expiry.tzinfo is None:
            raise ValueError(
                f"Order {order.order_id}: coupon_expiry must be timezone-aware."
            )
        now = datetime.now(self.tz)
        return order.coupon_expiry.astimezone(self.tz) >= now


# 5. Bound method callable: Payment mode must be in the merchant's allowed set
class PaymentPolicy:
    """Encapsulates allowed payment modes and exposes a bound validation method."""

    def __init__(self, allowed_modes: set[str]) -> None:
        self.allowed_modes = {mode.upper() for mode in allowed_modes}

    def is_allowed(self, order: Order) -> bool:
        return order.payment_mode.upper() in self.allowed_modes


# ---------------------------------------------------------------------------
# Task 2: Functional combinators (and_, or_, negate)
# ---------------------------------------------------------------------------


def and_(*rules: Rule) -> Rule:
    """Return a rule that passes only if every supplied rule passes."""
    if not rules:
        raise ValueError("and_() requires at least one rule.")
    return lambda order: all(rule(order) for rule in rules)


def or_(*rules: Rule) -> Rule:
    """Return a rule that passes if at least one supplied rule passes."""
    if not rules:
        raise ValueError("or_() requires at least one rule.")
    return lambda order: any(rule(order) for rule in rules)


def negate(rule: Rule) -> Rule:
    """Return a rule that inverts the boolean outcome of the given rule."""
    return lambda order: not rule(order)


# ---------------------------------------------------------------------------
# Task 4: Tax calculators built with functools.partial
# ---------------------------------------------------------------------------


def calculate_tax(amount: float, *, rate: float, surcharge: float = 0.0) -> Result[float, str]:
    """Compute tax for a positive order amount, returning a Result wrapper."""
    if amount <= 0:
        return Result.fail(f"Cannot compute tax on non-positive amount: {amount}")
    tax = round((amount * rate) + surcharge, 2)
    return Result.ok(tax)


# State-specific tax calculators derived via functools.partial
tn_tax_calculator = partial(calculate_tax, rate=0.18, surcharge=0.0)    # Tamil Nadu (18% GST)
ka_tax_calculator = partial(calculate_tax, rate=0.18, surcharge=15.0)   # Karnataka (18% + ₹15 cess)
mh_tax_calculator = partial(calculate_tax, rate=0.12, surcharge=10.0)   # Maharashtra (12% + ₹10 fee)