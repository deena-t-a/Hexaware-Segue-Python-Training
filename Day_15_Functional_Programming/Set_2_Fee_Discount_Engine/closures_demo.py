# Task 5: Explanation and runnable demonstration of the closure late-binding problem.

from __future__ import annotations

from functools import partial
from typing import Callable


def make_discount_lambdas_broken(rates: list[float]) -> list[Callable[[float], float]]:
    """BUGGY: Every lambda closes over the same `rate` cell variable."""
    calculators: list[Callable[[float], float]] = []
    for rate in rates:
        # `rate` is looked up when the lambda is CALLED, not when it is defined.
        calculators.append(lambda fee: round(fee * (1.0 - rate), 2))
    return calculators


def make_discount_lambdas_fixed_default_arg(
    rates: list[float],
) -> list[Callable[[float], float]]:
    """FIX 1: Capture current value of `rate` via a default parameter."""
    return [lambda fee, r=rate: round(fee * (1.0 - r), 2) for rate in rates]


def _apply_rate(rate: float, fee: float) -> float:
    return round(fee * (1.0 - rate), 2)


def make_discount_callables_fixed_partial(
    rates: list[float],
) -> list[Callable[[float], float]]:
    """FIX 2: Bind `rate` eagerly using functools.partial."""
    return [partial(_apply_rate, rate) for rate in rates]


if __name__ == "__main__":
    tier_rates = [0.05, 0.10, 0.25]  # 5%, 10%, 25%
    base_fee = 10000.0

    broken = make_discount_lambdas_broken(tier_rates)
    fixed_default = make_discount_lambdas_fixed_default_arg(tier_rates)
    fixed_partial = make_discount_callables_fixed_partial(tier_rates)

    # Broken produces [7500.0, 7500.0, 7500.0] because all 3 use rate=0.25
    print("Broken late-binding output:     ", [fn(base_fee) for fn in broken])

    # Fixed produces [9500.0, 9000.0, 7500.0] as intended
    print("Fixed (default arg) output:     ", [fn(base_fee) for fn in fixed_default])
    print("Fixed (functools.partial) output:", [fn(base_fee) for fn in fixed_partial])