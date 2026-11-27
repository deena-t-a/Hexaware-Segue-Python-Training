SET NOCOUNT ON;
GO

DROP TRIGGER IF EXISTS dbo.trg_vw_product_price_ValidateCost;
DROP TRIGGER IF EXISTS dbo.trg_product_price_Audit;
DROP VIEW    IF EXISTS dbo.vw_product_price_manager;

DROP TABLE IF EXISTS dbo.rejected_price_attempts;
DROP TABLE IF EXISTS dbo.price_audit;
DROP TABLE IF EXISTS dbo.product_price;
GO

CREATE TABLE dbo.product_price (
    ProductID     INT PRIMARY KEY,
    SKU           VARCHAR(30)    NOT NULL UNIQUE,
    ProductName   VARCHAR(100)   NOT NULL,
    CostPrice     DECIMAL(10, 2) NOT NULL CHECK (CostPrice > 0),
    SellingPrice  DECIMAL(10, 2) NOT NULL,
    LastUpdatedBy SYSNAME        NOT NULL DEFAULT ORIGINAL_LOGIN(),
    LastUpdatedAt DATETIME2      NOT NULL DEFAULT SYSDATETIME()
);

CREATE TABLE dbo.price_audit (
    AuditID       INT IDENTITY(1, 1) PRIMARY KEY,
    ProductID     INT            NOT NULL,
    SKU           VARCHAR(30)    NOT NULL,
    OldPrice      DECIMAL(10, 2) NOT NULL,
    NewPrice      DECIMAL(10, 2) NOT NULL,
    PriceDelta    AS (NewPrice - OldPrice) PERSISTED,
    ChangedBy     SYSNAME        NOT NULL,
    ChangedAt     DATETIME2      NOT NULL DEFAULT SYSDATETIME()
);

CREATE TABLE dbo.rejected_price_attempts (
    RejectionID       INT IDENTITY(1, 1) PRIMARY KEY,
    ProductID         INT            NOT NULL,
    SKU               VARCHAR(30)    NULL,
    CurrentCostPrice  DECIMAL(10, 2) NOT NULL,
    AttemptedNewPrice DECIMAL(10, 2) NOT NULL,
    RejectionReason   VARCHAR(250)   NOT NULL,
    AttemptedBy       SYSNAME        NOT NULL DEFAULT ORIGINAL_LOGIN(),
    AttemptedAt       DATETIME2      NOT NULL DEFAULT SYSDATETIME()
);
GO

INSERT INTO dbo.product_price (ProductID, SKU, ProductName, CostPrice, SellingPrice)
VALUES
    (101, 'SKU-KB-01', 'Mechanical Gaming Keyboard', 2200.00, 3499.00),
    (102, 'SKU-MS-02', 'Ergonomic Wireless Mouse',   1100.00, 1899.00),
    (103, 'SKU-MN-03', '27-Inch IPS Monitor',       14500.00, 21999.00),
    (104, 'SKU-HD-04', 'USB-C 8-in-1 Docking Hub',   1600.00, 2799.00),
    (105, 'SKU-WC-05', '1080p Autofocus Webcam',     1800.00, 2999.00);
GO

-- ============================================================================
-- TASK 1: AFTER UPDATE TRIGGER ON dbo.product_price (SET-BASED & MULTI-ROW SAFE)
-- Uses inserted and deleted virtual tables; handles 0, 1, or N rows safely.
-- ============================================================================
CREATE OR ALTER TRIGGER dbo.trg_product_price_Audit
ON dbo.product_price
AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;

    -- Exit immediately if 0 rows were affected or SellingPrice was not updated
    IF NOT EXISTS (SELECT 1 FROM inserted) OR NOT UPDATE(SellingPrice)
        RETURN;

    -- Set-based INSERT joining inserted and deleted on Primary Key
    -- Only logs rows where SellingPrice actually changed
    INSERT INTO dbo.price_audit (
        ProductID,
        SKU,
        OldPrice,
        NewPrice,
        ChangedBy,
        ChangedAt
    )
    SELECT
        i.ProductID,
        i.SKU,
        d.SellingPrice AS OldPrice,
        i.SellingPrice AS NewPrice,
        ORIGINAL_LOGIN(),
        SYSDATETIME()
    FROM inserted i
    INNER JOIN deleted d
        ON i.ProductID = d.ProductID
    WHERE i.SellingPrice <> d.SellingPrice;
END;
GO

-- ============================================================================
-- TASK 2: INSTEAD OF UPDATE TRIGGER TO BLOCK & LOG BELOW-COST PRICES
-- Exposed via dbo.vw_product_price_manager so valid updates flow through to
-- dbo.product_price (firing trg_product_price_Audit), while any row with
-- NewPrice < CostPrice is rejected and logged in dbo.rejected_price_attempts.
-- ============================================================================
CREATE OR ALTER VIEW dbo.vw_product_price_manager
AS
SELECT
    ProductID,
    SKU,
    ProductName,
    CostPrice,
    SellingPrice
FROM dbo.product_price;
GO

CREATE OR ALTER TRIGGER dbo.trg_vw_product_price_ValidateCost
ON dbo.vw_product_price_manager
INSTEAD OF UPDATE
AS
BEGIN
    SET NOCOUNT ON;

    IF NOT EXISTS (SELECT 1 FROM inserted)
        RETURN;

    -- 1. Log any rows where the attempted SellingPrice is below CostPrice
    INSERT INTO dbo.rejected_price_attempts (
        ProductID,
        SKU,
        CurrentCostPrice,
        AttemptedNewPrice,
        RejectionReason,
        AttemptedBy,
        AttemptedAt
    )
    SELECT
        p.ProductID,
        p.SKU,
        p.CostPrice,
        i.SellingPrice,
        CONCAT('BLOCKED: Attempted price (', i.SellingPrice, ') is below CostPrice (', p.CostPrice, ').'),
        ORIGINAL_LOGIN(),
        SYSDATETIME()
    FROM inserted i
    INNER JOIN dbo.product_price p
        ON i.ProductID = p.ProductID
    WHERE i.SellingPrice < p.CostPrice;

    DECLARE @RejectedCount INT = @@ROWCOUNT;

    -- 2. Apply ONLY valid price updates (SellingPrice >= CostPrice) to base table
    --    This automatically fires dbo.trg_product_price_Audit for the valid rows!
    UPDATE p
    SET
        p.SellingPrice  = i.SellingPrice,
        p.LastUpdatedBy = ORIGINAL_LOGIN(),
        p.LastUpdatedAt = SYSDATETIME()
    FROM dbo.product_price p
    INNER JOIN inserted i
        ON p.ProductID = i.ProductID
    WHERE i.SellingPrice >= p.CostPrice
      AND i.SellingPrice <> p.SellingPrice;

    -- 3. Surface a clear warning/error if any below-cost rows were blocked
    IF @RejectedCount > 0
    BEGIN
        PRINT CONCAT('WARNING: ', @RejectedCount, ' price update(s) rejected for falling below CostPrice and logged to dbo.rejected_price_attempts.');
    END
END;
GO

PRINT 'Triggers and tables created successfully.';
GO