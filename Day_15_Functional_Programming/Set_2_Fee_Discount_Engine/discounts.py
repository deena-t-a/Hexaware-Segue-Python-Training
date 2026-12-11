from __future__ import annotations

from datetime import datetime
from functools import reduce
from typing import Callable, Iterable
from zoneinfo import ZoneInfo

from models import FeeLedger, FeeSummary, InstallmentPlan, StudentFeeRecord


# ---------------------------------------------------------------------------
# Task 1: Callable class DiscountRule with __call__
# ---------------------------------------------------------------------------


class DiscountRule:
    """Configurable callable rule applying either percentage or flat discounts."""

    def __init__(
        self,
        name: str,
        predicate: Callable[[StudentFeeRecord], bool],
        *,
        percent: float = 0.0,
        flat_amount: float = 0.0,
        audit_log: list[str] | None = None,
    ) -> None:
        if percent < 0 or flat_amount < 0:
            raise ValueError("Discount values cannot be negative.")
        self.name = name
        self.predicate = predicate
        self.percent = percent
        self.flat_amount = flat_amount
        self.audit_log = audit_log

    def __call__(self, current_fee: float, record: StudentFeeRecord) -> float:
        """Apply discount to current_fee if record satisfies self.predicate."""
        if current_fee <= 0 or not self.predicate(record):
            if self.audit_log is not None:
                self.audit_log.append(f"{self.name}: skipped (fee={current_fee:.2f})")
            return current_fee

        discounted = current_fee * (1.0 - self.percent) - self.flat_amount
        updated_fee = max(0.0, round(discounted, 2))

        if self.audit_log is not None:
            self.audit_log.append(
                f"{self.name}: {current_fee:.2f} -> {updated_fee:.2f}"
            )
        return updated_fee


def build_standard_rules(
    early_bird_deadline: datetime,
    audit_log: list[str] | None = None,
) -> tuple[DiscountRule, DiscountRule, DiscountRule]:
    """Configure DiscountRule for early-bird, sibling, and scholarship discounts."""
    if early_bird_deadline.tzinfo is None:
        raise ValueError("early_bird_deadline must be timezone-aware.")

    # 1. Early-bird discount: 10% off if paid on or before deadline
    early_bird_rule = DiscountRule(
        name="EarlyBird(10%)",
        predicate=lambda r: r.payment_date <= early_bird_deadline,
        percent=0.10,
        audit_log=audit_log,
    )

    # 2. Sibling discount: flat ₹2,500 off if student has 1 or more siblings enrolled
    sibling_rule = DiscountRule(
        name="Sibling(₹2500)",
        predicate=lambda r: r.sibling_count >= 1,
        flat_amount=2500.0,
        audit_log=audit_log,
    )

    # 3. Scholarship discount: 20% off if GPA >= 3.8
    scholarship_rule = DiscountRule(
        name="Scholarship(20%)",
        predicate=lambda r: r.gpa >= 3.8,
        percent=0.20,
        audit_log=audit_log,
    )

    return early_bird_rule, sibling_rule, scholarship_rule


# ---------------------------------------------------------------------------
# Task 2: Chain discounts with functools.reduce and verify execution order
# ---------------------------------------------------------------------------


def apply_discount_chain(
    record: StudentFeeRecord,
    rules: Iterable[DiscountRule],
) -> float:
    """Sequentially apply each DiscountRule to record.base_fee via functools.reduce."""
    return reduce(
        lambda running_fee, rule: rule(running_fee, record),
        rules,
        record.base_fee,
    )


# ---------------------------------------------------------------------------
# Task 4: Bound methods & constructor references in sorted(), map(), and dispatch
# ---------------------------------------------------------------------------


def sort_records_by_ledger_total(
    records: Iterable[StudentFeeRecord],
    ledger: FeeLedger,
) -> list[StudentFeeRecord]:
    """Pass bound method `ledger.total_with_admin` as key callable to sorted()."""
    return sorted(records, key=ledger.total_with_admin)


def build_fee_summaries(
    records: Iterable[StudentFeeRecord],
    rules: list[DiscountRule],
) -> list[FeeSummary]:
    """Pass constructor reference `FeeSummary` (via star-unpacking) to map()."""
    pairs = ((r.student_id, apply_discount_chain(r, rules)) for r in records)
    return list(map(FeeSummary.from_tuple, pairs))


# Dictionary dispatch table mapping plan types to constructor callables
PLAN_DISPATCH: dict[str, Callable[[str, float], InstallmentPlan]] = {
    "ANNUAL": lambda sid, fee: InstallmentPlan(sid, 1, round(fee, 2)),
    "TERM": lambda sid, fee: InstallmentPlan(sid, 3, round(fee / 3, 2)),
    "MONTHLY": lambda sid, fee: InstallmentPlan(sid, 10, round(fee / 10, 2)),
}

# Direct class constructor reference stored in dispatch table for custom plans
CONSTRUCTOR_DISPATCH: dict[str, Callable[..., InstallmentPlan]] = {
    "DEFAULT_PLAN": InstallmentPlan,
}


def create_installment_plan(record: StudentFeeRecord, final_fee: float) -> InstallmentPlan:
    """Resolve installment plan using constructor callables in a dispatch table."""
    builder = PLAN_DISPATCH.get(record.plan_type.upper())
    if builder is not None:
        return builder(record.student_id, final_fee)
    # Fallback to direct class constructor reference InstallmentPlan
    return CONSTRUCTOR_DISPATCH["DEFAULT_PLAN"](record.student_id, 2, round(final_fee / 2, 2))


if __name__ == "__main__":
    ist = ZoneInfo("Asia/Kolkata")
    deadline = datetime(2026, 6, 15, 23, 59, tzinfo=ist)

    student = StudentFeeRecord(
        student_id="STU-001",
        student_name="Ananya Sharma",
        grade=10,
        base_fee=50000.0,
        payment_date=datetime(2026, 6, 10, 14, 30, tzinfo=ist),
        sibling_count=1,
        gpa=3.9,
        plan_type="TERM",
    )

    trace_a: list[str] = []
    eb_a, sib_a, sch_a = build_standard_rules(deadline, audit_log=trace_a)
    # Order A: EarlyBird (10%) -> Sibling (-2500) -> Scholarship (20%)
    # 50000 -> 45000 -> 42500 -> 34000.00
    fee_order_a = apply_discount_chain(student, [eb_a, sib_a, sch_a])
    print("Order A result:", fee_order_a, "| Trace:", trace_a)

    trace_b: list[str] = []
    eb_b, sib_b, sch_b = build_standard_rules(deadline, audit_log=trace_b)
    # Order B: Sibling (-2500) -> EarlyBird (10%) -> Scholarship (20%)
    # 50000 -> 47500 -> 42750 -> 34200.00 (proves order matters when mixing flat & %)
    fee_order_b = apply_discount_chain(student, [sib_b, eb_b, sch_b])
    print("Order B result:", fee_order_b, "| Trace:", trace_b)

    plan = create_installment_plan(student, fee_order_a)
    print("Generated InstallmentPlan:", plan)