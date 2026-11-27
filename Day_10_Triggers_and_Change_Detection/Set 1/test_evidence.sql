SET NOCOUNT ON;
GO

PRINT '====================================================================';
PRINT 'BASELINE STATE BEFORE TESTS';
PRINT '====================================================================';
SELECT ProductID, SKU, ProductName, CostPrice, SellingPrice FROM dbo.product_price ORDER BY ProductID;
GO

-- ============================================================================
-- TEST 1: SINGLE-ROW VALID PRICE UPDATE
-- Product 101 (Cost: 2200.00): 3499.00 -> 3299.00 (Valid)
-- ============================================================================
PRINT '====================================================================';
PRINT 'TEST 1: SINGLE-ROW VALID PRICE UPDATE (ProductID = 101)';
PRINT '====================================================================';

UPDATE dbo.vw_product_price_manager
SET SellingPrice = 3299.00
WHERE ProductID = 101;

SELECT * FROM dbo.price_audit;
GO

-- ============================================================================
-- TEST 2: SINGLE-ROW INVALID PRICE UPDATE (BELOW COST -> BLOCKED & LOGGED)
-- Product 102 (Cost: 1100.00): Attempt to set SellingPrice = 950.00 (< 1100.00)
-- ============================================================================
PRINT '====================================================================';
PRINT 'TEST 2: SINGLE-ROW BELOW-COST ATTEMPT (ProductID = 102 -> 950.00)';
PRINT '====================================================================';

UPDATE dbo.vw_product_price_manager
SET SellingPrice = 950.00
WHERE ProductID = 102;

-- Verify Product 102 price stayed 1899.00 and rejection was logged
SELECT ProductID, SKU, CostPrice, SellingPrice FROM dbo.product_price WHERE ProductID = 102;
SELECT * FROM dbo.rejected_price_attempts;
GO

-- ============================================================================
-- TEST 3: MULTI-ROW MIXED BATCH UPDATE (3 ROWS IN ONE STATEMENT)
--   - Product 103 (Cost 14500.00): 21999.00 -> 20499.00 (VALID -> Audited)
--   - Product 104 (Cost  1600.00):  2799.00 ->  1400.00 (BELOW COST -> Rejected & Logged)
--   - Product 105 (Cost  1800.00):  2999.00 ->  2699.00 (VALID -> Audited)
-- ============================================================================
PRINT '====================================================================';
PRINT 'TEST 3: MULTI-ROW MIXED BATCH UPDATE (Products 103, 104, 105)';
PRINT '====================================================================';

UPDATE dbo.vw_product_price_manager
SET SellingPrice = CASE ProductID
    WHEN 103 THEN 20499.00  -- Valid discount above cost (14,500)
    WHEN 104 THEN 1400.00   -- Invalid: below cost (1,600)
    WHEN 105 THEN 2699.00   -- Valid discount above cost (1,800)
END
WHERE ProductID IN (103, 104, 105);
GO

-- ============================================================================
-- FINAL EVIDENCE OUTPUT TABLES
-- ============================================================================
PRINT '====================================================================';
PRINT 'FINAL EVIDENCE 1: dbo.product_price (101, 103, 105 updated; 102, 104 protected)';
PRINT '====================================================================';
SELECT ProductID, SKU, ProductName, CostPrice, SellingPrice, LastUpdatedBy, LastUpdatedAt
FROM dbo.product_price
ORDER BY ProductID;

PRINT '====================================================================';
PRINT 'FINAL EVIDENCE 2: dbo.price_audit (3 valid price changes recorded)';
PRINT '====================================================================';
SELECT AuditID, ProductID, SKU, OldPrice, NewPrice, PriceDelta, ChangedBy, ChangedAt
FROM dbo.price_audit
ORDER BY AuditID;

PRINT '====================================================================';
PRINT 'FINAL EVIDENCE 3: dbo.rejected_price_attempts (2 below-cost attempts logged)';
PRINT '====================================================================';
SELECT RejectionID, ProductID, SKU, CurrentCostPrice, AttemptedNewPrice, RejectionReason, AttemptedBy, AttemptedAt
FROM dbo.rejected_price_attempts
ORDER BY RejectionID;
GO