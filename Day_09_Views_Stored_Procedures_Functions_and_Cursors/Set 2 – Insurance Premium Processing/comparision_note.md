# Technical Comparison Note – Insurance Premium Processing
**Scenario:** Day 9 – Set 2 (SQL Server 2025 & MongoDB 8.0)

---

## 1. Cursor-Based vs. Set-Based Lapsed Policy Processing (Task 4)

In `cursor.sql`, both `usp_MarkLapsedPolicies_Cursor` and `usp_MarkLapsedPolicies_SetBased` transition overdue `ACTIVE` policies to `LAPSED` and record an audit trail in `dbo.PolicyAuditLog`.

| Dimension | Cursor-Based (`usp_MarkLapsedPolicies_Cursor`) | Set-Based (`usp_MarkLapsedPolicies_SetBased`) |
| :--- | :--- | :--- |
| **Execution Pattern** | **Procedural Row-by-Row:** Opens a cursor, fetches one policy at a time into local variables, and runs separate `UPDATE` and `INSERT` statements per policy. | **Declarative Set Operation:** Updates all overdue policies in a single `UPDATE` statement and streams `deleted`/`inserted` pseudo-tables directly into `dbo.PolicyAuditLog` via the **`OUTPUT` clause**. |
| **Atomicity & Consistency** | If each loop iteration commits separately, a mid-batch failure leaves half the lapsed policies updated and half untouched unless wrapped in an outer transaction. | The entire batch update + audit log insertion succeeds or rolls back as **one atomic unit**. |
| **Transaction Log & Lock Overhead** | Fires $2N$ individual DML statements and $N$ log flushes for $N$ lapsed policies, causing context-switching overhead. | Executes a single bulk operation with minimal log writes and short lock duration. |
| **Scalability** | Degrades linearly (or worse) when monthly renewal batches grow from hundreds to hundreds of thousands of policies. | Leverages SQL Server's Query Optimizer (index seeks, batch-mode processing, parallelism) to process thousands of rows in milliseconds. |
| **When to Use** | Only when each row requires calling an external procedure or complex stateful logic that cannot be expressed declaratively. | **Standard best practice** for batch status updates, audit logging (`OUTPUT INTO`), and reporting. |

---

## 2. Stored Procedures vs. Functions in Insurance Workflows (Task 3)

In `procedures.sql`, `usp_RenewPolicy` (Stored Procedure), `fn_PremiumWithNoClaimDiscount` (Scalar UDF), and `fn_GetAgentRenewalQuotes` (Inline TVF) serve distinct architectural roles:

| Capability | Stored Procedure (`usp_RenewPolicy`) | Scalar Function (`fn_PremiumWithNoClaimDiscount`) | Inline TVF (`fn_GetAgentRenewalQuotes`) |
| :--- | :--- | :--- | :--- |
| **State Mutation (`UPDATE`/`INSERT`)** | **Allowed:** Updates `Policies` and writes to `PolicyAuditLog`. | **Forbidden:** Pure deterministic calculation; cannot modify database tables. | **Forbidden:** Single read-only `RETURN (SELECT ...)`. |
| **Transactions & `TRY...CATCH`** | **Full Support:** Validates active status and pending claims, rolling back on error `54002`/`54003`. | **Not Supported.** | **Not Supported.** |
| **Query Composability** | Must be called via `EXEC`; cannot be embedded inside a `SELECT` or `JOIN`. | Reusable inside `SELECT`, `WHERE`, and inside both `usp_RenewPolicy` and `fn_GetAgentRenewalQuotes` so premium math never drifts. | Composable via `CROSS APPLY` / `SELECT * FROM dbo.fn_GetAgentRenewalQuotes(501)`; expanded inline by the optimizer like a parameterized view. |

---

## 3. SQL Server 2025 Views vs. MongoDB 8.0 Views (Task 5)

| Dimension | SQL Server 2025 View (`dbo.vw_policy_due`) | MongoDB 8.0 View (`db.createView("vw_unresolved_complaints", ...)`) |
| :--- | :--- | :--- |
| **Query Engine** | Defined by a T-SQL `SELECT` statement joining normalized tables (`Policies`, `Customers`, `Agents`). | Defined by a MongoDB **Aggregation Pipeline** (`$match`, `$project`, `$sort`) over `customer_communications`. |
| **Materialization** | Virtual by default; can be materialized on disk with a `UNIQUE CLUSTERED INDEX` (Indexed View). | Always **non-materialized** (computed dynamically on read). Pre-computed persistence requires `$merge` / `$out`. |
| **Write Support** | Updatable when targeting a single base table without aggregates (and supports `WITH CHECK OPTION`). | **Strictly Read-Only** (`insertOne`/`updateOne`/`deleteOne` raise an error). |
| **Indexing** | Can have its own indexes if created as an Indexed View. | Cannot own indexes; relies on indexes on the underlying `customer_communications` collection (e.g., compound index on `{ commType: 1, status: 1 }`). |
| **Data Redaction / Security** | Excludes `NationalID_SSN`, `MedicalRiskNotes`, and `BankAccountNo` from the `SELECT` list. | Excludes `internalAgentNotes` via `$project`, allowing support dashboards to query unresolved complaints safely. |