# Day 9 – Set 1: Retail Order Fulfilment (SQL Server 2025 & MongoDB 8.0)
 

---

## 1. Repository / Submission Contents

| File Name | Tasks Covered | Description |
| :--- | :---: | :--- |
| `views.sql` | **Task 1** | Sets up `Customers`, `Products`, `Orders`, `OrderLines`, and `OrderFollowUps`; creates `vw_order_summary` (hiding `CostPrice` and `SupplierName`), `vw_low_stock`, and `vw_active_standard_products` demonstrating `WITH CHECK OPTION`. |
| `procedures.sql` | **Tasks 2 & 3** | Defines `dbo.usp_PlaceOrder` (atomic stock check, order/line insert, stock decrement, and `@NewOrderID OUTPUT`), scalar function `dbo.fn_OrderTotalWithTax`, and inline TVF `dbo.fn_GetCustomerOrders`. |
| `cursor.sql` | **Task 4** | Implements `dbo.usp_FlagOverdueOrders_Cursor` to escalate orders `PENDING` > 3 days row-by-row, followed by `dbo.usp_FlagOverdueOrders_SetBased` achieving the same result in one set-based `INSERT ... SELECT`. |
| `mongo_view.js` | **Task 5A** | MongoDB 8.0 `mongosh` script creating `vw_order_status_counts` via `db.createView()`, verifying read-only behavior, and confirming dynamic aggregation updates when new orders arrive. |
| `comparison_note.md` | **Tasks 3, 4 & 5B** | Structured engineering comparisons: Cursor vs. Set-Based execution, Stored Procedures vs. Scalar/Inline TVFs, and SQL Server Views vs. MongoDB Views. |
| `README.md` | **Overview** | Submission guide and execution instructions. |

---

## 2. How to Execute & Verify

### A. SQL Server 2025 (SSMS / Azure Data Studio)
Run the SQL scripts in this exact order on your target database:
1. **`views.sql`** — Creates the tables, seeds sample data, and tests all three views (including the `WITH CHECK OPTION` error block).
2. **`procedures.sql`** — Creates and tests `usp_PlaceOrder` (both valid checkout with `OUTPUT` ID and insufficient-stock rollback) alongside `fn_OrderTotalWithTax` and `fn_GetCustomerOrders`.
3. **`cursor.sql`** — Runs the cursor procedure and the set-based rewrite against overdue `PENDING` orders.

### B. MongoDB 8.0 (`mongosh`)
Run the script directly via MongoDB Shell (works on standalone or replica set instances):
```bash
mongosh --file mongo_view.js