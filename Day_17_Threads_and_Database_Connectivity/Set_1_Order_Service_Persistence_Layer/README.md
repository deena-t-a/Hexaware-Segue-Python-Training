# Day 17 – Threads and Database Connectivity (`pyodbc` and `pymongo`)
## Set 1 – Order Service Persistence Layer

A Python 3.13 + SQL Server 2025 persistence layer implementing `OrderDAO` with parameterised `pyodbc` queries, context-managed connections, transactional stored procedure execution (`usp_PlaceOrder`) with rollback on insufficient stock, SQL injection prevention, view cursor fetching (`fetchone`, `fetchmany`, `fetchall`), and concurrent order placement via `ThreadPoolExecutor`.

## Folder Structure

```text
Set_1_Order_Service_Persistence_Layer/
├── schema_and_procs.sql   # SQL Server DDL for Products, Orders, vw_order_summary, and usp_PlaceOrder
├── order_dao.py           # OrderDAO, context manager, pyodbc CALL syntax, pymongo audit logger & ThreadPoolExecutor
├── run_demo.py            # Executable end-to-end verification script (live SQL Server or local mode)
├── console_evidence.txt   # Captured console output showing rollback, SQL injection defense & concurrency
└── README.md              # Architecture notes, memory/threading analysis, and run instructions
```

## Prerequisites & Setup

```bash
pip install pyodbc pymongo
```
1. Execute `schema_and_procs.sql` on your SQL Server 2025 instance (`OrderServiceDB`).
2. Run the local end-to-end demonstration (no external DB needed):
   ```bash
   python run_demo.py
   ```
3. Or run against live SQL Server:
   ```bash
   export USE_LIVE_SQLSERVER=1
   export SQLSERVER_CONN_STR="DRIVER={ODBC Driver 18 for SQL Server};SERVER=localhost,1433;DATABASE=OrderServiceDB;UID=sa;PWD=YourStrong!Passw0rd;TrustServerCertificate=yes;"
   python run_demo.py
   ```

## Technical Explanations

### 1. Memory Effect of `fetchone()`, `fetchmany(size)`, and `fetchall()`
* **`fetchone()`:** Retrieves a single row from the underlying ODBC cursor buffer per call ($O(1)$ Python memory overhead). Ideal for streaming large result sets one record at a time without loading the full query output into RAM.
* **`fetchmany(size)`:** Fetches a bounded batch of `size` rows into a Python `list` ($O(\text{size})$ memory). Balances network/driver round-trips with predictable memory consumption during chunked ETL or pagination.
* **`fetchall()`:** Materializes every remaining row from the result set into a single Python `list` in memory ($O(N)$ memory). Convenient for small lookup tables or views, but risks high memory spikes on large tables.

### 2. Why `ThreadPoolExecutor` Requires One Connection per Thread (and How the GIL Applies)
* **Thread Safety & ODBC State:** A `pyodbc.Connection` (and its active transaction state `BEGIN TRAN` / `COMMIT` / `ROLLBACK`) is not safe to share concurrently across threads. Sharing a single connection causes interleaved SQL statements, `HY000` busy-connection driver errors, or one thread committing/rolling back another thread's uncommitted work. Opening a dedicated connection per worker task via `with get_sql_connection() as conn:` isolates each order's transaction.
* **Role of the GIL:** Database calls over TCP/IP sockets are **I/O-bound**. While a worker thread waits for SQL Server to execute `usp_PlaceOrder`, CPython releases the Global Interpreter Lock (GIL), allowing other threads in the `ThreadPoolExecutor` to submit queries concurrently.

## Console Evidence (Rollback, SQL Injection & Concurrency)

```text
=== TASK 1: OrderDAO Parameterised CRUD Operations ===
Created & Read Order #1: (1, 'Alice Johnson', 'PLACED', 90.0)
Updated Order #1 Status: (1, 'SHIPPED')
Deleted Order #2; Remaining Orders: [(1, 'Alice Johnson')]

=== TASK 2: Stored Procedure usp_PlaceOrder & Rollback on Insufficient Stock ===
Initial Stock for ProductId=3 (27-inch Monitor): 2 | Total Orders: 1
Valid Call -> `{CALL dbo.usp_PlaceOrder(?, ?, ?)}` succeeded: {'order_id': 3, 'total_amount': 580.0, 'remaining_stock': 0}
Stock after valid order: 0 | Total Orders: 2
Attempting order for ProductId=3 with quantity=5 (exceeds remaining stock=0)...
Stored Procedure Exception Caught: Insufficient stock (available=0, requested=5). Rolling back.
Post-Rollback Verification -> Stock=0 (unchanged), Total Orders=2 (no partial row)

=== TASK 3: SQL Injection Demonstration vs. Parameterised Query ===
Malicious Input       : "' OR '1'='1"
String-Formatted SQL  : SELECT OrderId, CustomerName, TotalAmount FROM Orders WHERE CustomerName = '' OR '1'='1';
  -> Result (VULNERABLE): Returned 2 rows -> [(1, 'Alice Johnson', 90.0), (3, 'Claire Danes', 580.0)]
Parameterised SQL     : SELECT OrderId, CustomerName, TotalAmount FROM Orders WHERE CustomerName = ?; | params=("' OR '1'='1",)
  -> Result (PROTECTED) : Returned 0 rows -> []

=== TASK 4: Reading vw_order_summary with fetchone(), fetchmany(), fetchall() ===
fetchone()     -> (1, 'Alice Johnson', 'SKU-101', 2, 90.0, 'SHIPPED')
fetchmany(2)   -> [(1, 'Alice Johnson', 'SKU-101', 2, 90.0, 'SHIPPED'), (3, 'Claire Danes', 'SKU-103', 2, 580.0, 'CONFIRMED')]
fetchall()     -> [(1, 'Alice Johnson', 'SKU-101', 2, 90.0, 'SHIPPED'), (3, 'Claire Danes', 'SKU-103', 2, 580.0, 'CONFIRMED')]

=== TASK 5: ThreadPoolExecutor Placing 20 Orders Concurrently (1 Connection per Thread) ===
Starting Stock for ProductId=1 (Wireless Keyboard): 30
Placed 20 concurrent orders across 5 worker threads: ['PoolWorker_0', 'PoolWorker_1', 'PoolWorker_2', 'PoolWorker_3', 'PoolWorker_4']
Sample first 3 concurrent results: [{'order_idx': 1, 'thread': 'PoolWorker_0', 'order_id': 4, 'total_amount': 45.0, 'remaining_stock': 29}, {'order_idx': 2, 'thread': 'PoolWorker_1', 'order_id': 5, 'total_amount': 45.0, 'remaining_stock': 28}, {'order_idx': 3, 'thread': 'PoolWorker_2', 'order_id': 10, 'total_amount': 45.0, 'remaining_stock': 23}]
Final Stock for ProductId=1 (30 - 20 = 10): 10
Final Total Orders in Database: 22
```
