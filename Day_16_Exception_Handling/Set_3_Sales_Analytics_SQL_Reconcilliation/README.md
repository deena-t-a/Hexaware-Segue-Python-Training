# Sales Analytics and SQL Reconciliation

A Python sales analytics suite that replicates a SQL Server sales report using functional programming constructs (`itertools`, `Counter`, comprehensions, generator expressions, `statistics.mean`), handles bad records via a custom `DataQualityError`, and reconciles every output against equivalent SQL queries.

## Tasks Implemented
1. **Six Functional Analytics Functions (`python_analytics.py`):**
   * `revenue_per_category()` — `itertools.groupby` + dictionary comprehension.
   * `top_n_customers()` — `Counter` accumulation + list comprehension.
   * `partition_high_low_orders()` — Pass/fail-style `HIGH` / `LOW` order partitioning.
   * `month_wise_sales()` — Chronological `itertools.groupby` + generator expression.
   * `repeat_customers()` — `Counter` + dictionary comprehension (`count > 1`).
   * `average_basket()` — `statistics.mean` over a generator expression.
2. **Multi-Level Grouping (`python_analytics.py`):** `region_city_order_counts()` builds a nested `region -> city -> order count` mapping via nested dictionary comprehensions.
3. **Data Quality Resilience (`python_analytics.py` & `models_and_errors.py`):** Raises and catches `DataQualityError` when `unit_price` is missing (`None`), quarantining bad rows while allowing valid records to complete.
4. **Python vs. SQL Reconciliation (`sql_queries_and_reconcile.py` & `reconciliation_report.md`):** Executes equivalent SQL queries and compares every metric side by side, documenting `NULL`-handling, tie-breaking, and rounding rules.
5. **Loop vs. Comprehension Guidance (`reconciliation_report.md`):** Explains when explicit `for` loops outperform comprehensions.

## Files Included
* `models_and_errors.py` — `SalesRecord` dataclass and `DataQualityError` custom exception.
* `sample_sales_data.py` — Sample retail orders including 2 records with missing prices.
* `python_analytics.py` — Validation loader and all 7 analytical functions.
* `sql_queries_and_reconcile.py` — Equivalent SQL queries and automated Python-vs-SQL reconciliation runner.
* `reconciliation_report.md` — Side-by-side results table, reconciliation notes, and plain-loop vs. comprehension comparison.
* `README.md` — Project summary and usage instructions.

## Running
Requires Python 3.10+ (standard library only).

```bash
python3 sql_queries_and_reconcile.py
```
