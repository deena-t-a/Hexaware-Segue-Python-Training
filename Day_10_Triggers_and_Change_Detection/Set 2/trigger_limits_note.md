# Nested/Recursive Triggers, Loop Prevention & Trigger Limits Note
**Scenario:** Day 10 – Set 2: Bank Account Balance Guard (SQL Server 2025 & MongoDB 8.0)

---

## 1. What Happens with Nested and Recursive Triggers (Task 4A)

In SQL Server 2025, triggers can fire other triggers in two distinct ways:

1. **Nested Triggers (Cross-Table Chain):**  
   Trigger A on `Table1` executes an `INSERT`/`UPDATE`/`DELETE` on `Table2`, which fires Trigger B on `Table2`, which modifies `Table3`, and so on. Controlled by the server-level configuration `sp_configure 'nested triggers'` (enabled `1` by default).
2. **Recursive Triggers (Self-Loop):**  
   * **Direct Recursion:** An `AFTER UPDATE` trigger on `dbo.accounts` executes an `UPDATE dbo.accounts` statement, re-firing itself. Controlled by the database option `ALTER DATABASE ... SET RECURSIVE_TRIGGERS ON | OFF` (`OFF` by default).
   * **Indirect Recursion:** Trigger A on `accounts` updates `account_transaction`, whose trigger updates `accounts` again—which fires even when `RECURSIVE_TRIGGERS` is `OFF` if `nested triggers` is `ON`.

### What Happens When an Uncontrolled Loop Occurs?
SQL Server enforces a hard **32-level maximum trigger nesting limit**. If a recursive or circular trigger chain lacks an exit condition, it loops rapidly until hitting level 33, at which point SQL Server aborts with **Msg 217 (`Maximum stored procedure, function, trigger, or view nesting level exceeded (limit 32)`)** and **rolls back the entire outer transaction**, blocking all customer banking operations.

---

## 2. How to Prevent Infinite Trigger Loops (Task 4B)

1. **Check `TRIGGER_NESTLEVEL()` at the Top of the Trigger:**  
   * `TRIGGER_NESTLEVEL()` returns the current total trigger nesting depth, while `TRIGGER_NESTLEVEL(OBJECT_ID('dbo.trg_Name'))` returns how many times *that specific trigger* is currently on the call stack.
   * Adding `IF TRIGGER_NESTLEVEL(OBJECT_ID('dbo.trg_Name')) > 1 RETURN;` immediately exits on any recursive re-entry (demonstrated in `test_evidence.sql`).
2. **Check `UPDATE(ColumnName)` and Changed Values (`i.Col <> d.Col`):**  
   * Exit early if the specific column of interest was not modified (`IF NOT UPDATE(Balance) RETURN;`) or if no rows actually changed value, preventing unnecessary cascading updates.
3. **Disable `RECURSIVE_TRIGGERS` at the Database Level:**  
   * Keep `ALTER DATABASE [BankDB] SET RECURSIVE_TRIGGERS OFF;` unless direct self-recursion is explicitly required.
4. **Use `INSTEAD OF` Triggers Carefully:**  
   * In SQL Server, `INSTEAD OF` triggers do **not** fire recursively when they update their own underlying base table—making `INSTEAD OF UPDATE` on `dbo.vw_accounts` naturally immune to self-recursion.

---

## 3. Additional SQL Server Trigger Limits & MongoDB Change Stream Comparison

| Dimension | SQL Server 2025 Triggers | MongoDB 8.0 Change Streams (`watch()`) |
| :--- | :--- | :--- |
| **Nesting / Chaining Limit** | Hard cap of **32 nesting levels** (`Msg 217` rollback if exceeded). | **No synchronous trigger nesting**—change streams run asynchronously outside the write transaction. |
| **Transaction Coupling** | Executes **inside** the caller's transaction; any `THROW` or error aborts the whole batch (as seen in Task 3 when 1 of 5 accounts violated `Balance >= 0`). | Executes **after** majority commit; cannot block or roll back the insert into `fraud_alerts`. |
| **Infrastructure Requirement** | Built into every SQL Server database engine. | Requires a **Replica Set** or **Sharded Cluster** (tails `local.oplog.rs`). |
| **Best Use Case** | Enforcing strict data invariants (`Savings Balance >= 0`) and synchronous compliance audits (`transaction_audit`). | Streaming real-time events (`fraud_alerts`) to external SIEM/notification services without slowing down database writes. |