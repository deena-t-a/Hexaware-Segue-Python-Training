"""Functional Python sales analytics engine using comprehensions, itertools, Counter, and statistics."""

from __future__ import annotations

import itertools
import statistics
from collections import Counter
from typing import Any

from models_and_errors import DataQualityError, SalesRecord


def validate_and_load_records(
    raw_rows: list[dict[str, object]],
) -> tuple[list[SalesRecord], list[tuple[str, str]]]:
    """Validate raw rows, raising and catching DataQualityError on missing prices without halting."""
    valid_records: list[SalesRecord] = []
    quarantined_errors: list[tuple[str, str]] = []

    for row in raw_rows:
        order_id = str(row.get("order_id", "UNKNOWN"))
        try:
            raw_price = row.get("unit_price")
            if raw_price is None or (isinstance(raw_price, str) and not raw_price.strip()):
                raise DataQualityError(f"Order {order_id}: missing unit_price")
            price = float(raw_price)  # type: ignore[arg-type]
            if price <= 0:
                raise DataQualityError(f"Order {order_id}: non-positive unit_price ({price})")

            record = SalesRecord(
                order_id=order_id,
                order_date=str(row["order_date"]),
                customer_id=str(row["customer_id"]),
                customer_name=str(row["customer_name"]),
                category=str(row["category"]),
                region=str(row["region"]),
                city=str(row["city"]),
                quantity=int(row["quantity"]),  # type: ignore[arg-type]
                unit_price=price,
            )
        except DataQualityError as exc:
            quarantined_errors.append((order_id, str(exc)))
            continue
        else:
            valid_records.append(record)

    return valid_records, quarantined_errors


# ---------------------------------------------------------------------------
# Task 1: Six analytics functions (comprehensions, generator exprs, itertools, Counter)
# ---------------------------------------------------------------------------


def revenue_per_category(records: list[SalesRecord]) -> dict[str, float]:
    """1. Total revenue per product category using itertools.groupby + dict comprehension."""
    sorted_by_cat = sorted(records, key=lambda r: r.category)
    return {
        category: round(sum(r.line_total for r in group), 2)
        for category, group in itertools.groupby(sorted_by_cat, key=lambda r: r.category)
    }


def top_n_customers(records: list[SalesRecord], n: int = 3) -> list[tuple[str, float]]:
    """2. Top-N customers by total spend using Counter accumulation and generator expression."""
    spend_counter: Counter[str] = Counter()
    for r in records:
        spend_counter[f"{r.customer_id}:{r.customer_name}"] += round(r.line_total, 2)
    return [(cust, round(total, 2)) for cust, total in spend_counter.most_common(n)]


def partition_high_low_orders(
    records: list[SalesRecord],
    threshold: float = 2500.0,
) -> dict[str, list[str]]:
    """3. Pass/fail-style partition into HIGH (>= threshold) and LOW (< threshold) order IDs."""
    return {
        "HIGH": [r.order_id for r in records if r.line_total >= threshold],
        "LOW": [r.order_id for r in records if r.line_total < threshold],
    }


def month_wise_sales(records: list[SalesRecord]) -> dict[str, float]:
    """4. Chronological month-wise total sales using itertools.groupby + generator expression."""
    sorted_by_month = sorted(records, key=lambda r: r.order_month)
    return {
        month: round(sum(r.line_total for r in group), 2)
        for month, group in itertools.groupby(sorted_by_month, key=lambda r: r.order_month)
    }


def repeat_customers(records: list[SalesRecord]) -> dict[str, int]:
    """5. Customers with > 1 order using Counter and dictionary comprehension."""
    order_counts = Counter(f"{r.customer_id}:{r.customer_name}" for r in records)
    return {
        cust: count
        for cust, count in sorted(order_counts.items())
        if count > 1
    }


def average_basket(records: list[SalesRecord]) -> float:
    """6. Mean order value across all valid orders using statistics.mean and generator expression."""
    if not records:
        return 0.0
    return round(statistics.mean(r.line_total for r in records), 2)


# ---------------------------------------------------------------------------
# Task 2: Multi-level grouping (region -> city -> order count) via nested dict comprehension
# ---------------------------------------------------------------------------


def region_city_order_counts(records: list[SalesRecord]) -> dict[str, dict[str, int]]:
    """Multi-level grouping (region -> city -> order count) using nested dictionary comprehensions."""
    regions = sorted({r.region for r in records})
    return {
        region: {
            city: sum(1 for r in records if r.region == region and r.city == city)
            for city in sorted({r.city for r in records if r.region == region})
        }
        for region in regions
    }


def run_all_python_analytics(raw_rows: list[dict[str, object]]) -> dict[str, Any]:
    valid_records, errors = validate_and_load_records(raw_rows)
    return {
        "valid_row_count": len(valid_records),
        "quarantined_errors": errors,
        "revenue_per_category": revenue_per_category(valid_records),
        "top_3_customers": top_n_customers(valid_records, n=3),
        "order_partition_2500": partition_high_low_orders(valid_records, threshold=2500.0),
        "month_wise_sales": month_wise_sales(valid_records),
        "repeat_customers": repeat_customers(valid_records),
        "average_basket": average_basket(valid_records),
        "region_city_order_counts": region_city_order_counts(valid_records),
    }
