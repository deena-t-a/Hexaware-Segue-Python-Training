from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class StudentFeeRecord:
    """Represents a student's fee profile and eligibility flags."""

    student_id: str
    student_name: str
    grade: int
    base_fee: float
    payment_date: datetime  # Timezone-aware timestamp
    sibling_count: int
    gpa: float
    plan_type: str  # "ANNUAL" | "TERM" | "MONTHLY"


@dataclass(frozen=True)
class FeeSummary:
    """Constructed via class reference inside map()."""

    student_id: str
    final_fee: float

    @classmethod
    def from_tuple(cls, pair: tuple[str, float]) -> FeeSummary:
        return cls(student_id=pair[0], final_fee=round(pair[1], 2))


@dataclass(frozen=True)
class InstallmentPlan:
    """Target class instantiated via constructor references in a dispatch table."""

    student_id: str
    installments: int
    amount_per_installment: float


class FeeLedger:
    """Provides bound methods used as callables for sorted() and map()."""

    def __init__(self, admin_flat_fee: float = 500.0) -> None:
        self.admin_flat_fee = admin_flat_fee

    def total_with_admin(self, record: StudentFeeRecord) -> float:
        """Bound method passed as key= to sorted() or func= to map()."""
        return round(record.base_fee + self.admin_flat_fee, 2)

    def net_after_sibling_credit(self, record: StudentFeeRecord) -> float:
        """Bound method computing net fee after a flat per-sibling credit."""
        credit = min(record.sibling_count, 3) * 1000.0
        return max(0.0, round(record.base_fee - credit, 2))