SET NOCOUNT ON;
GO

DROP VIEW IF EXISTS dbo.vw_active_standard_products;
DROP VIEW IF EXISTS dbo.vw_low_stock;
DROP VIEW IF EXISTS dbo.vw_order_summary;

DROP TABLE IF EXISTS dbo.OrderFollowUps;
DROP TABLE IF EXISTS dbo.OrderLines;
DROP TABLE IF EXISTS dbo.Orders;
DROP TABLE IF EXISTS dbo.Products;
DROP TABLE IF EXISTS dbo.Customers;
GO

CREATE TABLE dbo.Customers (
    CustomerID    INT PRIMARY KEY,
    CustomerName  VARCHAR(100) NOT NULL,
    Email         VARCHAR(150) NOT NULL,
    City          VARCHAR(50)  NOT NULL
);

CREATE TABLE dbo.Products (
    ProductID     INT PRIMARY KEY,
    ProductName   VARCHAR(100)   NOT NULL,
    Category      VARCHAR(50)    NOT NULL,
    SellingPrice  DECIMAL(10, 2) NOT NULL CHECK (SellingPrice > 0),
    CostPrice     DECIMAL(10, 2) NOT NULL CHECK (CostPrice > 0),   
    SupplierName  VARCHAR(100)   NOT NULL,                         
    StockQty      INT            NOT NULL CHECK (StockQty >= 0),
    ReorderLevel  INT            NOT NULL DEFAULT 10,
    IsDiscontinued BIT           NOT NULL DEFAULT 0
);

CREATE TABLE dbo.Orders (
    OrderID       INT IDENTITY(10001, 1) PRIMARY KEY,
    CustomerID    INT            NOT NULL FOREIGN KEY REFERENCES dbo.Customers(CustomerID),
    OrderStatus   VARCHAR(20)    NOT NULL CHECK (OrderStatus IN ('PENDING', 'CONFIRMED', 'SHIPPED', 'DELIVERED', 'CANCELLED')),
    OrderDate     DATETIME2      NOT NULL DEFAULT SYSDATETIME()
);

CREATE TABLE dbo.OrderLines (
    OrderLineID   INT IDENTITY(1, 1) PRIMARY KEY,
    OrderID       INT            NOT NULL FOREIGN KEY REFERENCES dbo.Orders(OrderID),
    ProductID     INT            NOT NULL FOREIGN KEY REFERENCES dbo.Products(ProductID),
    Quantity      INT            NOT NULL CHECK (Quantity > 0),
    UnitPrice     DECIMAL(10, 2) NOT NULL
);

CREATE TABLE dbo.OrderFollowUps (
    FollowUpID    INT IDENTITY(1, 1) PRIMARY KEY,
    OrderID       INT            NOT NULL FOREIGN KEY REFERENCES dbo.Orders(OrderID),
    FollowUpNote  VARCHAR(250)   NOT NULL,
    CreatedAt     DATETIME2      NOT NULL DEFAULT SYSDATETIME()
);
GO

INSERT INTO dbo.Customers (CustomerID, CustomerName, Email, City)
VALUES
    (1, 'Aarav Menon',    'aarav@example.com',    'Chennai'),
    (2, 'Divya Krishnan', 'divya@example.com',    'Bengaluru'),
    (3, 'Rohan Verma',    'rohan@example.com',    'Mumbai');

INSERT INTO dbo.Products (ProductID, ProductName, Category, SellingPrice, CostPrice, SupplierName, StockQty, ReorderLevel, IsDiscontinued)
VALUES
    (101, 'Wireless Keyboard',   'Electronics', 2500.00, 1450.00, 'Shenzhen Peripherals Ltd', 25, 10, 0),
    (102, 'Noise-Cancel Headset','Electronics', 6500.00, 3800.00, 'AudioTech Global',          6, 10, 0),
    (103, 'USB-C Hub 7-in-1',    'Electronics', 1800.00,  950.00, 'Shenzhen Peripherals Ltd',  4, 12, 0),
    (104, 'Laptop Stand Alloy',  'Accessories', 1500.00,  720.00, 'ErgoWorks India',          30, 10, 0),
    (105, 'Legacy VGA Adapter',  'Accessories',  600.00,  250.00, 'OldStock Distributors',     2,  5, 1);

-- Seed sample orders (including orders pending > 3 days for Task 4)
INSERT INTO dbo.Orders (CustomerID, OrderStatus, OrderDate)
VALUES
    (1, 'PENDING',   DATEADD(DAY, -6, SYSDATETIME())), -- Overdue (> 3 days)
    (2, 'PENDING',   DATEADD(DAY, -4, SYSDATETIME())), -- Overdue (> 3 days)
    (3, 'PENDING',   DATEADD(DAY, -1, SYSDATETIME())), -- Not overdue (1 day)
    (1, 'SHIPPED',   DATEADD(DAY, -5, SYSDATETIME())),
    (2, 'DELIVERED', DATEADD(DAY, -10, SYSDATETIME()));

INSERT INTO dbo.OrderLines (OrderID, ProductID, Quantity, UnitPrice)
VALUES
    (10001, 101, 2, 2500.00),
    (10001, 104, 1, 1500.00),
    (10002, 102, 1, 6500.00),
    (10003, 103, 2, 1800.00),
    (10004, 101, 1, 2500.00),
    (10005, 104, 3, 1500.00);
GO

-- ============================================================================
-- 1A. VIEW: vw_order_summary (Hides CostPrice and SupplierName)
-- ============================================================================
CREATE OR ALTER VIEW dbo.vw_order_summary
AS
SELECT
    o.OrderID,
    o.OrderDate,
    o.OrderStatus,
    c.CustomerID,
    c.CustomerName,
    c.City AS ShippingCity,
    p.ProductID,
    p.ProductName,
    p.Category,
    ol.Quantity,
    ol.UnitPrice AS CustomerUnitPrice,
    (ol.Quantity * ol.UnitPrice) AS LineSubtotal
    -- Notice: p.CostPrice and p.SupplierName are intentionally excluded!
FROM dbo.Orders o
INNER JOIN dbo.Customers c
    ON o.CustomerID = c.CustomerID
INNER JOIN dbo.OrderLines ol
    ON o.OrderID = ol.OrderID
INNER JOIN dbo.Products p
    ON ol.ProductID = p.ProductID;
GO

PRINT '=== VIEW 1: vw_order_summary (Cost & Supplier Hidden) ===';
SELECT * FROM dbo.vw_order_summary ORDER BY OrderID;
GO

-- ============================================================================
-- 1B. VIEW: vw_low_stock (Active products at or below ReorderLevel)
-- ============================================================================
CREATE OR ALTER VIEW dbo.vw_low_stock
AS
SELECT
    ProductID,
    ProductName,
    Category,
    StockQty,
    ReorderLevel,
    (ReorderLevel - StockQty) AS ShortageUnits,
    SupplierName
FROM dbo.Products
WHERE StockQty <= ReorderLevel
  AND IsDiscontinued = 0;
GO

PRINT '=== VIEW 2: vw_low_stock ===';
SELECT * FROM dbo.vw_low_stock;
GO

-- ============================================================================
-- 1C. UPDATABLE VIEW WITH CHECK OPTION
-- Restricts fulfilment clerks to managing ONLY active (non-discontinued)
-- products priced <= 10,000.00. Any INSERT/UPDATE violating the WHERE clause
-- is rejected by SQL Server!
-- ============================================================================
CREATE OR ALTER VIEW dbo.vw_active_standard_products
AS
SELECT
    ProductID,
    ProductName,
    Category,
    SellingPrice,
    StockQty,
    ReorderLevel,
    IsDiscontinued
FROM dbo.Products
WHERE IsDiscontinued = 0
  AND SellingPrice <= 10000.00
WITH CHECK OPTION;
GO

PRINT '=== VIEW 3A: VALID UPDATE THROUGH UPDATABLE VIEW ===';
UPDATE dbo.vw_active_standard_products
SET StockQty = 18
WHERE ProductID = 102; -- Succeeds because IsDiscontinued = 0 and SellingPrice = 6500 <= 10000

SELECT ProductID, ProductName, SellingPrice, StockQty FROM dbo.vw_active_standard_products WHERE ProductID = 102;
GO

PRINT '=== VIEW 3B: INVALID UPDATE BLOCKED BY WITH CHECK OPTION ===';
BEGIN TRY
    -- Attempt to raise SellingPrice above 10,000.00 through the view -> FAILS!
    UPDATE dbo.vw_active_standard_products
    SET SellingPrice = 12500.00
    WHERE ProductID = 102;
END TRY
BEGIN CATCH
    PRINT CONCAT('BLOCKED BY WITH CHECK OPTION | Error ', ERROR_NUMBER(), ': ', ERROR_MESSAGE());
END CATCH;
GO