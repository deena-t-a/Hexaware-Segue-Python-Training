# Day 17 – Threads and Database Connectivity (`pyodbc` and `pymongo`)
## Set 2 – Bank Transfer Service with Concurrency

A Python 3.13 + SQL Server 2025 bank transfer service demonstrating thread synchronization (`threading.Lock`), CPython GIL behavior (`ThreadPoolExecutor` vs. `ProcessPoolExecutor`), explicit `pyodbc` transaction management (`BEGIN` / `DEBIT` / `CREDIT` / `COMMIT` / `ROLLBACK`), stored procedure invocation with an `OUTPUT` status parameter (`usp_TransferFunds`), and a multi-producer / single-DB-worker `queue.Queue` pipeline.

## Folder Structure

```text
Set_2_Bank_Transfer_Service_Concurrency/
├── schema_and_procs.sql        # SQL Server DDL for BankAccounts, TransferLedger, and usp_TransferFunds (with OUTPUT)
├── bank_transfer_service.py    # Race condition demo, GIL benchmark, TransferService (pyodbc), and queue.Queue pipeline
├── run_demo.py                 # Runnable end-to-end verification script (local transactional engine or live SQL Server)
├── evidence_and_timings.txt    # Captured timing table, race condition proof, and transaction rollback logs
└── README.md                   # GIL analysis, timing comparison table, and run instructions
```

## How to Run

1. **Local End-to-End Verification (no external SQL Server required):**
   ```bash
   python run_demo.py
   ```
2. **Live SQL Server 2025 Execution:**
   * Execute `schema_and_procs.sql` on your SQL Server instance (`BankTransferDB`).
   * Install `pyodbc` (`pip install pyodbc`) and run:
     ```bash
     export USE_LIVE_SQLSERVER=1
     export SQLSERVER_CONN_STR="DRIVER={ODBC Driver 18 for SQL Server};SERVER=localhost,1433;DATABASE=BankTransferDB;UID=sa;PWD=YourStrong!Passw0rd;TrustServerCertificate=yes;"
     python run_demo.py
     ```

## Why Threads Help I/O-Bound Work but Not CPU-Bound Work in CPython (GIL)

* **The Global Interpreter Lock (GIL):** CPython uses a mutex (the GIL) so that only one OS thread executes Python bytecode at a time within a single process, protecting reference counts and internal object structures.
* **I/O-Bound Work (`ThreadPoolExecutor` shines):** When a thread waits on external I/O—such as a `pyodbc` TCP socket call to SQL Server or `time.sleep()`—CPython **releases the GIL**. Other threads immediately run and overlap their network waits, yielding near-linear speedup (`~4x` on 4 workers) without multi-process serialization overhead.
* **CPU-Bound Work (`ProcessPoolExecutor` shines):** Pure Python arithmetic loops never release the GIL. Multiple threads inside one process contend for the single GIL and execute effectively sequentially (or slightly slower due to context-switching overhead). `ProcessPoolExecutor` spawns separate OS processes, each with its own Python interpreter and independent GIL, enabling true parallel execution across CPU cores.

## Measured Timing Table (8 Tasks, 4 Workers)

| Workload | Sequential (s) | ThreadPoolExecutor (s) | ProcessPoolExecutor (s) | Thread Speedup | Process Speedup |
| :--- | :---: | :---: | :---: | :---: | :---: |
| I/O-Bound (8 x 80ms socket waits) | 0.6443 | 0.1632 | 0.2104 | 3.95x | 3.06x |
| CPU-Bound (8 x arithmetic loops) | 0.2209 | 0.2519 | 0.0948 | 0.88x | 2.33x |

## Rollback & Concurrency Evidence

```text
=== TASK 1: Shared In-Memory Balance — Race Condition vs. threading.Lock ===
Expected Final Balance        : 50000
Unsynchronized Actual Balance : 5366 (lost 44634 updates due to race condition)
threading.Lock Actual Balance : 50000 (100% consistent)

=== TASK 2: GIL Benchmark — I/O-Bound vs. CPU-Bound (4 Workers, 8 Tasks) ===
Workload                             |  Seq (s) | Threads (s) | Procs (s) | Thread Spd | Proc Spd
-------------------------------------------------------------------------------------------------
I/O-Bound (8 x 80ms socket waits)    |   0.6443 |      0.1632 |    0.2104 |      3.95x |    3.06x
CPU-Bound (8 x arithmetic loops)     |   0.2209 |      0.2519 |    0.0948 |      0.88x |    2.33x

=== TASK 3: Explicit Transaction (Debit -> Credit -> Commit / Rollback on Failure) ===
Initial Account Balances: [(1, 'ACC-1001', 'Alice Treasury', 5000.0), (2, 'ACC-1002', 'Bob Operations', 2000.0), (3, 'ACC-1003', 'Carol Escrow', 300.0)]
Valid Transfer ($500 from Acc 1 -> Acc 2): {'status': 'COMMITTED', 'from_account_id': 1, 'to_account_id': 2, 'amount': 500.0}
Balances After Commit   : [(1, 'ACC-1001', 'Alice Treasury', 4500.0), (2, 'ACC-1002', 'Bob Operations', 2500.0), (3, 'ACC-1003', 'Carol Escrow', 300.0)]
Attempting transfer of $250 from Acc 1 -> non-existent Acc 999 (debit succeeds, credit fails)...
Rollback Triggered & Caught: Destination account 999 does not exist; rolling back prior debit.
Balances After Rollback : [(1, 'ACC-1001', 'Alice Treasury', 4500.0), (2, 'ACC-1002', 'Bob Operations', 2500.0), (3, 'ACC-1003', 'Carol Escrow', 300.0)] (Acc 1 debit completely undone)

=== TASK 4: Stored Procedure usp_TransferFunds with OUTPUT Status & Error Handling ===
Valid Stored Proc Call (@StatusMessage OUTPUT): SUCCESS: Transfer committed.
Balances After Proc Commit: [(1, 'ACC-1001', 'Alice Treasury', 4500.0), (2, 'ACC-1002', 'Bob Operations', 2300.0), (3, 'ACC-1003', 'Carol Escrow', 500.0)]
Attempting Stored Proc transfer of $9,999 from Acc 3 (balance=$500)...
Stored Proc OUTPUT Error Handled in Python: FAILED: Insufficient funds. Transaction rolled back.
Balances After Proc Rollback: [(1, 'ACC-1001', 'Alice Treasury', 4500.0), (2, 'ACC-1002', 'Bob Operations', 2300.0), (3, 'ACC-1003', 'Carol Escrow', 500.0)]

=== TASK 5: Producer-Consumer Pipeline via queue.Queue ===
  REQ-01 | worker=DB-Consumer-Worker | mode=EXPLICIT_TX | outcome=COMMITTED
  REQ-02 | worker=DB-Consumer-Worker | mode=STORED_PROC | outcome=SUCCESS: Transfer committed.
  REQ-03 | worker=DB-Consumer-Worker | mode=EXPLICIT_TX | outcome=COMMITTED
  REQ-04 | worker=DB-Consumer-Worker | mode=STORED_PROC | outcome=ROLLED_BACK (FAILED: Insufficient funds. Transaction rolled back.)
  REQ-05 | worker=DB-Consumer-Worker | mode=STORED_PROC | outcome=SUCCESS: Transfer committed.
Final Account Balances: [(1, 'ACC-1001', 'Alice Treasury', 4325.0), (2, 'ACC-1002', 'Bob Operations', 2350.0), (3, 'ACC-1003', 'Carol Escrow', 625.0)]
Total Committed Ledger Entries: 6
```
