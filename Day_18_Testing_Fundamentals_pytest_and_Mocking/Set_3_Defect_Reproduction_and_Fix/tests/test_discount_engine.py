from __future__ import annotations

import pytest

from discount_engine import (
    DiscountEngine,
    DiscountPolicy,
    InvalidDiscountError,
)


@pytest.fixture(autouse=True)
def reset_shared_discount_state():
    """Reset class-level coupon and loyalty tables before and after every test.

    Prevents state leakage when a test mutates DiscountPolicy.active_coupons or
    DiscountPolicy.loyalty_tier_rates, ensuring deterministic test isolation regardless
    of execution order.
    """
    original_coupons = dict(DiscountPolicy.active_coupons)
    original_tiers = dict(DiscountPolicy.loyalty_tier_rates)

    DiscountPolicy.active_coupons.clear()
    DiscountPolicy.active_coupons.update(original_coupons)

    DiscountPolicy.loyalty_tier_rates.clear()
    DiscountPolicy.loyalty_tier_rates.update(original_tiers)

    yield

    DiscountPolicy.active_coupons.clear()
    DiscountPolicy.active_coupons.update(original_coupons)

    DiscountPolicy.loyalty_tier_rates.clear()
    DiscountPolicy.loyalty_tier_rates.update(original_tiers)


def test_reproduces_double_discount_when_coupon_and_loyalty_used_together():
    """Defect reproduction: SAVE10 (10%) + SILVER (5%) = 15% on $100.00 (10000 cents)
    should yield a 1500-cent discount and 8500-cent total, not a double-applied discount.
    """
    engine = DiscountEngine()

    result = engine.calculate_total(
        subtotal_cents=10000,
        coupon_code="SAVE10",
        loyalty_tier="SILVER",
    )

    assert result["discount_cents"] == 1500
    assert result["final_total_cents"] == 8500


@pytest.mark.parametrize(
    "subtotal_cents,coupon_code,loyalty_tier,max_discount_rate,max_discount_cents,expected_discount,expected_total",
    [
        # Exact rate cap boundary: SAVE20 (20%) + PLATINUM (25%) = 45%, capped at 40% (max_discount_rate)
        (10000, "SAVE20", "PLATINUM", 0.40, None, 4000, 6000),
        # Just below rate cap: SAVE10 (10%) + GOLD (15%) = 25% <= 40%
        (10000, "SAVE10", "GOLD", 0.40, None, 2500, 7500),
        # Exact max_discount_cents cap boundary (2500 cents)
        (10000, "SAVE20", "GOLD", 0.40, 2500, 2500, 7500),
        # Just below max_discount_cents cap (2000 < 2500)
        (10000, "SAVE20", "NONE", 0.40, 2500, 2000, 8000),
        # Zero max_discount_cents cap boundary
        (5000, "SAVE10", "SILVER", 0.40, 0, 0, 5000),
    ],
)
def test_discount_cap_boundaries(
    subtotal_cents: int,
    coupon_code: str | None,
    loyalty_tier: str,
    max_discount_rate: float,
    max_discount_cents: int | None,
    expected_discount: int,
    expected_total: int,
):
    policy = DiscountPolicy(
        max_discount_rate=max_discount_rate,
        max_discount_cents=max_discount_cents,
    )
    engine = DiscountEngine(policy=policy)

    result = engine.calculate_total(
        subtotal_cents=subtotal_cents,
        coupon_code=coupon_code,
        loyalty_tier=loyalty_tier,
    )

    assert result["discount_cents"] == expected_discount
    assert result["final_total_cents"] == expected_total


def test_shared_state_mutation_is_isolated_by_autouse_fixture():
    """Verifies that mutating class-level coupons in one test does not leak into subsequent tests."""
    DiscountPolicy.active_coupons["PROMO30"] = 0.30
    engine = DiscountEngine()

    result = engine.calculate_total(subtotal_cents=10000, coupon_code="PROMO30")
    assert result["discount_cents"] == 3000
    assert result["final_total_cents"] == 7000


@pytest.mark.parametrize(
    "subtotal_cents,coupon_code,loyalty_tier,max_discount_cents",
    [
        (0, None, "NONE", None),
        (-500, "SAVE10", "NONE", None),
        (10000, "INVALID_CODE", "NONE", None),
        (10000, "   ", "NONE", None),
        (10000, None, "DIAMOND", None),
        (10000, "SAVE10", "NONE", -100),
    ],
)
def test_invalid_inputs_raise_invalid_discount_error(
    subtotal_cents: int,
    coupon_code: str | None,
    loyalty_tier: str,
    max_discount_cents: int | None,
):
    policy = DiscountPolicy(max_discount_cents=max_discount_cents)
    engine = DiscountEngine(policy=policy)

    with pytest.raises(InvalidDiscountError):
        engine.calculate_total(
            subtotal_cents=subtotal_cents,
            coupon_code=coupon_code,
            loyalty_tier=loyalty_tier,
        )
