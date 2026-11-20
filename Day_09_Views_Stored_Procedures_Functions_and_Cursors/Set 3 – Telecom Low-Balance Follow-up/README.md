# Day 9 – Set 3: Telecom Low-Balance Follow-up (SQL Server 2025 & MongoDB 8.0)

---

## 1. Repository / Submission Contents

| File Name | Tasks Covered | Description |
| :--- | :---: | :--- |
| `views.sql` | **Task 1** | Sets up `Subscribers`, `RechargePlans`, `RechargeHistory`, and `LowBalanceNotifications`; defines `vw_prepaid_subscribers` (row-level hiding of `POSTPAID` users) and `vw_recharge_summary`. |
| `procedures.sql` | **Tasks 2 & 3** | Creates `dbo.usp_Recharge` (validates amount, active plan, and prepaid subscriber; updates balance/validity & logs recharge atomically; returns `@NewBalance OUTPUT`), scalar function `dbo.fn_ValidityDaysLeft`, and inline TVF `dbo.fn_GetLastFiveRecharges`. |
| `cursor.sql` | **Task 4** | Benchmarks `dbo.usp_NotifyLowBalance_Cursor` against `dbo.usp_NotifyLowBalance_SetBased` across 5,000 synthetic prepaid subscribers using `SYSDATETIME()` microsecond timing. |
| `mongo_view.js` | **Task 5** | MongoDB 8.0 `mongosh` script creating `vw_unread_notifications_per_subscriber` via `db.createView()` to aggregate unread alerts per subscriber. |
| `timing_comparison.md` | **Tasks 4 & 5** | Quantitative execution-time comparison (Cursor vs. Set-Based `INSERT...SELECT`) and architectural comparison of SQL Server vs. MongoDB views. |
| `README.md` | **Overview** | Submission guide and execution instructions. |

---

## 2. How to Execute & Verify

### A. SQL Server 2025 (SSMS / Azure Data Studio)
Run the scripts in this order:
1. **`views.sql`** — Creates tables, seeds prepaid/postpaid subscribers, and verifies `vw_prepaid_subscribers` and `vw_recharge_summary`.
2. **`procedures.sql`** — Tests `usp_Recharge` (valid top-up with `@NewBalance OUTPUT` and mismatched-amount rollback), `fn_ValidityDaysLeft`, and `fn_GetLastFiveRecharges(1002)`.
3. **`cursor.sql`** — Seeds 5,000 subscribers and outputs the microsecond/millisecond runtime comparison table between the cursor and set-based `INSERT...SELECT`.

### B. MongoDB 8.0 (`mongosh`)
Run directly via MongoDB Shell:
```bash
mongosh --file mongo_view.js