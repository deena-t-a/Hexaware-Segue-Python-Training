"""Day 16 Set 2 – Server Log Analytics using generators, itertools, defaultdict, and functools.reduce."""

from __future__ import annotations

import itertools
import json
from collections import defaultdict
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import datetime
from functools import reduce
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class LogRecord:
    line_number: int
    timestamp: datetime
    level: str
    service: str
    response_time_ms: float
    message: str


# ---------------------------------------------------------------------------
# Task 1: Lazy generator reading a log file and handling malformed lines
# ---------------------------------------------------------------------------


def parse_log_stream(
    log_path: Path,
    malformed_sink: list[tuple[int, str, str]] | None = None,
) -> Iterator[LogRecord]:
    """Lazily read `log_path` line-by-line and yield valid LogRecord items.

    Malformed lines are recorded in `malformed_sink` (if provided) and skipped
    without interrupting the generator pipeline.
    """
    with open(log_path, mode="r", encoding="utf-8") as handle:
        for line_number, raw_line in enumerate(handle, start=1):
            stripped = raw_line.strip()
            if not stripped:
                continue

            parts = [part.strip() for part in stripped.split("|")]
            if len(parts) != 5:
                if malformed_sink is not None:
                    malformed_sink.append(
                        (line_number, stripped, f"Expected 5 fields, got {len(parts)}")
                    )
                continue

            raw_ts, raw_level, raw_service, raw_latency, message = parts
            try:
                ts = datetime.strptime(raw_ts, "%Y-%m-%dT%H:%M:%SZ")
                if not raw_latency.endswith("ms"):
                    raise ValueError(f"Missing 'ms' unit in latency '{raw_latency}'")
                latency_ms = float(raw_latency[:-2])
                if latency_ms < 0:
                    raise ValueError(f"Negative latency {latency_ms}")
                if not raw_level or not raw_service:
                    raise ValueError("Empty log level or service name")
            except ValueError as exc:
                if malformed_sink is not None:
                    malformed_sink.append((line_number, stripped, str(exc)))
                continue

            yield LogRecord(
                line_number=line_number,
                timestamp=ts,
                level=raw_level.upper(),
                service=raw_service,
                response_time_ms=latency_ms,
                message=message,
            )


# ---------------------------------------------------------------------------
# Task 2: itertools.groupby (on sorted data), chain, and islice
# ---------------------------------------------------------------------------


def analyze_errors_with_itertools(
    records: list[LogRecord],
    first_n: int = 10,
) -> tuple[dict[str, int], list[LogRecord]]:
    """Compute error counts per hour and extract the first N errors using itertools."""
    # Separate ERROR and CRITICAL streams and unify them with itertools.chain
    error_only = (r for r in records if r.level == "ERROR")
    critical_only = (r for r in records if r.level == "CRITICAL")
    combined_error_stream = itertools.chain(error_only, critical_only)

    # Sort chronologically before applying itertools.groupby
    sorted_errors = sorted(combined_error_stream, key=lambda r: (r.timestamp, r.line_number))

    hour_key = lambda r: r.timestamp.strftime("%Y-%m-%d %H:00")
    errors_per_hour: dict[str, int] = {
        hour: sum(1 for _ in group)
        for hour, group in itertools.groupby(sorted_errors, key=hour_key)
    }

    # Use itertools.islice to lazily slice the first 10 error records
    first_ten_errors = list(itertools.islice(sorted_errors, first_n))
    return errors_per_hour, first_ten_errors


# ---------------------------------------------------------------------------
# Task 3: defaultdict(list) grouping + dictionary comprehension for averages
# ---------------------------------------------------------------------------


def group_errors_and_avg_latency(
    records: list[LogRecord],
) -> tuple[dict[str, list[LogRecord]], dict[str, float]]:
    """Group error records by service via defaultdict(list) and compute avg response time per service."""
    errors_by_service: defaultdict[str, list[LogRecord]] = defaultdict(list)
    latencies_by_service: defaultdict[str, list[float]] = defaultdict(list)

    for rec in records:
        latencies_by_service[rec.service].append(rec.response_time_ms)
        if rec.level in {"ERROR", "CRITICAL"}:
            errors_by_service[rec.service].append(rec)

    avg_response_by_service: dict[str, float] = {
        service: round(sum(times) / len(times), 2)
        for service, times in sorted(latencies_by_service.items())
        if times
    }

    return dict(errors_by_service), avg_response_by_service


# ---------------------------------------------------------------------------
# Task 4: functools.reduce vs built-in max() for maximum response time
# ---------------------------------------------------------------------------


def compute_max_response_times(records: list[LogRecord]) -> dict[str, Any]:
    """Compute max response time with functools.reduce and verify against built-in max()."""
    if not records:
        raise ValueError("Cannot compute maximum response time on empty record list.")

    # Using functools.reduce
    max_via_reduce = reduce(
        lambda best, rec: rec if rec.response_time_ms > best.response_time_ms else best,
        records,
    )

    # Using built-in max()
    max_via_builtin = max(records, key=lambda rec: rec.response_time_ms)

    assert max_via_reduce.response_time_ms == max_via_builtin.response_time_ms
    return {
        "max_ms_reduce": max_via_reduce.response_time_ms,
        "max_ms_builtin": max_via_builtin.response_time_ms,
        "slowest_service": max_via_builtin.service,
        "slowest_line": max_via_builtin.line_number,
        "matches_builtin": max_via_reduce.response_time_ms == max_via_builtin.response_time_ms,
    }


def run_analytics(log_path: Path) -> dict[str, Any]:
    malformed: list[tuple[int, str, str]] = []
    # Consume generator lazily into a list for multi-pass reporting
    valid_records = list(parse_log_stream(log_path, malformed_sink=malformed))

    errors_per_hour, first_10_errors = analyze_errors_with_itertools(valid_records, first_n=10)
    errors_by_service, avg_latency_by_service = group_errors_and_avg_latency(valid_records)
    max_stats = compute_max_response_times(valid_records)

    return {
        "total_valid_records": len(valid_records),
        "malformed_lines_skipped": len(malformed),
        "errors_per_hour": errors_per_hour,
        "first_10_errors": [
            {
                "line": e.line_number,
                "timestamp": e.timestamp.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "level": e.level,
                "service": e.service,
                "response_time_ms": e.response_time_ms,
                "message": e.message,
            }
            for e in first_10_errors
        ],
        "error_counts_by_service": {svc: len(errs) for svc, errs in sorted(errors_by_service.items())},
        "avg_response_time_ms_by_service": avg_latency_by_service,
        "max_response_time_comparison": max_stats,
    }


if __name__ == "__main__":
    summary = run_analytics(Path(__file__).parent / "sample_server.log")
    print(json.dumps(summary, indent=2))
