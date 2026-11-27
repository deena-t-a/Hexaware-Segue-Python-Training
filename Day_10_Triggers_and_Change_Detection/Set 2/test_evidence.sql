SET NOCOUNT ON;
GO

-- ============================================================================
-- PART A: AUDIT TRIGGER VERIFICATION (INSERT, UPDATE, DELETE)
-- ============================================================================
PRINT '=== PART A: TESTING AFTER INSERT / UPDATE / DELETE AUDIT TRIGGER ===';

-- 1. Multi-row INSERT (2 rows)
INSERT INTO dbo.account_transaction (AccountID, TxnType, Amount, TxnReference)
VALUES
    (1, 'DEPOSIT',    5000.00, 'REF-DEP-001'),
    (2, 'WITHDRAWAL', 1500.00, 'REF-WDR-002');

-- 2. Single-row UPDATE
UPDATE dbo.account_transaction
SET Amount = 5500.00, TxnReference = 'REF-DEP-001-REV'
WHERE TxnReference = 'REF-DEP-001';

-- 3. Single-row DELETE
DELETE FROM dbo.account_transaction
WHERE TxnReference = 'REF-WDR-002';

SELECT * FROM dbo.transaction_audit ORDER BY AuditID;
GO

-- ============================================================================
-- PART B (TASK 3): BATCH UPDATE OF 5 ACCOUNTS (1 VIOLATES NEGATIVE SAVINGS RULE)
-- ============================================================================
PRINT '=== PART B (TASK 3): BATCH UPDATE OF 5 ACCOUNTS WITH 1 RULE VIOLATION ===';
PRINT 'Balances BEFORE Batch Update:';
SELECT AccountID, AccountNumber, AccountType, Balance FROM dbo.accounts ORDER BY AccountID;

BEGIN TRY
    -- Single batch updating all 5 accounts simultaneously:
    --   Account 1 (SAVINGS, 15000) -> 15000 - 2000 = 13000.00 (Valid)
    --   Account 2 (SAVINGS,  8000) ->  8000 - 2000 =  6000.00 (Valid)
    --   Account 3 (SAVINGS,  2500) ->  2500 - 4000 = -1500.00 (VIOLATION!)
    --   Account 4 (SAVINGS, 12000) -> 12000 - 2000 = 10000.00 (Valid)
    --   Account 5 (CURRENT,  5000) ->  5000 - 7000 = -2000.00 (Valid for CURRENT)
    UPDATE dbo.vw_accounts
    SET Balance = Balance - CASE AccountID
        WHEN 3 THEN 4000.00   -- Causes Account 3 (SAVINGS) to drop to -1500.00
        WHEN 5 THEN 7000.00   -- CURRENT account allowed to go negative
        ELSE 2000.00
    END
    WHERE AccountID IN (1, 2, 3, 4, 5);
END TRY
BEGIN CATCH
    PRINT CONCAT('CAUGHT EXPECTED ERROR | Number: ', ERROR_NUMBER(), ' | Message: ', ERROR_MESSAGE());
END CATCH;

PRINT 'Balances AFTER Failed Batch Update (ALL 5 accounts remain completely unchanged!):';
SELECT AccountID, AccountNumber, AccountType, Balance FROM dbo.accounts ORDER BY AccountID;

-- Now run a valid batch where Account 3 is debited within its balance (2500 - 1000 = 1500)
PRINT '=== PART B2: VALID BATCH UPDATE OF ALL 5 ACCOUNTS ===';
UPDATE dbo.vw_accounts
SET Balance = Balance - CASE AccountID
    WHEN 3 THEN 1000.00   -- 2500 - 1000 = 1500.00 (>= 0, Valid!)
    WHEN 5 THEN 7000.00   -- CURRENT account -> -2000.00 (Allowed)
    ELSE 2000.00
END
WHERE AccountID IN (1, 2, 3, 4, 5);

SELECT AccountID, AccountNumber, AccountType, Balance, UpdatedAt FROM dbo.accounts ORDER BY AccountID;
GO

-- ============================================================================
-- PART C (TASK 4): RECURSIVE / NESTED TRIGGER LOOP & PREVENTION DEMO
-- ============================================================================
PRINT '=== PART C (TASK 4): RECURSIVE TRIGGER LOOP PREVENTION WITH TRIGGER_NESTLEVEL() ===';
GO

CREATE OR ALTER TRIGGER dbo.trg_accounts_RecursiveTimestamp
ON dbo.accounts
AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;

    -- WITHOUT THIS GUARD (and with RECURSIVE_TRIGGERS ON), updating dbo.accounts
    -- inside an AFTER UPDATE trigger on dbo.accounts would loop until hitting
    -- SQL Server's 32-level nesting limit (Msg 217)!
    IF TRIGGER_NESTLEVEL(OBJECT_ID('dbo.trg_accounts_RecursiveTimestamp')) > 1
    BEGIN
        PRINT 'Loop Guard Activated: TRIGGER_NESTLEVEL > 1, exiting trigger safely.';
        RETURN;
    END

    UPDATE a
    SET a.UpdatedAt = SYSDATETIME()
    FROM dbo.accounts a
    INNER JOIN inserted i
        ON a.AccountID = i.AccountID;

    PRINT 'Timestamp updated once; recursion safely prevented.';
END;
GO

UPDATE dbo.accounts SET Balance = Balance + 100.00 WHERE AccountID = 1;
DROP TRIGGER IF EXISTS dbo.trg_accounts_RecursiveTimestamp;
GO