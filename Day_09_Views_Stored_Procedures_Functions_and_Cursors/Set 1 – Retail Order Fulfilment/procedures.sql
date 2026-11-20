SET NOCOUNT ON;
GO

-- ============================================================================
-- TASK 2: STORED PROCEDURE WITH OUTPUT PARAMETER & ATOMIC TRANSACTION
-- ============================================================================
CREATE OR ALTER PROCEDURE dbo.usp_PlaceOrder
    @CustomerID   INT,
    @ProductID    INT,
    @Quantity     INT,
    @NewOrderID   INT OUTPUT
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    DECLARE @UnitPrice    DECIMAL(10, 2);
    DECLARE @CurrentStock INT;
    DECLARE @Discontinued BIT;

    SET @NewOrderID = NULL;

    BEGIN TRY
        IF @Quantity <= 0
            THROW 53001, 'Order quantity must be greater than zero.', 1;

        IF NOT EXISTS (SELECT 1 FROM dbo.Customers WHERE CustomerID = @CustomerID)
            THROW 53002, 'Invalid CustomerID provided.', 1;

        BEGIN TRANSACTION;

        -- Lock product row (UPDLOCK, HOLDLOCK) to prevent race-condition overselling
        SELECT
            @UnitPrice    = SellingPrice,
            @CurrentStock = StockQty,
            @Discontinued = IsDiscontinued
        FROM dbo.Products WITH (UPDLOCK, HOLDLOCK)
        WHERE ProductID = @ProductID;

        IF @UnitPrice IS NULL
            THROW 53003, 'Product does not exist.', 1;

        IF @Discontinued = 1
            THROW 53004, 'Cannot place order: Product is discontinued.', 1;

        IF @CurrentStock < @Quantity
            THROW 53005, 'Insufficient stock available to fulfil order.', 1;

        -- 1. Insert Order Header
        INSERT INTO dbo.Orders (CustomerID, OrderStatus, OrderDate)
        VALUES (@CustomerID, 'CONFIRMED', SYSDATETIME());

        SET @NewOrderID = SCOPE_IDENTITY();

        -- 2. Insert Order Line
        INSERT INTO dbo.OrderLines (OrderID, ProductID, Quantity, UnitPrice)
        VALUES (@NewOrderID, @ProductID, @Quantity, @UnitPrice);

        -- 3. Decrement Product Stock
        UPDATE dbo.Products
        SET StockQty = StockQty - @Quantity
        WHERE ProductID = @ProductID;

        COMMIT TRANSACTION;
        PRINT CONCAT('SUCCESS: Order #', @NewOrderID, ' created and stock updated.');
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0
            ROLLBACK TRANSACTION;

        SET @NewOrderID = -1;
        PRINT CONCAT('FAILED & ROLLED BACK | Error ', ERROR_NUMBER(), ': ', ERROR_MESSAGE());
        THROW;
    END CATCH
END;
GO

-- Test Task 2: Execute usp_PlaceOrder and capture @NewOrderID OUTPUT
PRINT '=== TASK 2A: VALID ORDER PLACEMENT WITH OUTPUT PARAMETER ===';
DECLARE @PlacedOrderNum INT;

EXEC dbo.usp_PlaceOrder
    @CustomerID = 1,
    @ProductID  = 101,
    @Quantity   = 3,
    @NewOrderID = @PlacedOrderNum OUTPUT;

SELECT @PlacedOrderNum AS ReturnedOrderNumber;
SELECT ProductID, ProductName, StockQty FROM dbo.Products WHERE ProductID = 101;
GO

PRINT '=== TASK 2B: INSUFFICIENT STOCK ROLLBACK TEST ===';
DECLARE @FailedOrderNum INT;
BEGIN TRY
    EXEC dbo.usp_PlaceOrder
        @CustomerID = 2,
        @ProductID  = 103,   -- Only 4 in stock
        @Quantity   = 50,
        @NewOrderID = @FailedOrderNum OUTPUT;
END TRY
BEGIN CATCH
    SELECT @FailedOrderNum AS ReturnedOrderNumberOnFailure;
END CATCH;
GO

-- ============================================================================
-- TASK 3A: SCALAR FUNCTION – dbo.fn_OrderTotalWithTax
-- ============================================================================
CREATE OR ALTER FUNCTION dbo.fn_OrderTotalWithTax
(
    @OrderID INT,
    @TaxRate DECIMAL(5, 4) = 0.1800   -- Default 18% GST
)
RETURNS DECIMAL(12, 2)
AS
BEGIN
    DECLARE @TotalWithTax DECIMAL(12, 2);

    SELECT @TotalWithTax = CAST(
        SUM(ol.Quantity * ol.UnitPrice) * (1.0 + @TaxRate)
        AS DECIMAL(12, 2)
    )
    FROM dbo.OrderLines ol
    WHERE ol.OrderID = @OrderID;

    RETURN ISNULL(@TotalWithTax, 0.00);
END;
GO

-- ============================================================================
-- TASK 3B: INLINE TABLE-VALUED FUNCTION (iTVF) – dbo.fn_GetCustomerOrders
-- ============================================================================
CREATE OR ALTER FUNCTION dbo.fn_GetCustomerOrders
(
    @CustomerID INT
)
RETURNS TABLE
AS
RETURN
(
    SELECT
        o.OrderID,
        o.OrderDate,
        o.OrderStatus,
        COUNT(ol.OrderLineID) AS TotalLineItems,
        SUM(ol.Quantity * ol.UnitPrice) AS PreTaxSubtotal,
        dbo.fn_OrderTotalWithTax(o.OrderID, 0.18) AS GrandTotalWithTax
    FROM dbo.Orders o
    LEFT JOIN dbo.OrderLines ol
        ON o.OrderID = ol.OrderID
    WHERE o.CustomerID = @CustomerID
    GROUP BY
        o.OrderID,
        o.OrderDate,
        o.OrderStatus
);
GO

PRINT '=== TASK 3: CALLING SCALAR FUNCTION & INLINE TVF ===';
SELECT
    c.CustomerID,
    c.CustomerName,
    co.OrderID,
    co.OrderStatus,
    co.TotalLineItems,
    co.PreTaxSubtotal,
    co.GrandTotalWithTax
FROM dbo.Customers c
CROSS APPLY dbo.fn_GetCustomerOrders(c.CustomerID) co
ORDER BY c.CustomerID, co.OrderID;
GO