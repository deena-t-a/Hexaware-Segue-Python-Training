"""Set 2 - Utility Billing Calculator (Python 3.13)."""

from __future__ import annotations

MONTHS: tuple[str, ...] = (
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
)

# Progressive slab thresholds and per-unit rates
SLAB_1_LIMIT: int = 100
SLAB_2_LIMIT: int = 200
SLAB_3_LIMIT: int = 400

RATE_SLAB_1: float = 3.00   # 0 - 100 units
RATE_SLAB_2: float = 4.50   # 101 - 200 units
RATE_SLAB_3: float = 6.00   # 201 - 400 units
RATE_SLAB_4: float = 7.50   # above 400 units

SURCHARGE_RATE: float = 0.05  # 5% late-payment surcharge
REBATE_RATE: float = 0.03     # 3% online-payment rebate


def calculate_energy_charge(units: float) -> float:
    """Calculate progressive energy charge across four consumption slabs."""
    energy_charge: float
    if units <= SLAB_1_LIMIT:
        energy_charge = units * RATE_SLAB_1
    elif units <= SLAB_2_LIMIT:
        slab_1_cost: float = SLAB_1_LIMIT * RATE_SLAB_1
        energy_charge = slab_1_cost + (units - SLAB_1_LIMIT) * RATE_SLAB_2
    elif units <= SLAB_3_LIMIT:
        slab_1_cost = SLAB_1_LIMIT * RATE_SLAB_1
        slab_2_cost: float = (SLAB_2_LIMIT - SLAB_1_LIMIT) * RATE_SLAB_2
        energy_charge = slab_1_cost + slab_2_cost + (units - SLAB_2_LIMIT) * RATE_SLAB_3
    else:
        slab_1_cost = SLAB_1_LIMIT * RATE_SLAB_1
        slab_2_cost = (SLAB_2_LIMIT - SLAB_1_LIMIT) * RATE_SLAB_2
        slab_3_cost: float = (SLAB_3_LIMIT - SLAB_2_LIMIT) * RATE_SLAB_3
        energy_charge = (
            slab_1_cost + slab_2_cost + slab_3_cost + (units - SLAB_3_LIMIT) * RATE_SLAB_4
        )
    return energy_charge


def get_fixed_charge(category: str) -> float:
    """Return fixed charge based on consumer category using match/case."""
    normalized_category: str = category.strip().lower()
    fixed_charge: float
    match normalized_category:
        case "domestic":
            fixed_charge = 50.00
        case "commercial":
            fixed_charge = 150.00
        case "industrial":
            fixed_charge = 300.00
        case _:
            raise ValueError(f"Unsupported consumer category: '{category}'")
    return fixed_charge


def compute_bill(
    units: float,
    category: str,
    late_payment: bool = False,
    online_payment: bool = False,
) -> dict[str, float | str | bool]:
    """Compute energy charge, fixed charge, surcharge, rebate, and final payable amount."""
    energy_charge: float = calculate_energy_charge(units)
    fixed_charge: float = get_fixed_charge(category)
    subtotal: float = energy_charge + fixed_charge

    surcharge_rate: float = SURCHARGE_RATE if late_payment else 0.0
    rebate_rate: float = REBATE_RATE if online_payment else 0.0

    # Operator precedence note:
    # In Python, multiplication ('*') has higher precedence than addition ('+') and
    # subtraction ('-'). Therefore, `subtotal * surcharge_rate` and `subtotal * rebate_rate`
    # are computed first, then added/subtracted from `subtotal` left-to-right without needing
    # extra parentheses around each product.
    net_payable: float = subtotal + subtotal * surcharge_rate - subtotal * rebate_rate
    surcharge_amount: float = subtotal * surcharge_rate
    rebate_amount: float = subtotal * rebate_rate

    return {
        "category": category.strip().lower(),
        "units": units,
        "energy_charge": energy_charge,
        "fixed_charge": fixed_charge,
        "subtotal": subtotal,
        "late_payment": late_payment,
        "online_payment": online_payment,
        "surcharge_amount": surcharge_amount,
        "rebate_amount": rebate_amount,
        "net_payable": net_payable,
    }


def format_bill(bill: dict[str, float | str | bool], label: str = "Monthly Bill") -> str:
    """Format a bill using f-strings with column alignment and 2-decimal precision."""
    lines: list[str] = [
        "=" * 48,
        f"{label:^48}",
        "=" * 48,
        f"{'Consumer Category':<28} {str(bill['category']).title():>19}",
        f"{'Consumption (Units)':<28} {float(bill['units']):>19.2f}",
        f"{'Energy Charge':<28} {float(bill['energy_charge']):>19.2f}",
        f"{'Fixed Charge':<28} {float(bill['fixed_charge']):>19.2f}",
        f"{'Subtotal':<28} {float(bill['subtotal']):>19.2f}",
        f"{'Late-Payment Surcharge':<28} {float(bill['surcharge_amount']):>19.2f}",
        f"{'Online-Payment Rebate':<28} {-float(bill['rebate_amount']):>19.2f}",
        "-" * 48,
        f"{'Net Payable Amount':<28} {float(bill['net_payable']):>19.2f}",
        "=" * 48,
    ]
    return "\n".join(lines)


def print_twelve_month_statement(monthly_readings: list[float], category: str) -> None:
    """Use a for loop to generate a 12-month consumption and billing statement."""
    print("\n" + "=" * 72)
    print(f"{'12-MONTH CONSUMPTION STATEMENT (' + category.title() + ')':^72}")
    print("=" * 72)
    print(f"{'Month':<14} {'Units':>10} {'Energy':>12} {'Fixed':>10} {'Bill Amt':>14}")
    print("-" * 72)

    total_units: float = 0.0
    total_bill: float = 0.0

    for idx, month_name in enumerate(MONTHS):
        reading: float = monthly_readings[idx] if idx < len(monthly_readings) else 0.0
        bill = compute_bill(reading, category)
        total_units += reading
        total_bill += float(bill["net_payable"])
        print(
            f"{month_name:<14} "
            f"{reading:>10.2f} "
            f"{float(bill['energy_charge']):>12.2f} "
            f"{float(bill['fixed_charge']):>10.2f} "
            f"{float(bill['net_payable']):>14.2f}"
        )

    print("-" * 72)
    print(f"{'Annual Total':<14} {total_units:>10.2f} {'':>12} {'':>10} {total_bill:>14.2f}")
    print("=" * 72)


def parse_valid_reading(raw_value: str) -> float | None:
    """Validate reading input; return float if non-negative finite number, else None."""
    cleaned: str = raw_value.strip()
    if not cleaned:
        return None
    try:
        value: float = float(cleaned)
    except ValueError:
        return None
    if value < 0 or value != value or value in (float("inf"), float("-inf")):
        return None
    return value


def run_interactive_session() -> None:
    """Accept readings via a while loop until the user enters 'q'."""
    print("=== Electricity Distribution Billing Calculator ===")
    category: str = input("Enter consumer category (domestic / commercial / industrial): ").strip().lower()
    while category not in {"domestic", "commercial", "industrial"}:
        print("Invalid category. Choose domestic, commercial, or industrial.")
        category = input("Enter consumer category (domestic / commercial / industrial): ").strip().lower()

    late_input: str = input("Late payment? (y/n): ").strip().lower()
    late_payment: bool = late_input == "y"

    online_input: str = input("Online payment? (y/n): ").strip().lower()
    online_payment: bool = online_input == "y"

    recorded_readings: list[float] = []

    while True:
        user_entry: str = input("\nEnter meter reading in units (or 'q' to quit): ").strip()
        if user_entry.lower() == "q":
            print("Exiting meter reading loop.")
            break

        reading: float | None = parse_valid_reading(user_entry)
        if reading is None:
            print(f"Invalid reading '{user_entry}'. Please enter a non-negative number or 'q'.")
            continue

        recorded_readings.append(reading)
        bill = compute_bill(
            reading,
            category=category,
            late_payment=late_payment,
            online_payment=online_payment,
        )
        print(format_bill(bill, label=f"Reading #{len(recorded_readings)} Bill"))

    # Pad or slice to 12 months for the annual statement
    twelve_months_data: list[float] = (recorded_readings + [120.0] * 12)[:12]
    print_twelve_month_statement(twelve_months_data, category=category)


if __name__ == "__main__":
    run_interactive_session()