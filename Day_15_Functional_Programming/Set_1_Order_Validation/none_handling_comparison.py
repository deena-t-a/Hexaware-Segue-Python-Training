from __future__ import annotations

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from models import Order, Result
from pipeline import TAX_CALCULATORS, find_order_by_id

# ===========================================================================
# BEFORE: Anti-patterns with silent None returns and implicit fallbacks
# ===========================================================================


def legacy_calculate_tax(amount: float, state: str) -> float | None:
    """ANTI-PATTERN: Silently returns None on invalid inputs or unknown states."""
    rates = {"TN": 0.18, "KA": 0.18, "MH": 0.12}
    if amount > 0:
        if state in rates:
            return round(amount * rates[state], 2)
    # Implicitly returns None when amount <= 0 OR state is missing!
    # Callers cannot tell why it failed and risk TypeError on `amount + tax`.
    return None


def legacy_check_coupon(order: Order) -> bool | None:
    """ANTI-PATTERN: Returns None when no coupon is present, risking falsy bugs."""
    if order.coupon_expiry:
        now = datetime.now(ZoneInfo("Asia/Kolkata"))
        return order.coupon_expiry >= now
    return None  # Silent None instead of explicit boolean/guard clause


# ===========================================================================
# AFTER: Guard clauses, explicit Result[T, E] wrapper, and walrus operator
# ===========================================================================


def safe_calculate_payable(order: Order) -> Result[float, str]:
    """CLEAN: Uses early guard clauses and returns a typed Result[float, str]."""
    if order.amount <= 0:
        return Result.fail(f"Invalid amount ({order.amount}) for order {order.order_id}")

    calculator = TAX_CALCULATORS.get(order.state.upper())
    if calculator is None:
        return Result.fail(f"No tax configuration for state '{order.state}'")

    return calculator(order.amount).map(lambda tax: round(order.amount + tax, 2))


def safe_is_coupon_valid(order: Order) -> bool:
    """CLEAN: Guard clause immediately handles None without silent propagation."""
    if order.coupon_expiry is None:
        return True
    if order.coupon_expiry.tzinfo is None:
        raise ValueError("coupon_expiry must be timezone-aware")
    now = datetime.now(ZoneInfo("Asia/Kolkata"))
    return order.coupon_expiry >= now


if __name__ == "__main__":
    ist = ZoneInfo("Asia/Kolkata")
    orders = [
        Order("ORD-201", 1000.0, "600001", True, None, "UPI", "TN"),
        Order("ORD-202", 1000.0, "110001", True, datetime.now(ist) + timedelta(days=1), "UPI", "DL"),
    ]

    print("--- BEFORE (Silent None) ---")
    for o in orders:
        tax = legacy_calculate_tax(o.amount, o.state)
        coupon_status = legacy_check_coupon(o)
        print(f"{o.order_id}: tax={tax!r}, coupon_status={coupon_status!r}")

    print("\n--- AFTER (Guard Clauses + Result + Walrus Operator) ---")
    for oid in ("ORD-201", "ORD-202", "ORD-404"):
        if (order := find_order_by_id(orders, oid)) is not None:
            res = safe_calculate_payable(order)
            if res.is_ok:
                print(
                    f"{order.order_id}: Payable=₹{res.value:.2f}, "
                    f"CouponValid={safe_is_coupon_valid(order)}"
                )
            else:
                print(f"{order.order_id}: Rejected -> {res.error}")
        else:
            print(f"{oid}: Not found in order repository.")