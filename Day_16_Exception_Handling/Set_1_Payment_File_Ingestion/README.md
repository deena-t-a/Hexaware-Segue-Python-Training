# Payment File Ingestion Engine

A fault-tolerant payment settlement ingestion pipeline in Python that processes a 200-row settlement CSV, quarantines malformed records without crashing the job, guarantees audit log closure via context managers, and generates an error and payment-mode summary report.

## Topics Covered
* **Exception Hierarchy & Chaining:** Custom hierarchy (`PaymentError` -> `ValidationError`, `ReconciliationError`, `InvalidAmountError`) with `raise ... from ...` cause chaining and ordered `except` blocks (subclass before base class).
* **Context Managers:** Custom `AuditLogWriter` context manager and `contextlib.contextmanager` CSV reader guaranteeing file closure on normal exit or error.
* **Anti-Pattern Removal:** Replacing bare `except:` and silent exception swallowing with targeted exception handling and explicit logging.
* **Data Aggregation:** Using comprehensions, `Counter`, `defaultdict`, and `itertools` to summarize error counts and total valid amounts per payment mode.

## Files Included
* `exceptions.py` — Custom exception classes (`PaymentError`, `ValidationError`, `ReconciliationError`, `InvalidAmountError`).
* `audit_context.py` — `AuditLogWriter`, `open_settlement_csv`, and notes on removing bare `except` and swallowed-exception anti-patterns.
* `ingest_payments.py` — Settlement ingestion script and report generator.
* `settlement_200.csv` — Input settlement file containing 200 transaction rows.
* `valid_settlements.csv` — Output CSV containing valid ingested transactions.
* `audit.log` — Guaranteed-closed audit log recording ingestion lifecycle events and row failures.
* `error_summary_report.md` — Summary report of row counts, failure counts per error type, total valid amount per payment mode, and failed row details.

## Running
Requires Python 3.10+ (standard library only).

```bash
python3 ingest_payments.py