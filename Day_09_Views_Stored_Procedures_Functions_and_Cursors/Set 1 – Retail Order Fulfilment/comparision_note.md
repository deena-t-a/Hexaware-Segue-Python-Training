# Technical Comparison Note – Retail Order Fulfilment
**Scenario:** Day 9 – Set 1 (SQL Server 2025 & MongoDB 8.0)

---

## 1. Cursor-Based vs. Set-Based Operations (Task 4)

In `cursor.sql`, both `usp_FlagOverdueOrders_Cursor` and `usp_FlagOverdueOrders_SetBased` identify orders stuck in `PENDING` status for more than 3 days and insert escalation rows into `dbo.OrderFollowUps`. However, their internal execution models differ fundamentally:

| Dimension | Cursor-Based (`usp_FlagOverdueOrders_Cursor`) | Set-Based (`usp_FlagOverdueOrders_SetBased`) |
| :--- | :--- | :--- |
| **Execution Model** | **Procedural / Row-by-Row (RBAR – Row By Agonizing Row):** Fetches one row at a time into T-SQL variables and fires a separate `INSERT` per iteration. | **Declarative / Bulk Set Operation:** Evaluates the entire qualifying result set at once and executes a single bulk `INSERT ... SELECT`. |
| **Transaction Log & I/O Overhead** | Generates $N$ individual transaction log commits/flushes and $N$ context switches between the SQL engine and procedural loop. | Generates a **single** set-based log operation with minimal page latches and far fewer I/O round-trips. |
| **Query Optimizer Utilization** | Cannot optimize across rows; locks into a fixed execution plan (`FAST_FORWARD`) for the lifetime of the cursor. | SQL Server's Query Optimizer chooses optimal hash/merge joins, parallelism, and batch-mode execution across all rows. |
| **Memory & Locking Footprint** | Allocates cursor structures in `tempdb` / memory and holds resources open across loop iterations. | Acquires and releases locks in a single atomic sweep, minimizing blocking duration. |
| **When to Use** | Only when strictly sequential row-dependent logic is unavoidable (e.g., calling an external system stored procedure per row or complex running state that window functions cannot express). | **Default choice (99% of SQL workloads)**—especially for filtering, joining, aggregating, and bulk inserting/updating records. |

---

## 2. Stored Procedures vs. Functions in SQL Server 2025 (Task 3)

In `procedures.sql`, we created `usp_PlaceOrder` (Stored Procedure), `fn_OrderTotalWithTax` (Scalar Function), and `fn_GetCustomerOrders` (Inline Table-Valued Function).

| Feature | Stored Procedure (`usp_PlaceOrder`) | Scalar Function (`fn_OrderTotalWithTax`) | Inline TVF (`fn_GetCustomerOrders`) |
| :--- | :--- | :--- | :--- |
| **Database Modifications (`INSERT`/`UPDATE`/`DELETE`)** | **Allowed** (can modify tables, manage transactions, and update stock). | **Strictly Prohibited** (read-only; cannot cause side effects). | **Strictly Prohibited** (read-only single `RETURN (SELECT ...)`). |
| **Transaction & Error Handling (`TRY...CATCH`)** | **Supported** (`BEGIN TRAN`, `COMMIT`, `ROLLBACK`, `THROW`). | **Not Supported** (`TRY...CATCH` is illegal inside UDFs). | **Not Supported**. |
| **Output Parameters** | **Supported** (e.g., `@NewOrderID INT OUTPUT`). | Returns a single scalar value only. | Returns a tabular rowset (`TABLE`). |
| **Composable inside SQL Queries (`SELECT`/`JOIN`/`APPLY`)** | **Cannot** be called directly inside a `SELECT` or `WHERE` clause. | **Can** be called inline inside `SELECT` lists (note: SQL Server 2019+ Scalar UDF Inlining optimizes simple scalar UDFs, though complex ones can still throttle parallelism). | **Can** be joined directly using `CROSS APPLY` / `OUTER APPLY`; the optimizer expands it inline into the outer query plan like a parameterized view—zero function-call overhead. |

---

## 3. SQL Server 2025 Views vs. MongoDB 8.0 Views (Task 5)

| Dimension | SQL Server 2025 View (`vw_order_summary`, `vw_active_standard_products`) | MongoDB 8.0 View (`db.createView("vw_order_status_counts", ...)`) |
| :--- | :--- | :--- |
| **Underlying Definition** | Defined by a declarative **T-SQL `SELECT` query** over relational tables. | Defined by an **Aggregation Pipeline** (`$group`, `$project`, `$sort`, `$lookup`, etc.) over a source collection or another view. |
| **Storage & Materialization** | Standard views are virtual (computed on read). Can optionally be persisted on disk with a unique clustered index (**Indexed / Materialized View**). | Standard views are **strictly non-materialized** (computed on-demand when queried). For persisted pre-aggregated results, MongoDB uses `$merge` or `$out` (**On-Demand Materialized Views**). |
| **Updatability (`INSERT` / `UPDATE` / `DELETE`)** | **Updatable** when referencing a single base table without aggregates/distinct, and supports **`WITH CHECK OPTION`** to enforce `WHERE` predicates on writes. | **Strictly Read-Only.** Any write operation (`insertOne`, `updateOne`, `deleteOne`) against a MongoDB view immediately throws an error (`Namespace ... is a view, not a collection`). |
| **Indexing** | Standard views inherit base-table indexes; Indexed Views maintain their own dedicated B-tree indexes. | Views **cannot have their own indexes**; queries against a view rely entirely on indexes defined on the underlying source collection (especially before `$group` or `$sort` stages). |
| **Security & Schema Abstraction** | Hides sensitive columns (`CostPrice`, `SupplierName`) and restricts row access via column-level permissions and `WITH CHECK OPTION`. | Exposes a shaped projection (`$project`) or redacted fields without granting users direct read access to the raw source collection. |