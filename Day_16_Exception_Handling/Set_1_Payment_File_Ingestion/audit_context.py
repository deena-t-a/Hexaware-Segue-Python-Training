"""Context managers and anti-pattern refactoring for payment ingestion."""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import TextIO


class AuditLogWriter:
    """Custom context manager guaranteeing the audit log file is closed on exit."""

    def __init__(self, log_path: Path) -> None:
        self.log_path = log_path
        self._file: TextIO | None = None
        self.is_closed: bool = True

    def __enter__(self) -> AuditLogWriter:
        self._file = open(self.log_path, "w", encoding="utf-8")
        self.is_closed = False
        self.write("AUDIT_START", "Payment settlement audit log opened.")
        return self

    def write(self, event: str, message: str) -> None:
        if self._file is None or self._file.closed:
            raise RuntimeError("Cannot write to a closed audit log.")
        ts = datetime.now(timezone.utc).isoformat()
        self._file.write(f"[{ts}] {event}: {message}\n")
        self._file.flush()

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: object,
    ) -> bool:
        try:
            if self._file is not None and not self._file.closed:
                if exc_type is not None:
                    self.write("AUDIT_ERROR", f"Exited with {exc_type.__name__}: {exc_val}")
                self.write("AUDIT_END", "Payment settlement audit log closed.")
        finally:
            if self._file is not None and not self._file.closed:
                self._file.close()
            self.is_closed = True
        # Never suppress exceptions
        return False


@contextmanager
def open_settlement_csv(csv_path: Path) -> Iterator[TextIO]:
    """contextlib-based context manager opening the settlement CSV safely."""
    handle = open(csv_path, mode="r", newline="", encoding="utf-8")
    try:
        yield handle
    finally:
        handle.close()


# ---------------------------------------------------------------------------
# Task 4: Removing Anti-Patterns (Bare `except:` and Swallowing Exceptions)
# ---------------------------------------------------------------------------
# ANTI-PATTERN BEFORE:
# def parse_row_bad(row):
#     try:
#         return float(row["amount"])
#     except:          # <-- Bare except catches KeyboardInterrupt / SystemExit!
#         pass         # <-- Swallows error silently; hides corrupt data!
#
# WHY THIS IS DANGEROUS:
# 1. A bare `except:` intercepts BaseException subclasses (such as KeyboardInterrupt
#    and SystemExit), breaking graceful process termination and masking bugs.
# 2. Swallowing exceptions with `pass` hides malformed records from operations teams,
#    causing silent revenue/settlement discrepancies.
#
# REFACTORED FIX:
# Catch specific exceptions, log/record context, and raise a domain exception
# chained with `from exc` so the original traceback and root cause are preserved.
