"""OrderDAO & Persistence Layer using pyodbc (SQL Server 2025) + pymongo audit logging."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
import os
import threading
from typing import Any, Iterator

try:
    import pyodbc
except ImportError:  # pragma: no cover
    pyodbc = None  # type: ignore[assignment]

try:
    from pymongo import MongoClient
except ImportError:  # pragma: no cover
    MongoClient = None  # type: ignore[assignment]


DEFAULT_SQL_CONN_STR = os.getenv(
    "SQLSERVER_CONN_STR",
    "DRIVER={ODBC Driver 18 for SQL Server};"
    "SERVER=localhost,1433;"
    "DATABASE=OrderServiceDB;"
    "UID=sa;"
    "PWD=YourStrong!Passw0rd;"
    "TrustServerCertificate=yes;",
)

DEFAULT_MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")


@dataclass(frozen=True)
class OrderRecord:
    order_id: int
    customer_name: str
    product_id: int
    quantity: int
    total_amount: float
    order_status: str
    created_at_utc: str | None = None


@contextmanager
def get_sql_connection(conn_str: str = DEFAULT_SQL_CONN_STR) -> Iterator[Any]:
    """Context manager yielding a dedicated pyodbc connection with clean commit/rollback/close."""
    if pyodbc is None:
        raise RuntimeError("pyodbc is not installed. Run: pip install pyodbc")
    conn = pyodbc.connect(conn_str, autocommit=False)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


class OrderAuditLogger:
    """Optional pymongo audit trail recording order events into MongoDB 8.0."""

    def __init__(self, mongo_uri: str = DEFAULT_MONGO_URI, db_name: str = "order_service_audit") -> None:
        self.mongo_uri = mongo_uri
        self.db_name = db_name

    def log_event(self, event_type: str, payload: dict[str, Any]) -> None:
        if MongoClient is None:
            return
        with MongoClient(self.mongo_uri, serverSelectionTimeoutMS=1000) as client:
            db = client[self.db_name]
            db["order_events"].insert_one(
                {
                    "event_type": event_type,
                    "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                    **payload,
                }
            )


class OrderDAO:
    """Data Access Object for Orders using parameterised pyodbc queries."""

    def __init__(self, conn_str: str = DEFAULT_SQL_CONN_STR) -> None:
        self.conn_str = conn_str

    def create(
        self,
        customer_name: str,
        product_id: int,
        quantity: int,
        total_amount: float,
        order_status: str = "PLACED",
    ) -> int:
        sql = """
            INSERT INTO dbo.Orders (CustomerName, ProductId, Quantity, TotalAmount, OrderStatus)
            OUTPUT INSERTED.OrderId
            VALUES (?, ?, ?, ?, ?);
        """
        with get_sql_connection(self.conn_str) as conn:
            cursor = conn.cursor()
            cursor.execute(sql, (customer_name, product_id, quantity, total_amount, order_status))
            row = cursor.fetchone()
            return int(row[0])

    def get_by_id(self, order_id: int) -> OrderRecord | None:
        sql = """
            SELECT OrderId, CustomerName, ProductId, Quantity, TotalAmount, OrderStatus,
                   CONVERT(VARCHAR(30), CreatedAtUtc, 126)
            FROM dbo.Orders
            WHERE OrderId = ?;
        """
        with get_sql_connection(self.conn_str) as conn:
            cursor = conn.cursor()
            cursor.execute(sql, (order_id,))
            row = cursor.fetchone()
            if row is None:
                return None
            return OrderRecord(
                order_id=int(row[0]),
                customer_name=str(row[1]),
                product_id=int(row[2]),
                quantity=int(row[3]),
                total_amount=float(row[4]),
                order_status=str(row[5]),
                created_at_utc=str(row[6]),
            )

    def update_status(self, order_id: int, new_status: str) -> bool:
        sql = "UPDATE dbo.Orders SET OrderStatus = ? WHERE OrderId = ?;"
        with get_sql_connection(self.conn_str) as conn:
            cursor = conn.cursor()
            cursor.execute(sql, (new_status, order_id))
            return cursor.rowcount > 0

    def delete(self, order_id: int) -> bool:
        sql = "DELETE FROM dbo.Orders WHERE OrderId = ?;"
        with get_sql_connection(self.conn_str) as conn:
            cursor = conn.cursor()
            cursor.execute(sql, (order_id,))
            return cursor.rowcount > 0

    def list_all(self, status_filter: str | None = None) -> list[OrderRecord]:
        if status_filter is not None:
            sql = """
                SELECT OrderId, CustomerName, ProductId, Quantity, TotalAmount, OrderStatus,
                       CONVERT(VARCHAR(30), CreatedAtUtc, 126)
                FROM dbo.Orders
                WHERE OrderStatus = ?
                ORDER BY OrderId;
            """
            params: tuple[Any, ...] = (status_filter,)
        else:
            sql = """
                SELECT OrderId, CustomerName, ProductId, Quantity, TotalAmount, OrderStatus,
                       CONVERT(VARCHAR(30), CreatedAtUtc, 126)
                FROM dbo.Orders
                ORDER BY OrderId;
            """
            params = ()

        with get_sql_connection(self.conn_str) as conn:
            cursor = conn.cursor()
            cursor.execute(sql, params)
            rows = cursor.fetchall()
            return [
                OrderRecord(
                    order_id=int(r[0]),
                    customer_name=str(r[1]),
                    product_id=int(r[2]),
                    quantity=int(r[3]),
                    total_amount=float(r[4]),
                    order_status=str(r[5]),
                    created_at_utc=str(r[6]),
                )
                for r in rows
            ]

    def place_order_via_proc(
        self, customer_name: str, product_id: int, quantity: int
    ) -> dict[str, Any]:
        """Task 2: Execute stored procedure usp_PlaceOrder via ODBC CALL escape syntax."""
        call_sql = "{CALL dbo.usp_PlaceOrder(?, ?, ?)}"
        with get_sql_connection(self.conn_str) as conn:
            cursor = conn.cursor()
            cursor.execute(call_sql, (customer_name, product_id, quantity))
            result_row = cursor.fetchone()
            if result_row is None:
                raise RuntimeError("usp_PlaceOrder did not return a result row.")
            return {
                "order_id": int(result_row[0]),
                "total_amount": float(result_row[1]),
                "remaining_stock": int(result_row[2]),
            }

    def demonstrate_sql_injection_vs_parameterised(self, malicious_input: str) -> None:
        """Task 3: Compare unsafe f-string SQL query against parameterised query."""
        # UNSAFE: string interpolation lets attacker inject `' OR '1'='1`
        unsafe_sql = f"SELECT OrderId, CustomerName, TotalAmount FROM dbo.Orders WHERE CustomerName = '{malicious_input}'"
        # SAFE: `?` placeholder treats input strictly as a literal string value
        safe_sql = "SELECT OrderId, CustomerName, TotalAmount FROM dbo.Orders WHERE CustomerName = ?"

        with get_sql_connection(self.conn_str) as conn:
            cursor = conn.cursor()
            cursor.execute(unsafe_sql)
            leaked_rows = cursor.fetchall()

            cursor.execute(safe_sql, (malicious_input,))
            safe_rows = cursor.fetchall()

        print(f"Unsafe query built : {unsafe_sql}")
        print(f"Unsafe rows leaked : {len(leaked_rows)} row(s)")
        print(f"Safe query built   : {safe_sql}  | params=({malicious_input!r},)")
        print(f"Safe rows returned : {len(safe_rows)} row(s)")

    def read_order_summary_view(self, batch_size: int = 3) -> None:
        """Task 4: Read vw_order_summary with fetchone(), fetchmany(), and fetchall()."""
        view_sql = "SELECT OrderId, CustomerName, Sku, ProductName, Quantity, TotalAmount, OrderStatus FROM dbo.vw_order_summary ORDER BY OrderId;"
        with get_sql_connection(self.conn_str) as conn:
            # 1. fetchone(): streams one row at a time from the ODBC cursor buffer (O(1) Python memory)
            cur1 = conn.cursor()
            cur1.execute(view_sql)
            first_row = cur1.fetchone()
            print(f"[fetchone]  First row -> {first_row}")

            # 2. fetchmany(size): pulls bounded chunks of rows (O(batch_size) Python memory)
            cur2 = conn.cursor()
            cur2.execute(view_sql)
            chunk = cur2.fetchmany(batch_size)
            print(f"[fetchmany({batch_size})] Chunk count -> {len(chunk)} rows")

            # 3. fetchall(): materializes the entire result set into a Python list (O(N) memory)
            cur3 = conn.cursor()
            cur3.execute(view_sql)
            all_rows = cur3.fetchall()
            print(f"[fetchall]  Total materialized rows -> {len(all_rows)} rows")

    def place_orders_concurrently(
        self,
        total_orders: int = 20,
        product_id: int = 1,
        qty_per_order: int = 1,
        max_workers: int = 5,
    ) -> list[dict[str, Any]]:
        """Task 5: Use ThreadPoolExecutor with one dedicated pyodbc connection per worker task."""

        def _worker(order_num: int) -> dict[str, Any]:
            thread_name = threading.current_thread().name
            # Each worker calls place_order_via_proc(), which opens and closes its own
            # pyodbc.connect() via get_sql_connection() so ODBC connection/transaction state
            # is never shared across threads.
            try:
                res = self.place_order_via_proc(
                    customer_name=f"Concurrent-Customer-{order_num:02d}",
                    product_id=product_id,
                    quantity=qty_per_order,
                )
                return {"order_num": order_num, "thread": thread_name, "status": "SUCCESS", **res}
            except Exception as exc:
                return {"order_num": order_num, "thread": thread_name, "status": "ROLLED_BACK", "error": str(exc)}

        results: list[dict[str, Any]] = []
        with ThreadPoolExecutor(max_workers=max_workers, thread_name_prefix="OrderWorker") as pool:
            futures = [pool.submit(_worker, idx) for idx in range(1, total_orders + 1)]
            for fut in as_completed(futures):
                results.append(fut.result())

        return sorted(results, key=lambda r: r["order_num"])
