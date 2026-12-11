from __future__ import annotations

import unittest
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from models import Order, Result
from pipeline import (
    build_sample_orders,
    calculate_totals,
    compute_payable_for_order,
    filter_valid_orders,
    find_order_by_id,
)
from rules import (
    CouponValidityChecker,
    PaymentPolicy,
    PincodeValidator,
    and_,
    is_amount_positive,
    is_stock_available,
    ka_tax_calculator,
    mh_tax_calculator,
    negate,
    or_,
    tn_tax_calculator,
)


class TestOrderValidationPipeline(unittest.TestCase):
    def setUp(self) -> None:
        self.ist = ZoneInfo("Asia/Kolkata")
        self.now = datetime.now(self.ist)
        self.pincode_rule = PincodeValidator(allowed_prefixes=("6", "5", "4"))
        self.coupon_rule = CouponValidityChecker(tz_name="Asia/Kolkata")
        self.payment_policy = PaymentPolicy(allowed_modes={"UPI", "CARD", "NETBANKING"})

    def test_individual_five_rules(self) -> None:
        valid_order = Order(
            "ORD-1", 500.0, "629163", True, self.now + timedelta(hours=5), "upi", "TN"
        )
        self.assertTrue(is_amount_positive(valid_order))
        self.assertTrue(self.pincode_rule(valid_order))
        self.assertTrue(is_stock_available(valid_order))
        self.assertTrue(self.coupon_rule(valid_order))
        self.assertTrue(self.payment_policy.is_allowed(valid_order))

        invalid_order = Order(
            "ORD-2", -10.0, "12AB", False, self.now - timedelta(minutes=1), "CRYPTO", "TN"
        )
        self.assertFalse(is_amount_positive(invalid_order))
        self.assertFalse(self.pincode_rule(invalid_order))
        self.assertFalse(is_stock_available(invalid_order))
        self.assertFalse(self.coupon_rule(invalid_order))
        self.assertFalse(self.payment_policy.is_allowed(invalid_order))

    def test_naive_datetime_raises_value_error(self) -> None:
        naive_order = Order(
            "ORD-NAIVE", 500.0, "600001", True, datetime(2026, 12, 31, 12, 0), "UPI", "TN"
        )
        with self.assertRaises(ValueError):
            self.coupon_rule(naive_order)

    def test_combinators_and_filter_on_ten_orders(self) -> None:
        orders = build_sample_orders()
        self.assertEqual(len(orders), 10)

        is_cod = lambda o: o.payment_mode.upper() == "COD"
        combined_rule = and_(
            is_amount_positive,
            self.pincode_rule,
            is_stock_available,
            self.coupon_rule,
            or_(self.payment_policy.is_allowed, is_cod),
        )

        valid = filter_valid_orders(orders, combined_rule)
        invalid = filter_valid_orders(orders, negate(combined_rule))

        self.assertEqual([o.order_id for o in valid], ["ORD-101", "ORD-102", "ORD-108", "ORD-109"])
        self.assertEqual(len(invalid), 6)

    def test_partial_tax_calculators(self) -> None:
        self.assertEqual(tn_tax_calculator(1000.0), Result.ok(180.0))
        self.assertEqual(ka_tax_calculator(1000.0), Result.ok(195.0))
        self.assertEqual(mh_tax_calculator(1000.0), Result.ok(130.0))

        # Guard clause returns explicit Result.fail instead of None
        failed = tn_tax_calculator(-50.0)
        self.assertFalse(failed.is_ok)
        self.assertIn("non-positive", failed.error or "")

    def test_map_and_reduce_totals(self) -> None:
        orders = [
            Order("ORD-A", 1000.0, "600001", True, None, "UPI", "TN"),  # 1000 + 180 = 1180.0
            Order("ORD-B", 2000.0, "560001", True, None, "CARD", "KA"), # 2000 + 375 = 2375.0
            Order("ORD-C", 1500.0, "400001", True, None, "UPI", "MH"),  # 1500 + 190 = 1690.0
        ]
        result = calculate_totals(orders)
        self.assertTrue(result.is_ok)
        self.assertEqual(result.value, (5245.0, 2375.0))

        empty_result = calculate_totals([])
        self.assertFalse(empty_result.is_ok)

    def test_find_order_by_id_with_walrus_operator(self) -> None:
        orders = build_sample_orders()

        if (match := find_order_by_id(orders, "ORD-102")) is not None:
            payable_res = compute_payable_for_order(match)
            self.assertEqual(payable_res, Result.ok(3791.0))  # 3200 + (3200 * 0.18 + 15)
        else:
            self.fail("Expected ORD-102 to be found")

        self.assertIsNone(find_order_by_id(orders, "ORD-DOES-NOT-EXIST"))
        self.assertIsNone(find_order_by_id(orders, "   "))


if __name__ == "__main__":
    unittest.main()