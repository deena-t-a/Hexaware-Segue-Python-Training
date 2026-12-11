"""Task 5: Readability, runtime, and peak memory comparison on 100,000 log lines."""

from __future__ import annotations

import time
import tracemalloc


def generate_synthetic_lines(n: int = 100_000) -> list[str]:
    services = ("auth-service", "payment-gateway", "order-service", "inventory-api")
    levels = ("INFO", "INFO", "WARN", "ERROR")
    return [
        f"2026-12-11T10:{(i // 60) % 60:02d}:{i % 60:02d}Z | {levels[i % 4]} | {services[i % 4]} | {(i % 500) + 15.5:.2f}ms | msg-{i}"
        for i in range(n)
    ]


def extract_errors_list_comprehension(lines: list[str]) -> list[tuple[str, float]]:
    """Eager list comprehension: builds the entire filtered list in RAM immediately."""
    return [
        (parts[2], float(parts[3][:-2]))
        for line in lines
        if (parts := [p.strip() for p in line.split("|")])[1] == "ERROR"
    ]


def extract_errors_generator_expression(lines: list[str]) -> float:
    """Lazy generator expression: streams one item at a time with O(1) auxiliary memory."""
    latencies = (
        float(parts[3][:-2])
        for line in lines
        if (parts := [p.strip() for p in line.split("|")])[1] == "ERROR"
    )
    total = 0.0
    count = 0
    for val in latencies:
        total += val
        count += 1
    return round(total / count, 2) if count else 0.0


def extract_errors_explicit_loop(lines: list[str]) -> list[tuple[str, float]]:
    """Explicit for-loop: clear multi-step validation/error handling, eager list storage."""
    results: list[tuple[str, float]] = []
    for line in lines:
        parts = [p.strip() for p in line.split("|")]
        if len(parts) != 5:
            continue
        if parts[1] != "ERROR":
            continue
        try:
            latency = float(parts[3][:-2])
        except ValueError:
            continue
        results.append((parts[2], latency))
    return results


def measure(label: str, fn, lines: list[str]) -> None:
    tracemalloc.start()
    t0 = time.perf_counter()
    output = fn(lines)
    elapsed_ms = (time.perf_counter() - t0) * 1000
    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    size_info = f"items={len(output)}" if isinstance(output, list) else f"avg={output}"
    print(f"{label:<32} | time={elapsed_ms:6.2f} ms | peak_mem={peak_bytes / 1024:7.1f} KiB | {size_info}")


if __name__ == "__main__":
    raw_lines = generate_synthetic_lines(100_000)
    measure("1. List Comprehension (eager)", extract_errors_list_comprehension, raw_lines)
    measure("2. Generator Expression (lazy)", extract_errors_generator_expression, raw_lines)
    measure("3. Explicit For-Loop (eager)", extract_errors_explicit_loop, raw_lines)
