# Day 10 – Set 1: Retail Price Change Audit (SQL Server 2025 & MongoDB 8.0)

---

## 1. Repository / Submission Contents

| File Name | Tasks Covered | Description |
| :--- | :---: | :--- |
| `triggers.sql` | **Tasks 1 & 2** | Creates `product_price`, `price_audit`, and `rejected_price_attempts`; defines set-based `AFTER UPDATE` trigger (`trg_product_price_Audit`) and `INSTEAD OF UPDATE` trigger (`trg_vw_product_price_ValidateCost`) blocking below-cost prices. |
| `test_evidence.sql` | **Task 3** | Executes single-row valid update, single-row below-cost rejection, and multi-row mixed batch updates, outputting final audit and rejection logs. |
| `watch_changes.js` | **Task 5A** | MongoDB 8.0 `mongosh` script enabling `changeStreamPreAndPostImages` on `products`, opening a filtered Change Stream (`watch()`), and printing old/new prices on updates. |
| `pitfalls_note.md` | **Tasks 4 & 5B** | Analysis of trigger risks (hidden logic, cascading), when application code is preferable, MongoDB replica set prerequisites, and Change Streams vs. SQL Triggers. |
| `README.md` | **Overview** | Submission guide and execution instructions. |

---

## 2. How to Execute & Verify

### A. SQL Server 2025 (SSMS / Azure Data Studio)
Run the scripts in this order:
1. **`triggers.sql`** — Creates the tables, seed products, view, and both triggers.
2. **`test_evidence.sql`** — Runs single-row and multi-row tests and displays `dbo.product_price`, `dbo.price_audit`, and `dbo.rejected_price_attempts`.

### B. MongoDB 8.0 (`mongosh`)
1. Ensure MongoDB 8.0 is running as a Replica Set (`mongod --replSet rs0` with `rs.initiate()`).
2. Execute the Change Stream script:
   ```bash
   mongosh --file watch_changes.js