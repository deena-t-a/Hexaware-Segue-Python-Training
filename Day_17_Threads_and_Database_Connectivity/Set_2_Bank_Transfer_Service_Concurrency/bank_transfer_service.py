"""Bank Transfer Service with Concurrency (Python 3.13 + pyodbc + queue.Queue)."""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import dataclass
import os
import queue
import threading
import time
from typing import Any, Iterator

try:
    import pyodbc
except ImportError:  # pragma: no cover
    pyodbc = None  # type: ignore[assignment]


DEFAULT_SQL_CONN_STR = os.getenv(
    "SQLSERVER_CONN_STR",
    "DRIVER={ODBC Driver 18 for SQL Server};"
    "SERVER=localhost,1433;"
    "DATABASE=BankTransferDB;"
    "UID=sa;"
    "PWD=YourStrong!Passw0rd;"
    "TrustServerCertificate=yes;",
)


# ---------------------------------------------------------------------------
# Task 1: Shared In-Memory Balance — Race Condition vs. threading.Lock
# ---------------------------------------------------------------------------

class UnsafeSharedLedger:
    """Deliberately unsynchronized shared balance to expose read-modify-write lost updates."""

    def __init__(self, initial_balance: int = 0) -> None:
        self.balance = initial_balance

    def deposit_many(self, count: int, amount: int = 1) -> None:
        for _ in range(count):
            current = self.balance
            # Yield thread control inside the critical section to amplify race interleaving
            time.sleep(0)
            self.balance = current + amount


class SafeSharedLedger:
    """Thread-safe shared balance protected by threading.Lock."""

    def __init__(self, initial_balance: int = 0) -> None:
        self.balance = initial_balance
        self._lock = threading.Lock()

    def deposit_many(self, count: int, amount: int = 1) -> None:
        for _ in range(count):
            with self._lock:
                current = self.balance
                time.sleep(0)
                self.balance = current + amount


def run_race_condition_demo(num_threads: int = 10, increments_per_thread: int = 5_000) -> dict[str, int]:
    expected = num_threads * increments_per_thread

    unsafe = UnsafeSharedLedger(0)
    t_unsafe = [
        threading.Thread(target=unsafe.deposit_many, args=(increments_per_thread, 1))
        for _ in range(num_threads)
    ]
    for t in t_unsafe:
        t.start()
    for t in t_unsafe:
        t.join()

    safe = SafeSharedLedger(0)
    t_safe = [
        threading.Thread(target=safe.deposit_many, args=(increments_per_thread, 1))
        for _ in range(num_threads)
    ]
    for t in t_safe:
        t.start()
    for t in t_safe:
        t.join()

    return {
        "expected": expected,
        "unsafe_actual": unsafe.balance,
        "lost_updates": expected - unsafe.balance,
        "safe_actual": safe.balance,
    }


# ---------------------------------------------------------------------------
# Task 2: GIL Benchmark — I/O-Bound vs. CPU-Bound (Threads vs. Processes)
# ---------------------------------------------------------------------------

def io_bound_task(delay_sec: float = 0.08) -> float:
    """Simulates network/database socket wait where CPython releases the GIL."""
    time.sleep(delay_sec)
    return delay_sec


def cpu_bound_task(n: int = 180_000) -> int:
    """Pure Python CPU-heavy arithmetic loop constrained by the GIL in multi-threading."""
    total = 0
    for i in range(1, n):
        total += (i * i) % 97
    return total


def benchmark_gil_workloads(num_tasks: int = 8, workers: int = 4) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []

    # 1. I/O-bound sequential
    t0 = time.perf_counter()
    for _ in range(num_tasks):
        io_bound_task(0.08)
    io_seq = time.perf_counter() - t0

    # 2. I/O-bound ThreadPoolExecutor
    t0 = time.perf_counter()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(io_bound_task, [0.08] * num_tasks))
    io_thread = time.perf_counter() - t0

    # 3. I/O-bound ProcessPoolExecutor
    t0 = time.perf_counter()
    with ProcessPoolExecutor(max_workers=workers) as pool:
        list(pool.map(io_bound_task, [0.08] * num_tasks))
    io_proc = time.perf_counter() - t0

    results.append({
        "workload": "I/O-Bound (8 x 80ms socket waits)",
        "sequential_s": round(io_seq, 4),
        "thread_pool_s": round(io_thread, 4),
        "process_pool_s": round(io_proc, 4),
        "thread_speedup": f"{io_seq / io_thread:.2f}x",
        "process_speedup": f"{io_seq / io_proc:.2f}x",
    })

    # 4. CPU-bound sequential
    t0 = time.perf_counter()
    for _ in range(num_tasks):
        cpu_bound_task(180_000)
    cpu_seq = time.perf_counter() - t0

    # 5. CPU-bound ThreadPoolExecutor
    t0 = time.perf_counter()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(cpu_bound_task, [180_000] * num_tasks))
    cpu_thread = time.perf_counter() - t0

    # 6. CPU-bound ProcessPoolExecutor
    t0 = time.perf_counter()
    with ProcessPoolExecutor(max_workers=workers) as pool:
        list(pool.map(cpu_bound_task, [180_000] * num_tasks))
    cpu_proc = time.perf_counter() - t0

    results.append({
        "workload": "CPU-Bound (8 x arithmetic loops)",
        "sequential_s": round(cpu_seq, 4),
        "thread_pool_s": round(cpu_thread, 4),
        "process_pool_s": round(cpu_proc, 4),
        "thread_speedup": f"{cpu_seq / cpu_thread:.2f}x",
        "process_speedup": f"{cpu_seq / cpu_proc:.2f}x",
    })

    return results


# ---------------------------------------------------------------------------
# Task 3, 4, 5: pyodbc TransferService + Stored Proc OUTPUT + queue.Queue
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class TransferRequest:
    request_id: str
    from_account_id: int
    to_account_id: int
    amount: float
    use_stored_proc: bool = False


@contextmanager
def open_pyodbc_connection(conn_str: str = DEFAULT_SQL_CONN_STR) -> Iterator[Any]:
    if pyodbc is None:
        raise RuntimeError("pyodbc is not installed. Run: pip install pyodbc")
    conn = pyodbc.connect(conn_str, autocommit=False)
    try:
        yield conn
    finally:
        conn.close()


class TransferService:
    """SQL Server TransferService supporting explicit transactions and stored procedure OUTPUT calls."""

    def __init__(self, conn_str: str = DEFAULT_SQL_CONN_STR) -> None:
        self.conn_str = conn_str

    def transfer_explicit_tx(self, from_account_id: int, to_account_id: int, amount: float) -> dict[str, Any]:
        """Task 3: Explicit transaction (begin -> debit -> credit -> commit / rollback on failure)."""
        if amount <= 0:
            raise ValueError("Transfer amount must be positive.")
        if from_account_id == to_account_id:
            raise ValueError("Source and destination accounts must differ.")

        with open_pyodbc_connection(self.conn_str) as conn:
            cursor = conn.cursor()
            try:
                # 1. Check & lock source balance
                cursor.execute(
                    "SELECT Balance FROM dbo.BankAccounts WITH (UPDLOCK, HOLDLOCK) WHERE AccountId = ?;",
                    (from_account_id,),
                )
                src_row = cursor.fetchone()
                if src_row is None:
                    raise ValueError(f"Source account {from_account_id} does not exist.")
                if float(src_row[0]) < amount:
                    raise ValueError(
                        f"Insufficient funds in account {from_account_id}: "
                        f"balance={float(src_row[0]):.2f}, requested={amount:.2f}"
                    )

                # 2. Debit source account
                cursor.execute(
                    "UPDATE dbo.BankAccounts SET Balance = Balance - ? WHERE AccountId = ?;",
                    (amount, from_account_id),
                )

                # 3. Credit destination account
                cursor.execute(
                    "UPDATE dbo.BankAccounts SET Balance = Balance + ? WHERE AccountId = ?;",
                    (amount, to_account_id),
                )
                if cursor.rowcount == 0:
                    raise ValueError(f"Destination account {to_account_id} does not exist (rolling back debit).")

                # 4. Record audit entry & commit atomically
                cursor.execute(
                    "INSERT INTO dbo.TransferLedger (FromAccountId, ToAccountId, Amount, Status) "
                    "VALUES (?, ?, ?, 'COMPLETED');",
                    (from_account_id, to_account_id, amount),
                )
                conn.commit()
                return {
                    "status": "COMMITTED",
                    "from_account_id": from_account_id,
                    "to_account_id": to_account_id,
                    "amount": amount,
                }
            except Exception:
                conn.rollback()
                raise

    def transfer_via_stored_proc(
        self, from_account_id: int, to_account_id: int, amount: float
    ) -> str:
        """Task 4: Call dbo.usp_TransferFunds with OUTPUT status parameter and handle errors."""
        tsql = """
            DECLARE @StatusMsg NVARCHAR(200);
            EXEC dbo.usp_TransferFunds
                @FromAccountId = ?,
                @ToAccountId   = ?,
                @Amount        = ?,
                @StatusMessage = @StatusMsg OUTPUT;
            SELECT @StatusMsg AS StatusMessage;
        """
        with open_pyodbc_connection(self.conn_str) as conn:
            cursor = conn.cursor()
            try:
                cursor.execute(tsql, (from_account_id, to_account_id, amount))
                row = cursor.fetchone()
                conn.commit()
                status_msg = str(row[0]) if row else "UNKNOWN"
                if status_msg.startswith("FAILED:") or status_msg.startswith("ERROR:"):
                    raise RuntimeError(status_msg)
                return status_msg
            except Exception:
                conn.rollback()
                raise


def run_producer_consumer_pipeline(
    service: Any,
    requests_by_producer: list[list[TransferRequest]],
) -> list[dict[str, Any]]:
    """Task 5: Multiple producer threads enqueue TransferRequests; a dedicated DB worker processes them."""
    work_queue: queue.Queue[TransferRequest | None] = queue.Queue(maxsize=32)
    processed_results: list[dict[str, Any]] = []

    def db_worker() -> None:
        worker_thread = threading.current_thread().name
        while True:
            req = work_queue.get()
            if req is None:
                work_queue.task_done()
                break
            try:
                if req.use_stored_proc:
                    status = service.transfer_via_stored_proc(
                        req.from_account_id, req.to_account_id, req.amount
                    )
                    processed_results.append({
                        "request_id": req.request_id,
                        "worker": worker_thread,
                        "mode": "STORED_PROC",
                        "outcome": status,
                    })
                else:
                    res = service.transfer_explicit_tx(
                        req.from_account_id, req.to_account_id, req.amount
                    )
                    processed_results.append({
                        "request_id": req.request_id,
                        "worker": worker_thread,
                        "mode": "EXPLICIT_TX",
                        "outcome": res["status"],
                    })
            except Exception as exc:
                processed_results.append({
                    "request_id": req.request_id,
                    "worker": worker_thread,
                    "mode": "STORED_PROC" if req.use_stored_proc else "EXPLICIT_TX",
                    "outcome": f"ROLLED_BACK ({exc})",
                })
            finally:
                work_queue.task_done()

    def producer(prod_idx: int, items: list[TransferRequest]) -> None:
        for req in items:
            work_queue.put(req)

    consumer_thread = threading.Thread(target=db_worker, name="DB-Consumer-Worker")
    consumer_thread.start()

    producer_threads = [
        threading.Thread(
            target=producer,
            args=(idx, batch),
            name=f"Producer-{idx}",
        )
        for idx, batch in enumerate(requests_by_producer, start=1)
    ]
    for pt in producer_threads:
        pt.start()
    for pt in producer_threads:
        pt.join()

    # Wait until every enqueued transfer has been processed, then send sentinel
    work_queue.join()
    work_queue.put(None)
    consumer_thread.join()

    return processed_results
