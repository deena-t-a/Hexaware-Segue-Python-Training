from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

from models import StudentFeeRecord


# ===========================================================================
# ORIGINAL PROCEDURAL FUNCTION (Imperative loops + nested if/else statements)
# ===========================================================================


def process_fee_batch_procedural(
    records: list[StudentFeeRecord],
    deadline: datetime,
    min_grade: int = 6,
) -> dict[str, dict[str, float | str]]:
    """
    Original procedural implementation:
    1. Filters students in `grade >= min_grade` with `base_fee > 0`.
    2. Applies a 10% early-bird discount if paid on/before `deadline`,
       plus an extra 5% merit bonus if `gpa >= 3.8`.
    3. Labels tier as "SCHOLAR" if `gpa >= 3.8` else "STANDARD".
    4. Returns a mapping of student_id -> summary dictionary.
    """
    results: dict[str, dict[str, float | str]] = {}

    for record in records:
        if record.grade >= min_grade:
            if record.base_fee > 0:
                discount_rate = 0.0
                if record.payment_date <= deadline:
                    discount_rate += 0.10
                if record.gpa >= 3.8:
                    discount_rate += 0.05

                net_fee = round(record.base_fee * (1.0 - discount_rate), 2)

                if record.gpa >= 3.8:
                    tier = "SCHOLAR"
                else:
                    tier = "STANDARD"

                results[record.student_id] = {
                    "student_name": record.student_name,
                    "net_fee": net_fee,
                    "tier": tier,
                }

    return results


# ===========================================================================
# REFACTORED FUNCTIONAL VERSION (Lambdas + Dict/Generator Comprehensions)
# ===========================================================================


def process_fee_batch_functional(
    records: list[StudentFeeRecord],
    deadline: datetime,
    min_grade: int = 6,
) -> dict[str, dict[str, float | str]]:
    """Exact behavioral equivalent using lambdas and comprehensions."""
    is_eligible = lambda r: r.grade >= min_grade and r.base_fee > 0
    discount_rate = lambda r: (0.10 if r.payment_date <= deadline else 0.0) + (
        0.05 if r.gpa >= 3.8 else 0.0
    )
    tier_label = lambda r: "SCHOLAR" if r.gpa >= 3.8 else "STANDARD"

    return {
        r.student_id: {
            "student_name": r.student_name,
            "net_fee": round(r.base_fee * (1.0 - discount_rate(r)), 2),
            "tier": tier_label(r),
        }
        for r in records
        if is_eligible(r)
    }


if __name__ == "__main__":
    ist = ZoneInfo("Asia/Kolkata")
    cutoff = datetime(2026, 6, 15, 23, 59, tzinfo=ist)

    sample = [
        StudentFeeRecord("S1", "Aarav", 8, 40000.0, datetime(2026, 6, 10, tzinfo=ist), 0, 3.9, "ANNUAL"),
        StudentFeeRecord("S2", "Diya", 5, 35000.0, datetime(2026, 6, 10, tzinfo=ist), 1, 3.5, "TERM"),
        StudentFeeRecord("S3", "Kabir", 10, 45000.0, datetime(2026, 6, 20, tzinfo=ist), 2, 3.4, "MONTHLY"),
    ]

    proc_out = process_fee_batch_procedural(sample, cutoff)
    func_out = process_fee_batch_functional(sample, cutoff)

    assert proc_out == func_out, "Outputs diverged!"
    print("Procedural == Functional verified:", func_out)