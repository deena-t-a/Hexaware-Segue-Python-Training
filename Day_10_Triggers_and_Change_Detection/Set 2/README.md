# Day 10 – Set 2: Bank Account Balance Guard (SQL Server 2025 & MongoDB 8.0)

---

## 1. Repository / Submission Contents

| File Name | Tasks Covered | Description |
| :--- | :---: | :--- |
| `triggers.sql` | **Tasks 1 & 2** | Creates `accounts`, `account_transaction`, and `transaction_audit`; defines set-based `AFTER INSERT, UPDATE, DELETE` audit trigger and `INSTEAD OF UPDATE` trigger on `vw_accounts` blocking negative `SAVINGS` balances via `THROW 56001`. |
| `test_evidence.sql` | **Tasks 3 & 4** | Verifies audit capture across `INSERT`/`UPDATE`/`DELETE`; runs a 5-account batch update where 1 account violates the balance rule (proving full batch rollback); demonstrates recursive trigger loop prevention with `TRIGGER_NESTLEVEL()`. |
| `watch_alerts.js` | **Task 5** | MongoDB 8.0 `mongosh` script opening a Change Stream on `fraud_alerts` filtered to `insert` operations and printing incoming fraud alerts in real time. |
| `trigger_limits_note.md` | **Tasks 4 & 5** | Technical note on nested/recursive triggers, the 32-level nesting limit, loop prevention strategies, and SQL Triggers vs. MongoDB Change Streams. |
| `README.md` | **Overview** | Submission guide and execution instructions. |

---

## 2. How to Execute & Verify

### A. SQL Server 2025 (SSMS / Azure Data Studio)
Run the scripts in this order:
1. **`triggers.sql`** — Creates the banking schema, seed accounts, view, and triggers.
2. **`test_evidence.sql`** — Executes audit tests, the 5-account batch update failure & valid retry, and the recursive loop prevention demo.

### B. MongoDB 8.0 (`mongosh`)
1. Ensure MongoDB 8.0 is running as a Replica Set (`mongod --replSet rs0` with `rs.initiate()`).
2. Execute the Change Stream script:
   ```bash
   mongosh --file watch_alerts.js