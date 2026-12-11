"""Executes equivalent SQL queries (matching Day 6 SQL Server report) and reconciles against Python."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

from python_analytics import run_all_python_analytics
from sample_sales_data import RAW_SALES_ROWS

# Equivalent SQL queries (ANSI SQL / T-SQL compatible)
SQL_QUERIES: dict[str, str] = {
    "revenue_per_category": """
        SELECT category, ROUND(SUM(quantity * unit_price), 2) AS revenue
        FROM sales_orders
        WHERE unit_price IS NOT NULL AND unit_price > 0
        GROUP BY category
        ORDER BY category ASC;
    """,
    "top_3_customers": """
        SELECT customer_id || ':' || customer_name AS customer_key,
               ROUND(SUM(quantity * unit_price), 2) AS total_spend
        FROM sales_orders
        WHERE unit_price IS NOT NULL AND unit_price > 0
        GROUP BY customer_id, customer_name
        ORDER BY total_spend DESC, customer_key ASC
        LIMIT 3;
    """,
    "order_partition_2500": """
        SELECT CASE WHEN (quantity * unit_price) >= 2500.0 THEN 'HIGH' ELSE 'LOW' END AS bucket,
               order_id
        FROM sales_orders
        WHERE unit_price IS NOT NULL AND unit_price > 0
        ORDER BY bucket ASC, order_id ASC;
    """,
    "month_wise_sales": """
        SELECT SUBSTR(order_date, 1, 7) AS order_month,
               ROUND(SUM(quantity * unit_price), 2) AS monthly_sales
        FROM sales_orders
        WHERE unit_price IS NOT NULL AND unit_price > 0
        GROUP BY SUBSTR(order_date, 1, 7)
        ORDER BY order_month ASC;
    """,
    "repeat_customers": """
        SELECT customer_id || ':' || customer_name AS customer_key,
               COUNT(*) AS order_count
        FROM sales_orders
        WHERE unit_price IS NOT NULL AND unit_price > 0
        GROUP BY customer_id, customer_name
        HAVING COUNT(*) > 1
        ORDER BY customer_key ASC;
    """,
    "average_basket": """
        SELECT ROUND(AVG(quantity * unit_price), 2) AS avg_basket
        FROM sales_orders
        WHERE unit_price IS NOT NULL AND unit_price > 0;
    """,
    "region_city_order_counts": """
        SELECT region, city, COUNT(*) AS order_count
        FROM sales_orders
        WHERE unit_price IS NOT NULL AND unit_price > 0
        GROUP BY region, city
        ORDER BY region ASC, city ASC;
    """,
    # Unfiltered SQL query illustrating why SQL AVG/COUNT diverges if NULL prices are NOT excluded
    "unfiltered_sql_average_basket": """
        SELECT ROUND(AVG(COALESCE(quantity * unit_price, 0)), 2) AS avg_basket_with_null_as_zero
        FROM sales_orders;
    """,
}


def run_sql_analytics(raw_rows: list[dict[str, object]]) -> dict[str, Any]:
    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE sales_orders (
            order_id TEXT PRIMARY KEY,
            order_date TEXT NOT NULL,
            customer_id TEXT NOT NULL,
            customer_name TEXT NOT NULL,
            category TEXT NOT NULL,
            region TEXT NOT NULL,
            city TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price REAL
        );
        """
    )
    cur.executemany(
        """
        INSERT INTO sales_orders VALUES (
            :order_id, :order_date, :customer_id, :customer_name,
            :category, :region, :city, :quantity, :unit_price
        );
        """,
        raw_rows,
    )
    conn.commit()

    rev_by_cat = {
        row[0]: float(row[1]) for row in cur.execute(SQL_QUERIES["revenue_per_category"]).fetchall()
    }
    top_3 = [
        (row[0], float(row[1])) for row in cur.execute(SQL_QUERIES["top_3_customers"]).fetchall()
    ]

    partition: dict[str, list[str]] = {"HIGH": [], "LOW": []}
    for bucket, oid in cur.execute(SQL_QUERIES["order_partition_2500"]).fetchall():
        partition[bucket].append(oid)

    monthly = {
        row[0]: float(row[1]) for row in cur.execute(SQL_QUERIES["month_wise_sales"]).fetchall()
    }
    repeats = {
        row[0]: int(row[1]) for row in cur.execute(SQL_QUERIES["repeat_customers"]).fetchall()
    }
    avg_basket = float(cur.execute(SQL_QUERIES["average_basket"]).fetchone()[0])
    unfiltered_avg_basket = float(
        cur.execute(SQL_QUERIES["unfiltered_sql_average_basket"]).fetchone()[0]
    )

    region_city: dict[str, dict[str, int]] = {}
    for region, city, cnt in cur.execute(SQL_QUERIES["region_city_order_counts"]).fetchall():
        region_city.setdefault(region, {})[city] = int(cnt)

    conn.close()
    return {
        "revenue_per_category": rev_by_cat,
        "top_3_customers": top_3,
        "order_partition_2500": partition,
        "month_wise_sales": monthly,
        "repeat_customers": repeats,
        "average_basket": avg_basket,
        "region_city_order_counts": region_city,
        "unfiltered_sql_average_basket": unfiltered_avg_basket,
    }


def reconcile() -> dict[str, Any]:
    py_res = run_all_python_analytics(RAW_SALES_ROWS)
    sql_res = run_sql_analytics(RAW_SALES_ROWS)

    metrics = [
        "revenue_per_category",
        "top_3_customers",
        "order_partition_2500",
        "month_wise_sales",
        "repeat_customers",
        "average_basket",
        "region_city_order_counts",
    ]

    comparisons = {}
    for key in metrics:
        comparisons[key] = {
            "python": py_res[key],
            "sql": sql_res[key],
            "exact_match": py_res[key] == sql_res[key],
        }

    return {
        "quarantined_errors": py_res["quarantined_errors"],
        "comparisons": comparisons,
        "unfiltered_sql_average_basket": sql_res["unfiltered_sql_average_basket"],
    }


if __name__ == "__main__":
    print(json.dumps(reconcile(), indent=2))
