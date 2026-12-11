from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from typing import Iterable
from zoneinfo import ZoneInfo

UTC = ZoneInfo("UTC")
KOLKATA = ZoneInfo("Asia/Kolkata")
NEW_YORK = ZoneInfo("America/New_York")


@dataclass(frozen=True)
class Invoice:
    invoice_id: str
    amount: float
    issued_at: datetime  # Timezone-aware timestamp
    paid_at: datetime | None = None


def ensure_aware(dt: datetime, default_tz: ZoneInfo = UTC) -> datetime:
    """Require an aware datetime; raise ValueError if naive."""
    if dt.tzinfo is None:
        raise ValueError(f"Expected timezone-aware datetime, got naive: {dt!r}")
    return dt.astimezone(default_tz)


def convert_zones(dt: datetime) -> dict[str, datetime]:
    """Convert an aware datetime across UTC, Asia/Kolkata, and America/New_York."""
    aware_dt = ensure_aware(dt)
    return {
        "UTC": aware_dt.astimezone(UTC),
        "Asia/Kolkata": aware_dt.astimezone(KOLKATA),
        "America/New_York": aware_dt.astimezone(NEW_YORK),
    }


def calculate_due_datetime(issued_at: datetime, term_days: int = 30) -> datetime:
    """Calculate due timestamp as invoice timestamp + term_days (default 30)."""
    aware_issued = ensure_aware(issued_at)
    return aware_issued + timedelta(days=term_days)


def next_working_day(
    start_date: date,
    holidays: Iterable[date] = (),
) -> date:
    """Return the next working day strictly after start_date, skipping weekends and holidays."""
    holiday_set = set(holidays)
    candidate = start_date + timedelta(days=1)
    while candidate.weekday() >= 5 or candidate in holiday_set:
        candidate += timedelta(days=1)
    return candidate


def calculate_overdue_days(
    due_at: datetime,
    as_of: datetime,
    paid_at: datetime | None = None,
) -> int:
    """Return full overdue days (>= 0). Paid invoices are not overdue."""
    if paid_at is not None:
        return 0
    aware_due = ensure_aware(due_at)
    aware_as_of = ensure_aware(as_of).astimezone(aware_due.tzinfo)
    if aware_as_of <= aware_due:
        return 0
    return (aware_as_of - aware_due).days


def find_invoice_by_id(
    invoices: Iterable[Invoice],
    invoice_id: str,
) -> Invoice | None:
    """Find an invoice by ID using guard clauses; return None if not found."""
    if not invoice_id:
        return None
    for inv in invoices:
        if inv.invoice_id == invoice_id:
            return inv
    return None


def list_overdue_invoices_sorted(
    invoices: Iterable[Invoice],
    as_of: datetime,
    term_days: int = 30,
) -> list[tuple[Invoice, int]]:
    """Return unpaid overdue (invoice, overdue_days) sorted by overdue days desc, then amount desc."""
    overdue_items: list[tuple[Invoice, int]] = []
    for inv in invoices:
        due_at = calculate_due_datetime(inv.issued_at, term_days=term_days)
        days_late = calculate_overdue_days(due_at, as_of=as_of, paid_at=inv.paid_at)
        if days_late > 0:
            overdue_items.append((inv, days_late))

    return sorted(
        overdue_items,
        key=lambda item: (-item[1], -item[0].amount),
    )


def run_boundary_cases() -> None:
    holidays = {date(2026, 12, 25), date(2027, 1, 1)}
    as_of = datetime(2026, 12, 11, 16, 19, tzinfo=KOLKATA)

    # 5+ time-zone and boundary cases:
    # 1. DST transition boundary in America/New_York (spring-forward / fall-back)
    # 2. Exact due boundary (as_of == due_at -> 0 overdue days)
    # 3. Cross-midnight / cross-day zone conversion (UTC vs Asia/Kolkata vs America/New_York)
    # 4. Weekend + holiday skip in next_working_day()
    # 5. Paid invoice boundary (paid_at set -> 0 overdue days even past due_at)
    # 6. Missing / empty ID lookup returning None via guard clause
    invoices = [
        Invoice(
            invoice_id="INV-DST-NY",
            amount=1200.00,
            issued_at=datetime(2026, 10, 1, 12, 0, tzinfo=NEW_YORK),  # Spans Nov 1 DST fall-back
        ),
        Invoice(
            invoice_id="INV-EXACT-DUE",
            amount=950.00,
            issued_at=as_of - timedelta(days=30),  # Due at exact `as_of` -> 0 days overdue
        ),
        Invoice(
            invoice_id="INV-TZ-SHIFT",
            amount=2500.00,
            issued_at=datetime(2026, 10, 20, 20, 0, tzinfo=UTC),  # 01:30 next day IST, 16:00 EDT
        ),
        Invoice(
            invoice_id="INV-PAID-LATE",
            amount=5000.00,
            issued_at=datetime(2026, 9, 1, 9, 0, tzinfo=UTC),
            paid_at=datetime(2026, 11, 15, 10, 0, tzinfo=UTC),
        ),
        Invoice(
            invoice_id="INV-HIGH-AMT",
            amount=2500.00,  # Same overdue days as INV-TZ-SHIFT, higher amount tie-breaker
            issued_at=datetime(2026, 10, 20, 20, 0, tzinfo=UTC),
        ),
    ]

    print("=== Zone Conversions & Due Dates ===")
    for inv in invoices[:3]:
        zones = convert_zones(inv.issued_at)
        due = calculate_due_datetime(inv.issued_at)
        print(f"{inv.invoice_id}:")
        print(f"  UTC          : {zones['UTC'].isoformat()}")
        print(f"  Asia/Kolkata : {zones['Asia/Kolkata'].isoformat()}")
        print(f"  America/NY   : {zones['America/New_York'].isoformat()}")
        print(f"  Due (+30d)   : {due.isoformat()}")

    print("\n=== Boundary Checks ===")
    exact_due = calculate_due_datetime(invoices[1].issued_at)
    print(
        "Exact due boundary (as_of == due_at) overdue days:",
        calculate_overdue_days(exact_due, as_of=as_of, paid_at=invoices[1].paid_at),
    )
    print(
        "Paid invoice past due overdue days:",
        calculate_overdue_days(
            calculate_due_datetime(invoices[3].issued_at),
            as_of=as_of,
            paid_at=invoices[3].paid_at,
        ),
    )
    # Friday 2026-12-25 is holiday; Sat Dec 26 & Sun Dec 27 are weekend -> Mon 2026-12-28
    print(
        "Next working day after Thu 2026-12-24 (with Dec 25 holiday):",
        next_working_day(date(2026, 12, 24), holidays=holidays).isoformat(),
    )
    print("Lookup missing ID 'INV-999':", find_invoice_by_id(invoices, "INV-999"))
    print("Lookup empty ID '':", find_invoice_by_id(invoices, ""))

    print("\n=== Overdue Invoices (Sorted by Overdue Days Desc, Amount Desc) ===")
    for inv, days_late in list_overdue_invoices_sorted(invoices, as_of=as_of):
        print(f"  {inv.invoice_id}: {days_late} days overdue | amount={inv.amount:.2f}")


if __name__ == "__main__":
    run_boundary_cases()