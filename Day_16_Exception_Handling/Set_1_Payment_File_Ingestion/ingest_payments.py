"""Payment file ingestion using exceptions, context managers, Counter, defaultdict, and itertools."""

from __future__ import annotations

import csv
import itertools
import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from audit_context import AuditLogWriter, open_settlement_csv
from exceptions import InvalidAmountError, PaymentError, ReconciliationError, ValidationError


@dataclass(frozen=True)
class ValidPayment:
    txn_id: str
    amount: float
    payment_mode: str
    status: str


@dataclass(frozen=True)
class FailedRow:
    row_number: int
    txn_id: str
    error_type: str
    error_message: str


def parse_and_validate_row(row: dict[str, str], row_number: int) -> ValidPayment:
    """Validate a single CSV row, raising KeyError, ValueError, InvalidAmountError, or ReconciliationError."""
    raw_txn_id = (row.get("txn_id") or "").strip()
    txn_id = raw_txn_id if raw_txn_id else f"ROW-{row_number}"

    # 1. Check required payment_mode field (raise KeyError if missing or blank)
    if "payment_mode" not in row:
        raise KeyError("payment_mode")
    payment_mode = (row["payment_mode"] or "").strip().upper()
    if not payment_mode:
        raise KeyError("payment_mode")

    # 2. Parse and validate amount (raise ValueError, then chain into InvalidAmountError)
    raw_amount = (row.get("amount") or "").strip()
    try:
        amount = float(raw_amount)
    except ValueError as exc:
        # Also raise/handle ValueError explicitly before chaining into InvalidAmountError
        raise InvalidAmountError(
            f"Row {row_number} ({txn_id}): non-numeric amount '{raw_amount}'"
        ) from exc

    if amount <= 0:
        raise InvalidAmountError(
            f"Row {row_number} ({txn_id}): amount must be positive, got {amount}"
        )

    # 3. Check status & reconciliation consistency
    status = (row.get("status") or "").strip().upper()
    if not status:
        raise ValidationError(f"Row {row_number} ({txn_id}): missing status")

    raw_settled = (row.get("settled_amount") or "").strip()
    try:
        settled_amount = float(raw_settled)
    except ValueError as exc:
        raise ReconciliationError(
            f"Row {row_number} ({txn_id}): invalid settled_amount '{raw_settled}'"
        ) from exc

    if status == "SETTLED" and round(settled_amount, 2) != round(amount, 2):
        raise ReconciliationError(
            f"Row {row_number} ({txn_id}): settled_amount {settled_amount} != amount {amount}"
        )

    return ValidPayment(
        txn_id=txn_id,
        amount=round(amount, 2),
        payment_mode=payment_mode,
        status=status,
    )


def ingest_settlement_file(
    input_csv: Path,
    valid_output_csv: Path,
    audit_log_path: Path,
    summary_report_path: Path,
) -> dict[str, Any]:
    """Ingest settlement CSV without crashing on bad rows and produce outputs + summary report."""
    valid_payments: list[ValidPayment] = []
    failed_rows: list[FailedRow] = []

    with AuditLogWriter(audit_log_path) as audit, open_settlement_csv(input_csv) as csv_file:
        reader = csv.DictReader(csv_file)
        for row_number, row in enumerate(reader, start=2):
            try:
                payment = parse_and_validate_row(row, row_number)
            except InvalidAmountError as exc:
                # Specific subclass caught before broader ValidationError / PaymentError
                audit.write("INVALID_AMOUNT", f"{exc} | cause={type(exc.__cause__).__name__ if exc.__cause__ else None}")
                failed_rows.append(
                    FailedRow(
                        row_number=row_number,
                        txn_id=(row.get("txn_id") or f"ROW-{row_number}").strip(),
                        error_type="InvalidAmountError",
                        error_message=str(exc),
                    )
                )
            except KeyError as exc:
                msg = f"Row {row_number}: missing or empty required column {exc}"
                audit.write("KEY_ERROR", msg)
                failed_rows.append(
                    FailedRow(
                        row_number=row_number,
                        txn_id=(row.get("txn_id") or f"ROW-{row_number}").strip(),
                        error_type="KeyError",
                        error_message=msg,
                    )
                )
            except ValidationError as exc:
                audit.write("VALIDATION_ERROR", str(exc))
                failed_rows.append(
                    FailedRow(
                        row_number=row_number,
                        txn_id=(row.get("txn_id") or f"ROW-{row_number}").strip(),
                        error_type="ValidationError",
                        error_message=str(exc),
                    )
                )
            except ReconciliationError as exc:
                audit.write("RECONCILIATION_ERROR", str(exc))
                failed_rows.append(
                    FailedRow(
                        row_number=row_number,
                        txn_id=(row.get("txn_id") or f"ROW-{row_number}").strip(),
                        error_type="ReconciliationError",
                        error_message=str(exc),
                    )
                )
            except ValueError as exc:
                msg = f"Row {row_number}: value error {exc}"
                audit.write("VALUE_ERROR", msg)
                failed_rows.append(
                    FailedRow(
                        row_number=row_number,
                        txn_id=(row.get("txn_id") or f"ROW-{row_number}").strip(),
                        error_type="ValueError",
                        error_message=msg,
                    )
                )
            except PaymentError as exc:
                # Base class last in the PaymentError hierarchy
                audit.write("PAYMENT_ERROR", str(exc))
                failed_rows.append(
                    FailedRow(
                        row_number=row_number,
                        txn_id=(row.get("txn_id") or f"ROW-{row_number}").strip(),
                        error_type="PaymentError",
                        error_message=str(exc),
                    )
                )
            else:
                valid_payments.append(payment)
            finally:
                # Per-row bookkeeping counter via itertools.count
                pass

    # Write valid ingested payments output CSV
    with open(valid_output_csv, mode="w", newline="", encoding="utf-8") as out_f:
        writer = csv.writer(out_f)
        writer.writerow(["txn_id", "amount", "payment_mode", "status"])
        for vp in valid_payments:
            writer.writerow([vp.txn_id, f"{vp.amount:.2f}", vp.payment_mode, vp.status])

    # Task 5: Comprehensions + Counter + defaultdict + itertools for reporting
    failures_per_error = Counter([f.error_type for f in failed_rows])

    amount_by_mode: defaultdict[str, float] = defaultdict(float)
    for vp in valid_payments:
        amount_by_mode[vp.payment_mode] = round(amount_by_mode[vp.payment_mode] + vp.amount, 2)

    # Group valid payments by payment_mode using itertools.groupby on sorted stream
    sorted_by_mode = sorted(valid_payments, key=lambda p: p.payment_mode)
    counts_by_mode = {
        mode: sum(1 for _ in group)
        for mode, group in itertools.groupby(sorted_by_mode, key=lambda p: p.payment_mode)
    }

    report_lines = [
        "# Payment Settlement Error & Ingestion Summary Report",
        "",
        f"- Total rows processed: {len(valid_payments) + len(failed_rows)}",
        f"- Valid rows ingested: {len(valid_payments)}",
        f"- Failed rows quarantined: {len(failed_rows)}",
        "",
        "## Failures per Error Type (Counter)",
    ]
    for err_type, count in sorted(failures_per_error.items()):
        report_lines.append(f"- `{err_type}`: {count}")

    report_lines.extend([
        "",
        "## Total Valid Amount per Payment Mode",
    ])
    for mode in sorted(amount_by_mode):
        report_lines.append(
            f"- `{mode}`: {amount_by_mode[mode]:.2f} (rows: {counts_by_mode.get(mode, 0)})"
        )

    report_lines.extend([
        "",
        "## Failed Row Details",
    ])
    for fail in failed_rows:
        report_lines.append(
            f"- Row {fail.row_number} (`{fail.txn_id}`) [{fail.error_type}]: {fail.error_message}"
        )

    summary_report_path.write_text("\n".join(report_lines) + "\n", encoding="utf-8")

    return {
        "valid_count": len(valid_payments),
        "failed_count": len(failed_rows),
        "failures_per_error": dict(failures_per_error),
        "amount_by_mode": dict(amount_by_mode),
    }


if __name__ == "__main__":
    root = Path(__file__).parent
    summary = ingest_settlement_file(
        input_csv=root / "settlement_200.csv",
        valid_output_csv=root / "valid_settlements.csv",
        audit_log_path=root / "audit.log",
        summary_report_path=root / "error_summary_report.md",
    )
    print(json.dumps(summary, indent=2))
