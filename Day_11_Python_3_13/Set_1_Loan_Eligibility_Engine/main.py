"""Driver script for the Loan Eligibility Engine."""

import argparse
from typing import Any

from applicants import APPLICANTS
from loan_engine import evaluate_applicant, validate_applicant


def process_applicants(
    applicants: list[dict[str, Any]],
    daily_approval_limit: int,
    show_table: bool = True,
) -> list[dict[str, Any]]:
    """Process applicants, skipping invalid records and stopping at the limit."""
    decisions: list[dict[str, Any]] = []
    approval_count: int = 0

    print(f"\nProcessing applicants with daily approval limit = {daily_approval_limit}")

    for applicant in applicants:
        error: str | None = validate_applicant(applicant)

        if error is not None:
            print(
                f"Applicant {applicant['applicant_id']} - "
                f"{applicant['name']}: INVALID - {error}"
            )
            continue

        result: dict[str, Any] = evaluate_applicant(applicant)
        decisions.append(result)

        if result["decision"] == "APPROVED":
            approval_count += 1

        if show_table:
            print(
                f"{result['applicant_id']:<5} "
                f"{result['name']:<10} "
                f"{result['credit_band']:<10} "
                f"{result['emi_ratio']:>7.2f}% "
                f"{result['decision']:<10} "
                f"{result['loan_product']}"
            )

        if approval_count >= daily_approval_limit:
            print(
                f"Daily approval limit reached: "
                f"{approval_count} approvals. Stopping for today."
            )
            break
    else:
        print(
            f"Loop completed normally: {approval_count} approvals; "
            f"daily limit was not reached."
        )

    return decisions


def main() -> None:
    parser: argparse.ArgumentParser = argparse.ArgumentParser(
        description="Loan Eligibility Engine"
    )
    parser.add_argument(
        "--limit", type=int, default=3,
        help="Maximum approvals allowed per day (default: 3)"
    )
    args: argparse.Namespace = parser.parse_args()

    print(f"LOAN ELIGIBILITY ENGINE - Python 3.13")
    print(f"{'ID':<5} {'NAME':<10} {'CREDIT BAND':<10} {'EMI RATIO':>9} "
          f"{'DECISION':<10} PRODUCT")
    print(f"{'-' * 75}")

    process_applicants(APPLICANTS, args.limit)

    # A second pass demonstrates loop-else when the approval limit is not reached.
    print(f"\nLOOP-ELSE DEMONSTRATION")
    process_applicants(APPLICANTS, daily_approval_limit=10, show_table=False)


if __name__ == "__main__":
    main()
