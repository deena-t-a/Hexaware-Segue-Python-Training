# Day 9 – Set 2: Insurance Premium Processing (SQL Server 2025 & MongoDB 8.0)

---

## 1. Repository / Submission Contents

| File Name | Tasks Covered | Description |
| :--- | :---: | :--- |
| `views.sql` | **Task 1** | Creates `Customers`, `Agents`, `Policies`, `Claims`, and `PolicyAuditLog`; defines `dbo.vw_policy_due` showing policies due within 30 days while hiding `NationalID_SSN`, `MedicalRiskNotes`, and `BankAccountNo`. |
| `procedures.sql` | **Tasks 2 & 3** | Creates scalar function `dbo.fn_PremiumWithNoClaimDiscount`, inline TVF `dbo.fn_GetAgentRenewalQuotes`, and `dbo.usp_RenewPolicy` (validating active status & zero pending claims, updating premium/due date, and inserting an audit row atomically). |
| `cursor.sql` | **Task 4** | Implements `dbo.usp_MarkLapsedPolicies_Cursor` to transition overdue policies to `LAPSED` with audit logs row-by-row, followed by `dbo.usp_MarkLapsedPolicies_SetBased` using a single `UPDATE ... OUTPUT INTO` statement. |
| `mongo_view.js` | **Task 5** | MongoDB 8.0 `mongosh` script creating `vw_unresolved_complaints` via `db.createView()` filtered to `COMPLAINT` documents in `OPEN` or `ESCALATED` status. |
| `comparison_note.md` | **Tasks 3, 4 & 5** | Engineering comparison of Cursor vs. Set-Based execution, Stored Procedures vs. Functions, and SQL Server Views vs. MongoDB Views. |
| `README.md` | **Overview** | Submission guide and execution instructions. |

---

## 2. How to Execute & Verify

### A. SQL Server 2025 (SSMS / Azure Data Studio)
Execute the scripts in this order:
1. **`views.sql`** — Builds tables, seeds policy/claim test cases, and queries `dbo.vw_policy_due`.
2. **`procedures.sql`** — Tests `fn_GetAgentRenewalQuotes(501)`, executes a valid renewal on Policy `7001`, and verifies rollback on Policy `7002` (due to its `PENDING` claim).
3. **`cursor.sql`** — Runs the cursor procedure and the set-based `OUTPUT INTO` rewrite on overdue policies `7004` and `7005`.

### B. MongoDB 8.0 (`mongosh`)
Run directly via MongoDB Shell:
```bash
mongosh --file mongo_view.js