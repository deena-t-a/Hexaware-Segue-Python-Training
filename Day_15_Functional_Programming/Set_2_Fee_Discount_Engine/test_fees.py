"""Unit-test assertions verifying all 5 tasks in the Fee and Discount Engine."""

from __future__ import annotations

import unittest
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from closures_demo import (
    make_discount_callables_fixed_partial,
    make_discount_lambdas_broken,
    make_discount_lambdas_fixed_default_arg,
)
from discounts import (
    apply_discount_chain,
    build_fee_summaries,
    build_standard_rules,
    create_installment_plan,
    sort_records_by_ledger_total,
)
from functional_refactor import (
    process_fee_batch_functional,
    process_fee_batch_procedural,
)
from models import FeeLedger, FeeSummary, InstallmentPlan, StudentFeeRecord


class TestFeeAndDiscountEngine(unittest.TestCase):
    def setUp(self) -> None:
        self.ist = ZoneInfo("Asia/Kolkata")
        self.deadline = datetime(2026, 6, 15, 23, 59, tzinfo=self.ist)

        self.eligible_all = StudentFeeRecord(
            student_id="STU-1",
            student_name="Ananya",
            grade=10,
            base_fee=50000.0,
            payment_date=self.deadline - timedelta(days=2),
            sibling_count=2,
            gpa=3.9,
            plan_type="TERM",
        )
        self.late_no_sibling = StudentFeeRecord(
            student_id="STU-2",
            student_name="Rohan",
            grade=8,
            base_fee=40000.0,
            payment_date=self.deadline + timedelta(days=1),
            sibling_count=0,
            gpa=3.2,
            plan_type="ANNUAL",
        )
        self.junior_student = StudentFeeRecord(
            student_id="STU-3",
            student_name="Meera",
            grade=4,
            base_fee=30000.0,
            payment_date=self.deadline - timedelta(days=5),
            sibling_count=1,
            gpa=3.95,
            plan_type="MONTHLY",
        )

    def test_task1_callable_discount_rules(self) -> None:
        eb, sib, sch = build_standard_rules(self.deadline)

        # Direct __call__ invocations on eligible student
        self.assertEqual(eb(50000.0, self.eligible_all), 45000.0)
        self.assertEqual(sib(50000.0, self.eligible_all), 47500.0)
        self.assertEqual(sch(50000.0, self.eligible_all), 40000.0)

        # Ineligible student receives unchanged fee
        self.assertEqual(eb(40000.0, self.late_no_sibling), 40000.0)
        self.assertEqual(sib(40000.0, self.late_no_sibling), 40000.0)
        self.assertEqual(sch(40000.0, self.late_no_sibling), 40000.0)

    def test_task2_reduce_chain_and_order_verification(self) -> None:
        # Order 1: EarlyBird (10%) -> Sibling (-2500) -> Scholarship (20%)
        # 50000 * 0.90 = 45000 -> -2500 = 42500 -> * 0.80 = 34000.00
        log1: list[str] = []
        eb1, sib1, sch1 = build_standard_rules(self.deadline, audit_log=log1)
        fee1 = apply_discount_chain(self.eligible_all, [eb1, sib1, sch1])
        self.assertEqual(fee1, 34000.0)
        self.assertEqual(
            log1,
            [
                "EarlyBird(10%): 50000.00 -> 45000.00",
                "Sibling(₹2500): 45000.00 -> 42500.00",
                "Scholarship(20%): 42500.00 -> 34000.00",
            ],
        )

        # Order 2: Sibling (-2500) -> EarlyBird (10%) -> Scholarship (20%)
        # (50000 - 2500) = 47500 -> * 0.90 = 42750 -> * 0.80 = 34200.00
        log2: list[str] = []
        eb2, sib2, sch2 = build_standard_rules(self.deadline, audit_log=log2)
        fee2 = apply_discount_chain(self.eligible_all, [sib2, eb2, sch2])
        self.assertEqual(fee2, 34200.0)
        self.assertNotEqual(fee1, fee2)

    def test_task3_procedural_and_functional_equivalence(self) -> None:
        records = [
            self.eligible_all,
            self.late_no_sibling,
            self.junior_student,
            StudentFeeRecord("STU-ZERO", "ZeroFee", 9, 0.0, self.deadline, 0, 3.8, "ANNUAL"),
        ]
        procedural_result = process_fee_batch_procedural(records, self.deadline, min_grade=6)
        functional_result = process_fee_batch_functional(records, self.deadline, min_grade=6)

        self.assertEqual(procedural_result, functional_result)
        self.assertEqual(
            functional_result,
            {
                "STU-1": {"student_name": "Ananya", "net_fee": 42500.0, "tier": "SCHOLAR"},
                "STU-2": {"student_name": "Rohan", "net_fee": 40000.0, "tier": "STANDARD"},
            },
        )

    def test_task4_bound_methods_and_constructors(self) -> None:
        records = [self.eligible_all, self.late_no_sibling, self.junior_student]
        ledger = FeeLedger(admin_flat_fee=500.0)

        # 1. Bound method passed to sorted()
        sorted_students = sort_records_by_ledger_total(records, ledger)
        self.assertEqual([s.student_id for s in sorted_students], ["STU-3", "STU-2", "STU-1"])

        # 2. Bound method passed directly to map()
        net_sibling_fees = list(map(ledger.net_after_sibling_credit, records))
        self.assertEqual(net_sibling_fees, [48000.0, 40000.0, 29000.0])

        # 3. Constructor / factory passed to map()
        eb, sib, sch = build_standard_rules(self.deadline)
        summaries = build_fee_summaries([self.eligible_all, self.late_no_sibling], [eb, sib, sch])
        self.assertEqual(
            summaries,
            [
                FeeSummary(student_id="STU-1", final_fee=34000.0),
                FeeSummary(student_id="STU-2", final_fee=40000.0),
            ],
        )

        # 4. Constructor callables inside dictionary dispatch table
        term_plan = create_installment_plan(self.eligible_all, 34000.0)
        annual_plan = create_installment_plan(self.late_no_sibling, 40000.0)
        custom_record = StudentFeeRecord(
            "STU-4", "Vikram", 7, 20000.0, self.deadline, 0, 3.0, "BIANNUAL"
        )
        fallback_plan = create_installment_plan(custom_record, 20000.0)

        self.assertEqual(term_plan, InstallmentPlan("STU-1", 3, 11333.33))
        self.assertEqual(annual_plan, InstallmentPlan("STU-2", 1, 40000.0))
        self.assertEqual(fallback_plan, InstallmentPlan("STU-4", 2, 10000.0))

    def test_task5_closure_late_binding_and_fixes(self) -> None:
        rates = [0.05, 0.10, 0.25]
        fee = 10000.0

        broken = make_discount_lambdas_broken(rates)
        self.assertEqual([fn(fee) for fn in broken], [7500.0, 7500.0, 7500.0])

        fixed_default = make_discount_lambdas_fixed_default_arg(rates)
        self.assertEqual([fn(fee) for fn in fixed_default], [9500.0, 9000.0, 7500.0])

        fixed_partial = make_discount_callables_fixed_partial(rates)
        self.assertEqual([fn(fee) for fn in fixed_partial], [9500.0, 9000.0, 7500.0])


if __name__ == "__main__":
    unittest.main()