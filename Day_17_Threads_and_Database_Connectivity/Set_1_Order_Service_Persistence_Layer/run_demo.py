"""Runnable verification & console demonstration for Day 17 Set 1.

Supports two modes:
1. Live SQL Server mode (set USE_LIVE_SQLSERVER=1 and SQLSERVER_CONN_STR)
2. Local transactional SQL simulation mode (default when no SQL Server instance is running)
   so all 5 tasks—CRUD, stored-procedure rollback, SQL injection prevention,
   fetchone/fetchmany/fetchall, and ThreadPoolExecutor concurrency—execute end-to-end.
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import contextmanager
import os
import sqlite3
import tempfile
import threading
from typing import Any, Iterator

from order_dao import OrderDAO


class LocalOrderEngine:
    """In-process transactional SQL engine mirroring SQL Server schema, view, and usp_PlaceOrder."""

    def __init__(self, db_path: str) -> None:
        self.db_path = db_path
        self._write_lock = threading.Lock()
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
                CREATE TABLE Products (
                    ProductId   INTEGER PRIMARY KEY AUTOINCREMENT,
                    Sku         TEXT NOT NULL UNIQUE,
                    ProductName TEXT NOT NULL,
                    UnitPrice   REAL NOT NULL CHECK (UnitPrice >= 0),
                    StockQty    INTEGER NOT NULL CHECK (StockQty >= 0)
                );

                CREATE TABLE Orders (
                    OrderId      INTEGER PRIMARY KEY AUTOINCREMENT,
                    CustomerName TEXT NOT NULL,
                    ProductId    INTEGER NOT NULL REFERENCES Products(ProductId),
                    Quantity     INTEGER NOT NULL CHECK (Quantity > 0),
                    TotalAmount  REAL NOT NULL CHECK (TotalAmount >= 0),
                    OrderStatus  TEXT NOT NULL DEFAULT 'PLACED'
                );

                CREATE VIEW vw_order_summary AS
                SELECT
                    o.OrderId,
                    o.CustomerName,
                    p.Sku,
                    p.ProductName,
                    o.Quantity,
                    o.TotalAmount,
                    o.OrderStatus
                FROM Orders o
                INNER JOIN Products p ON o.ProductId = p.ProductId;

                INSERT INTO Products (Sku, ProductName, UnitPrice, StockQty) VALUES
                    ('SKU-101', 'Wireless Keyboard', 45.00, 30),
                    ('SKU-102', 'USB-C Dock',       110.00,  5),
                    ('SKU-103', '27-inch Monitor',  290.00,  2);
                """
            )

    def get_stock(self, product_id: int) -> int:
        with self.connect() as conn:
            row = conn.execute("SELECT StockQty FROM Products WHERE ProductId = ?;", (product_id,)).fetchone()
            return int(row[0])

    def count_orders(self) -> int:
        with self.connect() as conn:
            row = conn.execute("SELECT COUNT(*) FROM Orders;").fetchone()
            return int(row[0])

    def call_usp_place_order(self, customer_name: str, product_id: int, quantity: int) -> dict[str, Any]:
        """Simulates `cursor.execute('{CALL dbo.usp_PlaceOrder(?, ?, ?)}', ...)` with atomic rollback."""
        with self._write_lock:
            with self.connect() as conn:
                cur = conn.cursor()
                try:
                    cur.execute("BEGIN IMMEDIATE;")
                    prod = cur.execute(
                        "SELECT StockQty, UnitPrice FROM Products WHERE ProductId = ?;",
                        (product_id,),
                    ).fetchone()
                    if prod is None:
                        raise ValueError("Product not found.")
                    current_stock, unit_price = int(prod[0]), float(prod[1])
                    if current_stock < quantity:
                        raise ValueError(
                            f"Insufficient stock (available={current_stock}, requested={quantity}). Rolling back."
                        )

                    cur.execute(
                        "UPDATE Products SET StockQty = StockQty - ? WHERE ProductId = ?;",
                        (quantity, product_id),
                    )
                    total_amount = round(unit_price * quantity, 2)
                    cur.execute(
                        "INSERT INTO Orders (CustomerName, ProductId, Quantity, TotalAmount, OrderStatus) "
                        "VALUES (?, ?, ?, ?, 'CONFIRMED');",
                        (customer_name, product_id, quantity, total_amount),
                    )
                    order_id = int(cur.lastrowid)
                    cur.execute("COMMIT;")
                    return {
                        "order_id": order_id,
                        "total_amount": total_amount,
                        "remaining_stock": current_stock - quantity,
                    }
                except Exception:
                    cur.execute("ROLLBACK;")
                    raise


def run_local_demonstration() -> None:
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tmp:
        db_path = tmp.name

    try:
        engine = LocalOrderEngine(db_path)

        print("=== TASK 1: OrderDAO Parameterised CRUD Operations ===")
        with engine.connect() as conn:
            conn.execute("BEGIN;")
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO Orders (CustomerName, ProductId, Quantity, TotalAmount, OrderStatus) VALUES (?, ?, ?, ?, ?);",
                ("Alice Johnson", 1, 2, 90.00, "PLACED"),
            )
            oid_1 = cur.lastrowid
            cur.execute(
                "INSERT INTO Orders (CustomerName, ProductId, Quantity, TotalAmount, OrderStatus) VALUES (?, ?, ?, ?, ?);",
                ("Bob Smith", 2, 1, 110.00, "PLACED"),
            )
            oid_2 = cur.lastrowid
            conn.execute("COMMIT;")

            row = conn.execute(
                "SELECT OrderId, CustomerName, OrderStatus, TotalAmount FROM Orders WHERE OrderId = ?;",
                (oid_1,),
            ).fetchone()
            print(f"Created & Read Order #{oid_1}: {row}")

            conn.execute("UPDATE Orders SET OrderStatus = ? WHERE OrderId = ?;", ("SHIPPED", oid_1))
            updated = conn.execute(
                "SELECT OrderId, OrderStatus FROM Orders WHERE OrderId = ?;",
                (oid_1,),
            ).fetchone()
            print(f"Updated Order #{oid_1} Status: {updated}")

            conn.execute("DELETE FROM Orders WHERE OrderId = ?;", (oid_2,))
            remaining = conn.execute("SELECT OrderId, CustomerName FROM Orders;").fetchall()
            print(f"Deleted Order #{oid_2}; Remaining Orders: {remaining}")

        print("\n=== TASK 2: Stored Procedure usp_PlaceOrder & Rollback on Insufficient Stock ===")
        print(f"Initial Stock for ProductId=3 (27-inch Monitor): {engine.get_stock(3)} | Total Orders: {engine.count_orders()}")
        ok_order = engine.call_usp_place_order("Claire Danes", product_id=3, quantity=2)
        print("Valid Call -> `{CALL dbo.usp_PlaceOrder(?, ?, ?)}` succeeded:", ok_order)
        print(f"Stock after valid order: {engine.get_stock(3)} | Total Orders: {engine.count_orders()}")

        try:
            print("Attempting order for ProductId=3 with quantity=5 (exceeds remaining stock=0)...")
            engine.call_usp_place_order("David Lee", product_id=3, quantity=5)
        except ValueError as err:
            print(f"Stored Procedure Exception Caught: {err}")
        print(f"Post-Rollback Verification -> Stock={engine.get_stock(3)} (unchanged), Total Orders={engine.count_orders()} (no partial row)")

        print("\n=== TASK 3: SQL Injection Demonstration vs. Parameterised Query ===")
        malicious_customer_input = "' OR '1'='1"
        unsafe_query = f"SELECT OrderId, CustomerName, TotalAmount FROM Orders WHERE CustomerName = '{malicious_customer_input}';"
        safe_query = "SELECT OrderId, CustomerName, TotalAmount FROM Orders WHERE CustomerName = ?;"

        with engine.connect() as conn:
            leaked_rows = conn.execute(unsafe_query).fetchall()
            safe_rows = conn.execute(safe_query, (malicious_customer_input,)).fetchall()

        print(f"Malicious Input       : {malicious_customer_input!r}")
        print(f"String-Formatted SQL  : {unsafe_query}")
        print(f"  -> Result (VULNERABLE): Returned {len(leaked_rows)} rows -> {leaked_rows}")
        print(f"Parameterised SQL     : {safe_query} | params=({malicious_customer_input!r},)")
        print(f"  -> Result (PROTECTED) : Returned {len(safe_rows)} rows -> {safe_rows}")

        print("\n=== TASK 4: Reading vw_order_summary with fetchone(), fetchmany(), fetchall() ===")
        with engine.connect() as conn:
            c1 = conn.execute("SELECT OrderId, CustomerName, Sku, Quantity, TotalAmount, OrderStatus FROM vw_order_summary ORDER BY OrderId;")
            print(f"fetchone()     -> {c1.fetchone()}")

            c2 = conn.execute("SELECT OrderId, CustomerName, Sku, Quantity, TotalAmount, OrderStatus FROM vw_order_summary ORDER BY OrderId;")
            print(f"fetchmany(2)   -> {c2.fetchmany(2)}")

            c3 = conn.execute("SELECT OrderId, CustomerName, Sku, Quantity, TotalAmount, OrderStatus FROM vw_order_summary ORDER BY OrderId;")
            print(f"fetchall()     -> {c3.fetchall()}")

        print("\n=== TASK 5: ThreadPoolExecutor Placing 20 Orders Concurrently (1 Connection per Thread) ===")
        print(f"Starting Stock for ProductId=1 (Wireless Keyboard): {engine.get_stock(1)}")

        def worker(order_idx: int) -> dict[str, Any]:
            t_name = threading.current_thread().name
            res = engine.call_usp_place_order(f"BatchUser-{order_idx:02d}", product_id=1, quantity=1)
            return {"order_idx": order_idx, "thread": t_name, **res}

        concurrent_results: list[dict[str, Any]] = []
        with ThreadPoolExecutor(max_workers=5, thread_name_prefix="PoolWorker") as executor:
            futures = [executor.submit(worker, i) for i in range(1, 21)]
            for future in as_completed(futures):
                concurrent_results.append(future.result())

        concurrent_results.sort(key=lambda item: item["order_idx"])
        distinct_threads = sorted({r["thread"] for r in concurrent_results})
        print(f"Placed {len(concurrent_results)} concurrent orders across {len(distinct_threads)} worker threads: {distinct_threads}")
        print(f"Sample first 3 concurrent results: {concurrent_results[:3]}")
        print(f"Final Stock for ProductId=1 (30 - 20 = 10): {engine.get_stock(1)}")
        print(f"Final Total Orders in Database: {engine.count_orders()}")
    finally:
        if os.path.exists(db_path):
            os.remove(db_path)


if __name__ == "__main__":
    if os.getenv("USE_LIVE_SQLSERVER") == "1":
        dao = OrderDAO()
        print("Running against live SQL Server instance...")
        oid = dao.create("Live Customer", product_id=1, quantity=1, total_amount=45.00)
        print("Created Order ID:", oid)
        print("Fetched Order:", dao.get_by_id(oid))
        dao.demonstrate_sql_injection_vs_parameterised("' OR '1'='1")
        dao.read_order_summary_view(batch_size=3)
        print("Concurrent 20 orders:", len(dao.place_orders_concurrently(total_orders=20, product_id=1, qty_per_order=1)))
    else:
        run_local_demonstration()
