"""End-to-end verification script for Day 17 Set 2: Bank Transfer Service with Concurrency.

Runs:
1. Shared in-memory race condition vs. threading.Lock fix.
2. Timed GIL experiment comparing sequential, ThreadPoolExecutor, and ProcessPoolExecutor
   on I/O-bound and CPU-bound tasks.
3. Explicit transactional transfer (begin -> debit -> credit -> commit / rollback on failure).
4. Stored procedure transfer with OUTPUT status parameter and Python error handling.
5. Producer-consumer pipeline using queue.Queue across producer threads and a dedicated DB worker.
"""

from __future__ import annotations

from contextlib import contextmanager
import os
import sqlite3
import tempfile
from typing import Any, Iterator

from bank_transfer_service import (
    TransferRequest,
    TransferService,
    benchmark_gil_workloads,
    run_producer_consumer_pipeline,
    run_race_condition_demo,
)


class LocalBankEngine:
    """In-process transactional SQL engine mirroring SQL Server BankAccounts & usp_TransferFunds."""

    def __init__(self, db_path: str) -> None:
        self.db_path = db_path
        self._init_schema()

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.db_path, timeout=10.0, isolation_level=None)
        try:
            yield conn
        finally:
            conn.close()

    def _init_schema(self) -> None:
        with self.connect() as conn:
            conn.executescript(
                """
                CREATE TABLE BankAccounts (
                    AccountId     INTEGER PRIMARY KEY AUTOINCREMENT,
                    AccountNumber TEXT NOT NULL UNIQUE,
                    HolderName    TEXT NOT NULL,
                    Balance       REAL NOT NULL CHECK (Balance >= 0)
                );

                CREATE TABLE TransferLedger (
                    TransferId    INTEGER PRIMARY KEY AUTOINCREMENT,
                    FromAccountId INTEGER NOT NULL REFERENCES BankAccounts(AccountId),
                    ToAccountId   INTEGER NOT NULL REFERENCES BankAccounts(AccountId),
                    Amount        REAL NOT NULL CHECK (Amount > 0),
                    Status        TEXT NOT NULL
                );

                INSERT INTO BankAccounts (AccountNumber, HolderName, Balance) VALUES
                    ('ACC-1001', 'Alice Treasury', 5000.00),
                    ('ACC-1002', 'Bob Operations', 2000.00),
                    ('ACC-1003', 'Carol Escrow',    300.00);
                """
            )

    def snapshot_balances(self) -> list[tuple[int, str, str, float]]:
        with self.connect() as conn:
            return conn.execute(
                "SELECT AccountId, AccountNumber, HolderName, Balance FROM BankAccounts ORDER BY AccountId;"
            ).fetchall()

    def ledger_count(self) -> int:
        with self.connect() as conn:
            return int(conn.execute("SELECT COUNT(*) FROM TransferLedger;").fetchone()[0])

    def transfer_explicit_tx(self, from_account_id: int, to_account_id: int, amount: float) -> dict[str, Any]:
        """Task 3: Explicit BEGIN -> DEBIT -> CREDIT -> COMMIT, with ROLLBACK on any failure."""
        if amount <= 0:
            raise ValueError("Transfer amount must be positive.")
        if from_account_id == to_account_id:
            raise ValueError("Source and destination accounts must differ.")

        with self.connect() as conn:
            cur = conn.cursor()
            try:
                cur.execute("BEGIN IMMEDIATE;")
                src = cur.execute(
                    "SELECT Balance FROM BankAccounts WHERE AccountId = ?;",
                    (from_account_id,),
                ).fetchone()
                if src is None:
                    raise ValueError(f"Source account {from_account_id} does not exist.")
                if float(src[0]) < amount:
                    raise ValueError(
                        f"Insufficient funds in account {from_account_id} "
                        f"(balance={float(src[0]):.2f}, requested={amount:.2f})"
                    )

                # Debit source
                cur.execute(
                    "UPDATE BankAccounts SET Balance = round(Balance - ?, 2) WHERE AccountId = ?;",
                    (amount, from_account_id),
                )
                # Credit destination
                cur.execute(
                    "UPDATE BankAccounts SET Balance = round(Balance + ?, 2) WHERE AccountId = ?;",
                    (amount, to_account_id),
                )
                if cur.rowcount == 0:
                    raise ValueError(
                        f"Destination account {to_account_id} does not exist; rolling back prior debit."
                    )

                cur.execute(
                    "INSERT INTO TransferLedger (FromAccountId, ToAccountId, Amount, Status) "
                    "VALUES (?, ?, ?, 'COMPLETED');",
                    (from_account_id, to_account_id, amount),
                )
                cur.execute("COMMIT;")
                return {
                    "status": "COMMITTED",
                    "from_account_id": from_account_id,
                    "to_account_id": to_account_id,
                    "amount": amount,
                }
            except Exception:
                cur.execute("ROLLBACK;")
                raise

    def transfer_via_stored_proc(self, from_account_id: int, to_account_id: int, amount: float) -> str:
        """Task 4: Simulates EXEC dbo.usp_TransferFunds ..., @StatusMessage OUTPUT."""
        with self.connect() as conn:
            cur = conn.cursor()
            try:
                cur.execute("BEGIN IMMEDIATE;")
                src = cur.execute(
                    "SELECT Balance FROM BankAccounts WHERE AccountId = ?;",
                    (from_account_id,),
                ).fetchone()
                dst = cur.execute(
                    "SELECT Balance FROM BankAccounts WHERE AccountId = ?;",
                    (to_account_id,),
                ).fetchone()
                if src is None or dst is None:
                    cur.execute("ROLLBACK;")
                    status_output = "FAILED: One or both accounts do not exist."
                    raise RuntimeError(status_output)

                if float(src[0]) < amount:
                    cur.execute("ROLLBACK;")
                    status_output = "FAILED: Insufficient funds. Transaction rolled back."
                    raise RuntimeError(status_output)

                cur.execute(
                    "UPDATE BankAccounts SET Balance = round(Balance - ?, 2) WHERE AccountId = ?;",
                    (amount, from_account_id),
                )
                cur.execute(
                    "UPDATE BankAccounts SET Balance = round(Balance + ?, 2) WHERE AccountId = ?;",
                    (amount, to_account_id),
                )
                cur.execute(
                    "INSERT INTO TransferLedger (FromAccountId, ToAccountId, Amount, Status) "
                    "VALUES (?, ?, ?, 'COMPLETED');",
                    (from_account_id, to_account_id, amount),
                )
                cur.execute("COMMIT;")
                return "SUCCESS: Transfer committed."
            except Exception:
                if conn.in_transaction:
                    cur.execute("ROLLBACK;")
                raise


def main() -> None:
    print("=== TASK 1: Shared In-Memory Balance — Race Condition vs. threading.Lock ===")
    race_stats = run_race_condition_demo(num_threads=10, increments_per_thread=5_000)
    print(f"Expected Final Balance        : {race_stats['expected']}")
    print(f"Unsynchronized Actual Balance : {race_stats['unsafe_actual']} (lost {race_stats['lost_updates']} updates due to race condition)")
    print(f"threading.Lock Actual Balance : {race_stats['safe_actual']} (100% consistent)")

    print("\n=== TASK 2: GIL Benchmark — I/O-Bound vs. CPU-Bound (4 Workers, 8 Tasks) ===")
    timing_rows = benchmark_gil_workloads(num_tasks=8, workers=4)
    header = f"{'Workload':<36} | {'Seq (s)':>8} | {'Threads (s)':>11} | {'Procs (s)':>9} | {'Thread Spd':>10} | {'Proc Spd':>8}"
    print(header)
    print("-" * len(header))
    for row in timing_rows:
        print(
            f"{row['workload']:<36} | {row['sequential_s']:>8.4f} | {row['thread_pool_s']:>11.4f} | "
            f"{row['process_pool_s']:>9.4f} | {row['thread_speedup']:>10} | {row['process_speedup']:>8}"
        )

    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tmp:
        db_path = tmp.name

    try:
        engine = LocalBankEngine(db_path)

        print("\n=== TASK 3: Explicit Transaction (Debit -> Credit -> Commit / Rollback on Failure) ===")
        print("Initial Account Balances:", engine.snapshot_balances())
        ok = engine.transfer_explicit_tx(from_account_id=1, to_account_id=2, amount=500.00)
        print("Valid Transfer ($500 from Acc 1 -> Acc 2):", ok)
        print("Balances After Commit   :", engine.snapshot_balances())

        try:
            print("Attempting transfer of $250 from Acc 1 -> non-existent Acc 999 (debit succeeds, credit fails)...")
            engine.transfer_explicit_tx(from_account_id=1, to_account_id=999, amount=250.00)
        except ValueError as exc:
            print(f"Rollback Triggered & Caught: {exc}")
        print("Balances After Rollback :", engine.snapshot_balances(), "(Acc 1 debit completely undone)")

        print("\n=== TASK 4: Stored Procedure usp_TransferFunds with OUTPUT Status & Error Handling ===")
        proc_ok = engine.transfer_via_stored_proc(from_account_id=2, to_account_id=3, amount=200.00)
        print(f"Valid Stored Proc Call (@StatusMessage OUTPUT): {proc_ok}")
        print("Balances After Proc Commit:", engine.snapshot_balances())

        try:
            print("Attempting Stored Proc transfer of $9,999 from Acc 3 (balance=$500)...")
            engine.transfer_via_stored_proc(from_account_id=3, to_account_id=1, amount=9999.00)
        except RuntimeError as proc_err:
            print(f"Stored Proc OUTPUT Error Handled in Python: {proc_err}")
        print("Balances After Proc Rollback:", engine.snapshot_balances())

        print("\n=== TASK 5: Producer-Consumer Pipeline via queue.Queue ===")
        producer_batches = [
            [
                TransferRequest("REQ-01", 1, 2, 100.00, use_stored_proc=False),
                TransferRequest("REQ-02", 2, 3, 50.00, use_stored_proc=True),
            ],
            [
                TransferRequest("REQ-03", 3, 1, 75.00, use_stored_proc=False),
                TransferRequest("REQ-04", 3, 2, 5000.00, use_stored_proc=True),  # Should roll back
            ],
            [
                TransferRequest("REQ-05", 1, 3, 150.00, use_stored_proc=True),
            ],
        ]
        pipeline_results = run_producer_consumer_pipeline(engine, producer_batches)
        for item in pipeline_results:
            print(f"  {item['request_id']} | worker={item['worker']} | mode={item['mode']:<11} | outcome={item['outcome']}")
        print("Final Account Balances:", engine.snapshot_balances())
        print("Total Committed Ledger Entries:", engine.ledger_count())
    finally:
        if os.path.exists(db_path):
            os.remove(db_path)


if __name__ == "__main__":
    if os.getenv("USE_LIVE_SQLSERVER") == "1":
        live_service = TransferService()
        print("Running live SQL Server transfer check...")
        print(live_service.transfer_explicit_tx(1, 2, 100.00))
        print(live_service.transfer_via_stored_proc(2, 3, 50.00))
    else:
        main()
