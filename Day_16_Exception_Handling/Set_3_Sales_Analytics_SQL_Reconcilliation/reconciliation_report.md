# Sales Analytics: Python vs. SQL Results Table & Reconciliation Note

## 1. Data Quality Handling (`DataQualityError`)
* Total raw rows ingested: **14**
* Valid rows processed: **12**
* Quarantined rows caught via `DataQualityError` (pipeline continued without crashing):
  * `SO-BAD-1` — `Order SO-BAD-1: missing unit_price`
  * `SO-BAD-2` — `Order SO-BAD-2: missing unit_price`

---

## 2. Results Table: Python vs. SQL Server Query Output

| Metric / Task | Python Functional Output | Equivalent SQL Output | Status |
| :--- | :--- | :--- | :--- |
| **1. Revenue per Category** | `Apparel: 7200.00`<br>`Electronics: 15700.00`<br>`Groceries: 3700.00`<br>`Home: 5200.00` | `Apparel: 7200.00`<br>`Electronics: 15700.00`<br>`Groceries: 3700.00`<br>`Home: 5200.00` | **Exact Match** |
| **2. Top-3 Customers** | `1. C04:Meera (7400.00)`<br>`2. C01:Aarav (6800.00)`<br>`3. C03:Kabir (6700.00)` | `1. C04:Meera (7400.00)`<br>`2. C01:Aarav (6800.00)`<br>`3. C03:Kabir (6700.00)` | **Exact Match** |
| **3. High/Low Partition (`>= 2500`)** | `HIGH`: `['SO-1001', 'SO-1004', 'SO-1006', 'SO-1007', 'SO-1008', 'SO-1011']`<br>`LOW`: `['SO-1002', 'SO-1003', 'SO-1005', 'SO-1009', 'SO-1010', 'SO-1012']` | `HIGH`: `['SO-1001', 'SO-1004', 'SO-1006', 'SO-1007', 'SO-1008', 'SO-1011']`<br>`LOW`: `['SO-1002', 'SO-1003', 'SO-1005', 'SO-1009', 'SO-1010', 'SO-1012']` | **Exact Match** |
| **4. Month-Wise Sales** | `2026-01: 6400.00`<br>`2026-02: 12700.00`<br>`2026-03: 12700.00` | `2026-01: 6400.00`<br>`2026-02: 12700.00`<br>`2026-03: 12700.00` | **Exact Match** |
| **5. Repeat Customers (`> 1` order)** | `C01:Aarav: 3`<br>`C02:Diya: 2`<br>`C03:Kabir: 2`<br>`C04:Meera: 2` | `C01:Aarav: 3`<br>`C02:Diya: 2`<br>`C03:Kabir: 2`<br>`C04:Meera: 2` | **Exact Match** |
| **6. Average Basket (`statistics.mean`)** | `2650.00` (over 12 valid rows) | `2650.00` (`WHERE unit_price IS NOT NULL`)<br>*(`2271.43` if `COALESCE(..., 0)` includes the 2 bad rows)* | **Exact Match** *(when NULLs excluded)* |
| **7. Region → City → Order Count** | `North`: `{'Delhi': 1, 'Jaipur': 1}`<br>`South`: `{'Bengaluru': 2, 'Chennai': 4}`<br>`West`: `{'Mumbai': 2, 'Pune': 2}` | `North`: `{'Delhi': 1, 'Jaipur': 1}`<br>`South`: `{'Bengaluru': 2, 'Chennai': 4}`<br>`West`: `{'Mumbai': 2, 'Pune': 2}` | **Exact Match** |

---

## 3. Note on SQL Reconciliation & Potential Differences

1. **`NULL` / Missing Price Handling (`WHERE unit_price IS NOT NULL` vs. `COALESCE`):**
   * In SQL, `SUM()` and `AVG()` ignore `NULL` expressions, whereas `COUNT(*)` counts rows with `NULL` prices unless filtered with `WHERE unit_price IS NOT NULL AND unit_price > 0`.
   * If a legacy SQL Server report wraps nullable prices in `ISNULL(unit_price, 0)` / `COALESCE(unit_price, 0)`, the two corrupt orders (`SO-BAD-1`, `SO-BAD-2`) remain in the denominator, lowering Average Basket from **`2650.00`** (`31800 / 12`) to **`2271.43`** (`31800 / 14`) and inflating `North -> Delhi` and `West -> Mumbai` order counts by `+1` each. Quarantining bad rows in Python via `DataQualityError` and adding `WHERE unit_price IS NOT NULL AND unit_price > 0` in SQL aligns both pipelines cleanly.
2. **Tie-Breaking Order in Top-N Queries:**
   * Python's `Counter.most_common(n)` preserves insertion order on ties, whereas SQL Server `SELECT TOP (N)` without a deterministic secondary `ORDER BY` key can return tied customers in arbitrary scan order. Adding a secondary sort key (`ORDER BY total_spend DESC, customer_key ASC`) guarantees identical deterministic output.
3. **Floating-Point Rounding (`ROUND(..., 2)`):**
   * Python `float` binary arithmetic can accumulate representation drift (`0.1 + 0.2 = 0.30000000000000004`), whereas SQL Server `DECIMAL(12, 2)` uses exact base-10 arithmetic. Rounding each line total and aggregate to 2 decimal places (`round(..., 2)` / `ROUND(..., 2)`) eliminates penny-level reconciliation drift.

---

## 4. When a Plain `for` Loop Is Better Than a Comprehension

* **Exception Handling & Quarantining (`try/except`):** Comprehensions cannot contain `try/except` statements cleanly. In `validate_and_load_records()`, a plain `for` loop is superior because it catches `DataQualityError` per row, records the offending `order_id` in `quarantined_errors`, and continues processing valid rows.
* **Single-Pass Multi-Output Accumulation:** Computing multiple distinct aggregates simultaneously (e.g., updating a `Counter`, logging bad rows, and building a valid list in one pass over a huge stream) is clearer and avoids re-iterating the dataset multiple times compared to separate comprehensions.
* **Complex Multi-Branch Logic:** When transformation requires intermediate variables, multi-step validation, or side-effect audit logging, an explicit `for` loop is far easier to read, debug, and step through than a deeply nested comprehension.
