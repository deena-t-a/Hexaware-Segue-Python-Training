# Day 10 – Set 3: Hospital Bed Capacity Control (SQL Server 2025 & MongoDB 8.0)

---

## 1. Repository / Submission Contents

| File Name | Tasks Covered | Description |
| :--- | :---: | :--- |
| `triggers.sql` | **Tasks 1 & 2** | Creates `wards`, `admissions`, and `admission_audit`; defines set-based `INSTEAD OF INSERT` trigger (`trg_admissions_CheckWardCapacity`) blocking full wards via `THROW 57001`, and `AFTER INSERT, UPDATE, DELETE` trigger (`trg_admissions_Audit`). |
| `test_evidence.sql` | **Task 3** | Executes a multi-row `INSERT` where 1 row exceeds `ICU-North` capacity (proving full statement rollback), followed by valid admissions, patient discharge (`UPDATE`), and deletion (`DELETE`) audit verification. |
| `watch_wards.js` | **Task 5** | MongoDB 8.0 `mongosh` script opening a Change Stream on `ward_alerts` filtered to new `'critical'` alerts and printing the ward name and timestamp. |
| `written_justification.md` | **Tasks 3 & 4** | Analysis of multi-row batch rollback behavior and architectural comparison of when `CHECK` constraints or Stored Procedures outperform triggers. |
| `README.md` | **Overview** | Submission guide and execution instructions. |

---

## 2. How to Execute & Verify

### A. SQL Server 2025 (SSMS / Azure Data Studio)
Run the scripts in this order:
1. **`triggers.sql`** — Creates the hospital schema, seeds ward capacities (`ICU-North` at 5/5 full), and creates both triggers.
2. **`test_evidence.sql`** — Runs the multi-row over-capacity rollback test, valid multi-row admission, discharge/delete updates, and prints `dbo.admission_audit`.

### B. MongoDB 8.0 (`mongosh`)
1. Ensure MongoDB 8.0 is running as a Replica Set (`mongod --replSet rs0` with `rs.initiate()`).
2. Execute the Change Stream script:
   ```bash
   mongosh --file watch_wards.js