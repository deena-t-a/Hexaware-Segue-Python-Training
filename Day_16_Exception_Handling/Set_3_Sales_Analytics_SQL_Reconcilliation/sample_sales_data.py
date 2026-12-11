"""Sample retail sales dataset including intentional DataQualityError rows."""

from __future__ import annotations

RAW_SALES_ROWS: list[dict[str, object]] = [
    {"order_id": "SO-1001", "order_date": "2026-01-12", "customer_id": "C01", "customer_name": "Aarav",  "category": "Electronics", "region": "South", "city": "Chennai",   "quantity": 2, "unit_price": 1500.00},
    {"order_id": "SO-1002", "order_date": "2026-01-18", "customer_id": "C02", "customer_name": "Diya",   "category": "Apparel",     "region": "South", "city": "Bengaluru", "quantity": 3, "unit_price": 800.00},
    {"order_id": "SO-1003", "order_date": "2026-01-25", "customer_id": "C01", "customer_name": "Aarav",  "category": "Groceries",   "region": "South", "city": "Chennai",   "quantity": 5, "unit_price": 200.00},
    {"order_id": "SO-1004", "order_date": "2026-02-04", "customer_id": "C03", "customer_name": "Kabir",  "category": "Electronics", "region": "West",  "city": "Mumbai",    "quantity": 1, "unit_price": 4500.00},
    {"order_id": "SO-1005", "order_date": "2026-02-11", "customer_id": "C04", "customer_name": "Meera",  "category": "Home",        "region": "West",  "city": "Pune",      "quantity": 2, "unit_price": 1200.00},
    {"order_id": "SO-1006", "order_date": "2026-02-14", "customer_id": "C02", "customer_name": "Diya",   "category": "Electronics", "region": "South", "city": "Bengaluru", "quantity": 1, "unit_price": 3200.00},
    {"order_id": "SO-1007", "order_date": "2026-02-20", "customer_id": "C05", "customer_name": "Rohan",  "category": "Apparel",     "region": "North", "city": "Delhi",     "quantity": 4, "unit_price": 650.00},
    {"order_id": "SO-1008", "order_date": "2026-03-03", "customer_id": "C01", "customer_name": "Aarav",  "category": "Home",        "region": "South", "city": "Chennai",   "quantity": 1, "unit_price": 2800.00},
    {"order_id": "SO-1009", "order_date": "2026-03-09", "customer_id": "C06", "customer_name": "Ananya", "category": "Groceries",   "region": "North", "city": "Jaipur",    "quantity": 6, "unit_price": 250.00},
    {"order_id": "SO-1010", "order_date": "2026-03-15", "customer_id": "C03", "customer_name": "Kabir",  "category": "Apparel",     "region": "West",  "city": "Mumbai",    "quantity": 2, "unit_price": 1100.00},
    {"order_id": "SO-1011", "order_date": "2026-03-22", "customer_id": "C04", "customer_name": "Meera",  "category": "Electronics", "region": "West",  "city": "Pune",      "quantity": 1, "unit_price": 5000.00},
    {"order_id": "SO-1012", "order_date": "2026-03-28", "customer_id": "C07", "customer_name": "Vikram", "category": "Groceries",   "region": "South", "city": "Chennai",   "quantity": 4, "unit_price": 300.00},
    # Intentional DataQualityError rows (missing/None unit_price)
    {"order_id": "SO-BAD-1", "order_date": "2026-02-18", "customer_id": "C08", "customer_name": "Neha",  "category": "Electronics", "region": "North", "city": "Delhi",     "quantity": 1, "unit_price": None},
    {"order_id": "SO-BAD-2", "order_date": "2026-03-19", "customer_id": "C09", "customer_name": "Arjun", "category": "Home",        "region": "West",  "city": "Mumbai",    "quantity": 2, "unit_price": None},
]
