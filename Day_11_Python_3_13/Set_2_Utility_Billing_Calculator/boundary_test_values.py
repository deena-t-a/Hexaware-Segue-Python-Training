"""Boundary test suite for slab cutoffs: 100, 101, 200, 201, 400, 401."""

from utility_billing_calculator import compute_bill

BOUNDARY_UNITS: list[int] = [100, 101, 200, 201, 400, 401]


def main() -> None:
    print(f"{'Units':>6} {'Slab Note':<24} {'Energy':>10} {'Fixed':>8} {'Subtotal':>10} {'Total':>10}")
    print("-" * 74)
    notes: dict[int, str] = {
        100: "Upper bound Slab 1 (0-100)",
        101: "Lower bound Slab 2 (101-200)",
        200: "Upper bound Slab 2 (101-200)",
        201: "Lower bound Slab 3 (201-400)",
        400: "Upper bound Slab 3 (201-400)",
        401: "Lower bound Slab 4 (>400)",
    }
    for u in BOUNDARY_UNITS:
        b = compute_bill(u, category="domestic", late_payment=False, online_payment=False)
        print(
            f"{u:>6} "
            f"{notes[u]:<24} "
            f"{float(b['energy_charge']):>10.2f} "
            f"{float(b['fixed_charge']):>8.2f} "
            f"{float(b['subtotal']):>10.2f} "
            f"{float(b['net_payable']):>10.2f}"
        )


if __name__ == "__main__":
    main()