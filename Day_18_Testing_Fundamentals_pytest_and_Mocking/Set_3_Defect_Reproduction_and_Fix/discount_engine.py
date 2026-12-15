from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar


class InvalidDiscountError(ValueError):
    """Raised when discount inputs or calculated values are invalid."""


class DiscountCapExceededError(ValueError):
    """Raised when a discount violates policy constraints."""


@dataclass
class DiscountPolicy:
    max_discount_rate: float = 0.40
    max_discount_cents: int | None = None
    active_coupons: ClassVar[dict[str, float]] = {
        "SAVE10": 0.10,
        "SAVE20": 0.20,
        "HALF50": 0.50,
    }
    loyalty_tier_rates: ClassVar[dict[str, float]] = {
        "NONE": 0.0,
        "SILVER": 0.05,
        "GOLD": 0.15,
        "PLATINUM": 0.25,
    }


class DiscountEngine:
    """Calculates order totals with coupon and loyalty discounts, subject to a discount cap."""

    def __init__(self, policy: DiscountPolicy | None = None) -> None:
        self.policy = policy if policy is not None else DiscountPolicy()

    def calculate_total(
        self,
        subtotal_cents: int,
        coupon_code: str | None = None,
        loyalty_tier: str = "NONE",
    ) -> dict[str, int]:
        if subtotal_cents <= 0:
            raise InvalidDiscountError("Subtotal must be greater than zero.")

        coupon_rate = 0.0
        if coupon_code is not None:
            normalized_code = coupon_code.strip().upper()
            if not normalized_code or normalized_code not in DiscountPolicy.active_coupons:
                raise InvalidDiscountError(f"Unknown or invalid coupon code: {coupon_code!r}")
            coupon_rate = DiscountPolicy.active_coupons[normalized_code]

        normalized_tier = loyalty_tier.strip().upper() if loyalty_tier else "NONE"
        if normalized_tier not in DiscountPolicy.loyalty_tier_rates:
            raise InvalidDiscountError(f"Unknown loyalty tier: {loyalty_tier!r}")
        loyalty_rate = DiscountPolicy.loyalty_tier_rates[normalized_tier]

        if self.policy.max_discount_cents is not None and self.policy.max_discount_cents < 0:
            raise InvalidDiscountError("max_discount_cents cannot be negative.")

        # FIX: Combine coupon and loyalty rates once, cap the rate at max_discount_rate,
        # and apply a single discount pass against subtotal_cents.
        effective_rate = min(coupon_rate + loyalty_rate, self.policy.max_discount_rate)
        discount_cents = int(round(subtotal_cents * effective_rate))

        if self.policy.max_discount_cents is not None:
            discount_cents = min(discount_cents, self.policy.max_discount_cents)

        if discount_cents > subtotal_cents:
            raise DiscountCapExceededError("Discount cannot exceed order subtotal.")

        final_total_cents = subtotal_cents - discount_cents
        return {
            "subtotal_cents": subtotal_cents,
            "discount_cents": discount_cents,
            "final_total_cents": final_total_cents,
        }
