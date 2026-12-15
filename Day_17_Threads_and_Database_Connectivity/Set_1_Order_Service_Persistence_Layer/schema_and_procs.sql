-- ============================================================================
-- Day 17 - Set 1: Order Service Persistence Layer (SQL Server 2025 T-SQL)
-- ============================================================================

IF OBJECT_ID('dbo.vw_order_summary', 'V') IS NOT NULL
    DROP VIEW dbo.vw_order_summary;
GO

IF OBJECT_ID('dbo.usp_PlaceOrder', 'P') IS NOT NULL
    DROP PROCEDURE dbo.usp_PlaceOrder;
GO

IF OBJECT_ID('dbo.Orders', 'U') IS NOT NULL
    DROP TABLE dbo.Orders;
GO

IF OBJECT_ID('dbo.Products', 'U') IS NOT NULL
    DROP TABLE dbo.Products;
GO

CREATE TABLE dbo.Products (
    ProductId     INT           IDENTITY(1,1) PRIMARY KEY,
    Sku           NVARCHAR(32)  NOT NULL UNIQUE,
    ProductName   NVARCHAR(120) NOT NULL,
    UnitPrice     DECIMAL(10,2) NOT NULL CHECK (UnitPrice >= 0),
    StockQty      INT           NOT NULL CHECK (StockQty >= 0)
);
GO

CREATE TABLE dbo.Orders (
    OrderId        INT           IDENTITY(1,1) PRIMARY KEY,
    CustomerName   NVARCHAR(120) NOT NULL,
    ProductId      INT           NOT NULL FOREIGN KEY REFERENCES dbo.Products(ProductId),
    Quantity       INT           NOT NULL CHECK (Quantity > 0),
    TotalAmount    DECIMAL(12,2) NOT NULL CHECK (TotalAmount >= 0),
    OrderStatus    NVARCHAR(24)  NOT NULL DEFAULT 'PLACED',
    CreatedAtUtc   DATETIME2     NOT NULL DEFAULT SYSUTCDATETIME()
);
GO

-- Seed initial catalog products
INSERT INTO dbo.Products (Sku, ProductName, UnitPrice, StockQty)
VALUES
    ('SKU-101', 'Wireless Keyboard', 45.00, 30),
    ('SKU-102', 'USB-C Dock',       110.00,  5),
    ('SKU-103', '27-inch Monitor',  290.00,  2);
GO

-- Reporting view for Task 4 (fetchone, fetchmany, fetchall)
CREATE VIEW dbo.vw_order_summary AS
SELECT
    o.OrderId,
    o.CustomerName,
    p.Sku,
    p.ProductName,
    o.Quantity,
    o.TotalAmount,
    o.OrderStatus,
    o.CreatedAtUtc
FROM dbo.Orders o
INNER JOIN dbo.Products p ON o.ProductId = p.ProductId;
GO

-- Stored procedure for Task 2 & Task 5: transactional order placement
CREATE PROCEDURE dbo.usp_PlaceOrder
    @CustomerName NVARCHAR(120),
    @ProductId    INT,
    @Quantity     INT
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    BEGIN TRY
        BEGIN TRANSACTION;

        DECLARE @CurrentStock INT;
        DECLARE @UnitPrice    DECIMAL(10,2);

        -- Lock row with UPDLOCK, HOLDLOCK to prevent lost updates under concurrent threads
        SELECT
            @CurrentStock = StockQty,
            @UnitPrice    = UnitPrice
        FROM dbo.Products WITH (UPDLOCK, HOLDLOCK)
        WHERE ProductId = @ProductId;

        IF @CurrentStock IS NULL
        BEGIN
            THROW 50001, 'Product not found.', 1;
        END

        IF @Quantity <= 0
        BEGIN
            THROW 50002, 'Quantity must be positive.', 1;
        END

        IF @CurrentStock < @Quantity
        BEGIN
            THROW 50003, 'Insufficient stock to place order. Rolling back transaction.', 1;
        END

        UPDATE dbo.Products
        SET StockQty = StockQty - @Quantity
        WHERE ProductId = @ProductId;

        DECLARE @TotalAmount DECIMAL(12,2) = @UnitPrice * @Quantity;

        INSERT INTO dbo.Orders (CustomerName, ProductId, Quantity, TotalAmount, OrderStatus)
        VALUES (@CustomerName, @ProductId, @Quantity, @TotalAmount, 'CONFIRMED');

        DECLARE @NewOrderId INT = CAST(SCOPE_IDENTITY() AS INT);

        COMMIT TRANSACTION;

        SELECT
            @NewOrderId  AS OrderId,
            @TotalAmount AS TotalAmount,
            (@CurrentStock - @Quantity) AS RemainingStock;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0
            ROLLBACK TRANSACTION;
        THROW;
    END CATCH
END;
GO
