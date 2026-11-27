# Technical Justification – Hospital Bed Capacity Control
**Scenario:** Day 10 – Set 3 (SQL Server 2025 & MongoDB 8.0)

---

## 1. Observed Behaviour on Multi-Row Insert with Capacity Violation (Task 3)

In `test_evidence.sql` (Test 1), a single `INSERT` statement attempted to admit **three patients simultaneously** across three wards:
1. `Vikram Malhotra` -> `General-East` (Ward `10`, `14/20` occupied — valid)
2. `Sonia Kapoor` -> `ICU-North` (Ward `20`, `5/5` occupied — **full / violates capacity**)
3. `Baby Aarav` -> `Pediatrics-West` (Ward `30`, `8/10` occupied — valid)

### What Happened and Why?
* **All-or-Nothing Statement Atomicity:** In SQL Server, every DML statement (`INSERT`, `UPDATE`, `DELETE`) and its associated triggers execute inside an implicit atomic transaction.
* **Set-Based Grouping Prevents Partial Over-Admission:** Because `trg_admissions_CheckWardCapacity` aggregates all incoming rows in `inserted` by `WardID` (`COUNT(*)`) and compares `(w.OccupiedBeds + req.IncomingCount) > w.TotalCapacity` with `(UPDLOCK, HOLDLOCK)` hints, it immediately detected that `ICU-North` (`5 + 1 > 5`) exceeded capacity.
* **Complete Rollback (Zero Partial Side Effects):** When `THROW 57001` executed inside the trigger, SQL Server aborted the trigger and **rolled back the entire multi-row `INSERT` statement**. Consequently, **none** of the 3 patients (not even Vikram or Baby Aarav in the non-full wards) were admitted, `OccupiedBeds` remained unchanged (`14, 5, 8`), and zero rows were written to `dbo.admission_audit`.

---

## 2. When a Constraint or Stored Procedure Is Better Than a Trigger (Task 4)

While triggers are useful when legacy applications insert directly into tables without going through an API, **constraints** and **stored procedures** are often cleaner, faster, and easier to maintain:

### A. When a `CHECK` Constraint Is Better Than a Trigger
* **Rule Type:** Single-row, intra-table invariants that do not require querying another table (for example, `CHECK (OccupiedBeds >= 0 AND OccupiedBeds <= TotalCapacity)` on `dbo.wards`).
* **Why a `CHECK` Constraint Wins:**
  1. **Zero Procedural Overhead:** Evaluated directly inside the storage engine during row modification without spinning up trigger execution contexts or `inserted`/`deleted` virtual tables.
  2. **Query Optimizer Awareness:** SQL Server's Query Optimizer reads `CHECK` constraints to eliminate impossible execution branches (constraint simplification), whereas triggers are opaque to the optimizer.
  3. **Self-Documenting Schema:** Visible directly in table DDL (`sys.check_constraints`) rather than hidden inside trigger code.
  *(Note: A standard SQL Server `CHECK` constraint cannot reference another table directly without a scalar UDF—which hurts performance—so cross-table capacity checks belong in a Stored Procedure or Trigger).*

### B. When a Stored Procedure (`usp_AdmitPatient`) Is Better Than a Trigger
* **Rule Type:** Multi-step business workflows involving cross-table validation (`wards` + `admissions`), bed assignment, status transitions, and external notifications.
* **Why a Stored Procedure Wins:**
  1. **Explicit, Discoverable Business Logic:** Developers calling `EXEC dbo.usp_AdmitPatient @PatientName, @WardID, @BedNumber` know immediately that capacity validation, bed-count increment, and audit logging happen inside that contract—eliminating "hidden trigger side effects."
  2. **Explicit Transaction & Error Control:** A stored procedure can use `TRY...CATCH`, custom return codes, `OUTPUT` parameters (returning the new `@AdmissionID`), and clean error handling without risking unexpected trigger nesting or `INSTEAD OF` trigger restrictions (e.g., `INSTEAD OF INSERT` triggers cannot exist on tables with `CASCADE` foreign keys).
  3. **Better Concurrency & Performance:** Stored procedures allow precise lock scoping and set-based batching without firing implicitly on bulk administrative data loads.