# Trigger Pitfalls & MongoDB 8.0 Change Streams Analysis
**Scenario:** Day 10 – Set 1: Retail Price Change Audit (SQL Server 2025 & MongoDB 8.0)

---

## 1. Two Major Risks of Database Triggers (Task 4A)

While triggers guarantee that business rules execute regardless of which application modifies a table, overusing them introduces serious operational risks:

1. **Hidden / Invisible Business Logic ("Spooky Action at a Distance"):**  
   Triggers fire implicitly in the background whenever an `INSERT`, `UPDATE`, or `DELETE` runs. Developers reading application code or stored procedures cannot see from the `UPDATE` statement alone that secondary writes (`price_audit`), rejections, or extra locks are occurring. During production incidents, hidden triggers make debugging slow and surprising—especially when developers forget that `SET NOCOUNT ON` is missing or that `@@ROWCOUNT` / `SCOPE_IDENTITY()` behavior can be affected if triggers are poorly written.
2. **Cascading Triggers & Unintended Lock Contention:**  
   If Trigger A on Table 1 updates Table 2, and Table 2 has Trigger B which updates Table 3 (up to SQL Server's 32-level nesting limit), a single small update can trigger a chain reaction of heavy I/O, deadlocks, or infinite recursion (if `RECURSIVE_TRIGGERS` is enabled without proper exit guards). Because `AFTER` triggers execute **inside the same transaction** as the triggering DML statement, any slowness or error inside the trigger holds locks longer on `product_price` and rolls back the user's entire operation.

---

## 2. When Application Code Is Better Than a Trigger (Task 4B)

**Concrete Case: Dynamic Promotional Pricing & External Approval Workflows (e.g., Margin-Drop Alerts to Slack/Email or ERP Sync).**  
* **Why Application Code Wins:** Suppose whenever a category manager lowers a product's margin below 10%, the system must call an external REST API (Slack/Email approval service) or write to an external microservice.  
* **Why a Trigger Fails Here:** Calling external HTTP endpoints or long-running workflows from inside a SQL Server trigger blocks the database transaction, holds exclusive locks on `dbo.product_price` while waiting on network timeouts, and cannot roll back an already-sent email/API call if the SQL transaction later aborts. Handling approval workflows and external notifications in the **application service layer** (using an outbox pattern or message broker after the DB transaction commits) keeps database transactions sub-millisecond and fault-tolerant.

---

## 3. MongoDB 8.0 Change Streams: Requirements & Comparison with SQL Triggers (Task 5B)

### A. What a MongoDB Change Stream Requires
1. **Replica Set or Sharded Cluster Topology (Mandatory):** Change Streams read directly from MongoDB's replication oplog (`local.oplog.rs`). They **cannot** run on a standalone single-node `mongod` instance (attempting `db.collection.watch()` on a standalone server throws `MongoServerError: The $changeStream stage is only supported on replica sets`).
2. **WiredTiger Storage Engine & Majority Read Concern:** Change streams only emit committed writes (`readConcern: "majority"`) so downstream consumers never act on rolled-back data.
3. **Pre-Image Configuration (`changeStreamPreAndPostImages`):** By default, MongoDB update events only include `updateDescription` (changed fields) and optionally `fullDocument: "updateLookup"` (post-image). To capture the **old price** (`fullDocumentBeforeChange`)—matching SQL Server's `deleted` table—you must explicitly enable `changeStreamPreAndPostImages: { enabled: true }` on the collection.

### B. How MongoDB Change Streams Differ from SQL Server Triggers

| Dimension | SQL Server `AFTER` / `INSTEAD OF` Triggers | MongoDB 8.0 Change Streams (`collection.watch()`) |
| :--- | :--- | :--- |
| **Execution Model** | **Synchronous & In-Transaction:** Executes inside the database engine as part of the exact same ACID transaction as the `UPDATE`. | **Asynchronous & Out-of-Band:** External application/worker tails the oplog *after* the write has already been committed to a majority of nodes. |
| **Can It Block / Reject Invalid Writes?** | **Yes (`INSTEAD OF` or `ROLLBACK` in `AFTER`):** Can immediately block below-cost prices before they commit. | **No (Post-Commit Observer Only):** Change streams react *after* a write succeeds; price validation (`sellingPrice >= costPrice`) must be enforced via `$jsonSchema` validation rules or application logic. |
| **Performance Impact on Writers** | Directly increases latency and lock duration of every `UPDATE` statement. | **Zero lock overhead** on the primary write transaction; scales horizontally across independent consumer services using resume tokens (`_id`). |
| **Resumability & Replay** | Ephemeral—once the transaction finishes, the `inserted`/`deleted` tables vanish. | **Resumable:** Every event includes a resume token (`_id`), allowing a crashed consumer script to restart from the exact oplog timestamp without missing a single price change. |