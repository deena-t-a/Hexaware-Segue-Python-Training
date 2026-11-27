SET NOCOUNT ON;
GO

DROP TRIGGER IF EXISTS dbo.trg_vw_accounts_PreventNegativeSavings;
DROP TRIGGER IF EXISTS dbo.trg_account_transaction_Audit;
DROP VIEW    IF EXISTS dbo.vw_accounts;

DROP TABLE IF EXISTS dbo.transaction_audit;
DROP TABLE IF EXISTS dbo.account_transaction;
DROP TABLE IF EXISTS dbo.accounts;
GO

CREATE TABLE dbo.accounts (
    AccountID     INT PRIMARY KEY,
    AccountNumber VARCHAR(20)    NOT NULL UNIQUE,
    HolderName    VARCHAR(100)   NOT NULL,
    AccountType   VARCHAR(20)    NOT NULL CHECK (AccountType IN ('SAVINGS', 'CURRENT', 'OVERDRAFT')),
    Balance       DECIMAL(14, 2) NOT NULL,
    UpdatedAt     DATETIME2      NOT NULL DEFAULT SYSDATETIME()
);

CREATE TABLE dbo.account_transaction (
    TxnID         INT IDENTITY(1001, 1) PRIMARY KEY,
    AccountID     INT            NOT NULL FOREIGN KEY REFERENCES dbo.accounts(AccountID),
    TxnType       VARCHAR(15)    NOT NULL CHECK (TxnType IN ('DEPOSIT', 'WITHDRAWAL', 'TRANSFER')),
    Amount        DECIMAL(14, 2) NOT NULL,
    TxnReference  VARCHAR(50)    NOT NULL,
    CreatedAt     DATETIME2      NOT NULL DEFAULT SYSDATETIME()
);

-- Immutable Audit Table (Append-only history of every INSERT/UPDATE/DELETE)
CREATE TABLE dbo.transaction_audit (
    AuditID       INT IDENTITY(1, 1) PRIMARY KEY,
    TxnID         INT            NOT NULL,
    AccountID     INT            NOT NULL,
    ActionType    VARCHAR(10)    NOT NULL CHECK (ActionType IN ('INSERT', 'UPDATE', 'DELETE')),
    OldTxnType    VARCHAR(15)    NULL,
    NewTxnType    VARCHAR(15)    NULL,
    OldAmount     DECIMAL(14, 2) NULL,
    NewAmount     DECIMAL(14, 2) NULL,
    OldReference  VARCHAR(50)    NULL,
    NewReference  VARCHAR(50)    NULL,
    ChangedBy     SYSNAME        NOT NULL DEFAULT ORIGINAL_LOGIN(),
    ChangedAt     DATETIME2      NOT NULL DEFAULT SYSDATETIME()
);
GO

INSERT INTO dbo.accounts (AccountID, AccountNumber, HolderName, AccountType, Balance)
VALUES
    (1, 'SB-1001', 'Aarav Krishnan',  'SAVINGS',   15000.00),
    (2, 'SB-1002', 'Meera Menon',     'SAVINGS',    8000.00),
    (3, 'SB-1003', 'Rohan Deshmukh',  'SAVINGS',    2500.00), -- Will violate < 0 rule in Task 3 batch
    (4, 'SB-1004', 'Divya Nair',      'SAVINGS',   12000.00),
    (5, 'CA-2001', 'Apex Traders',    'CURRENT',    5000.00); -- Non-savings account (overdraft allowed)
GO

-- ============================================================================
-- TASK 1: AFTER INSERT, UPDATE, DELETE TRIGGER ON dbo.account_transaction
-- Set-based & multi-row safe across all three DML operations.
-- ============================================================================
CREATE OR ALTER TRIGGER dbo.trg_account_transaction_Audit
ON dbo.account_transaction
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @HasInserted BIT = CASE WHEN EXISTS (SELECT 1 FROM inserted) THEN 1 ELSE 0 END;
    DECLARE @HasDeleted  BIT = CASE WHEN EXISTS (SELECT 1 FROM deleted)  THEN 1 ELSE 0 END;

    -- Exit if 0 rows were affected
    IF @HasInserted = 0 AND @HasDeleted = 0
        RETURN;

    -- Case A: INSERT (rows in inserted only)
    IF @HasInserted = 1 AND @HasDeleted = 0
    BEGIN
        INSERT INTO dbo.transaction_audit (
            TxnID, AccountID, ActionType, NewTxnType, NewAmount, NewReference, ChangedBy, ChangedAt
        )
        SELECT
            i.TxnID,
            i.AccountID,
            'INSERT',
            i.TxnType,
            i.Amount,
            i.TxnReference,
            ORIGINAL_LOGIN(),
            SYSDATETIME()
        FROM inserted i;
    END

    -- Case B: DELETE (rows in deleted only)
    ELSE IF @HasInserted = 0 AND @HasDeleted = 1
    BEGIN
        INSERT INTO dbo.transaction_audit (
            TxnID, AccountID, ActionType, OldTxnType, OldAmount, OldReference, ChangedBy, ChangedAt
        )
        SELECT
            d.TxnID,
            d.AccountID,
            'DELETE',
            d.TxnType,
            d.Amount,
            d.TxnReference,
            ORIGINAL_LOGIN(),
            SYSDATETIME()
        FROM deleted d;
    END

    -- Case C: UPDATE (rows in both inserted and deleted)
    ELSE
    BEGIN
        INSERT INTO dbo.transaction_audit (
            TxnID, AccountID, ActionType,
            OldTxnType, NewTxnType,
            OldAmount, NewAmount,
            OldReference, NewReference,
            ChangedBy, ChangedAt
        )
        SELECT
            i.TxnID,
            i.AccountID,
            'UPDATE',
            d.TxnType,
            i.TxnType,
            d.Amount,
            i.Amount,
            d.TxnReference,
            i.TxnReference,
            ORIGINAL_LOGIN(),
            SYSDATETIME()
        FROM inserted i
        INNER JOIN deleted d
            ON i.TxnID = d.TxnID;
    END
END;
GO

-- ============================================================================
-- TASK 2: VIEW & INSTEAD OF UPDATE TRIGGER BLOCKING NEGATIVE SAVINGS BALANCE
-- ============================================================================
CREATE OR ALTER VIEW dbo.vw_accounts
AS
SELECT
    AccountID,
    AccountNumber,
    HolderName,
    AccountType,
    Balance,
    UpdatedAt
FROM dbo.accounts;
GO

CREATE OR ALTER TRIGGER dbo.trg_vw_accounts_PreventNegativeSavings
ON dbo.vw_accounts
INSTEAD OF UPDATE
AS
BEGIN
    SET NOCOUNT ON;

    IF NOT EXISTS (SELECT 1 FROM inserted)
        RETURN;

    -- Guard against recursive self-invocation
    IF TRIGGER_NESTLEVEL() > 1
        RETURN;

    -- Check whether ANY row in the batch sets a SAVINGS account's Balance < 0
    IF EXISTS (
        SELECT 1
        FROM inserted i
        INNER JOIN dbo.accounts a
            ON i.AccountID = a.AccountID
        WHERE COALESCE(i.AccountType, a.AccountType) = 'SAVINGS'
          AND i.Balance < 0.00
    )
    BEGIN
        -- Raise an explicit error with THROW and abort the entire batch
        THROW 56001, 'BALANCE GUARD VIOLATION: Savings account balance cannot be negative. Entire batch rejected.', 1;
    END

    -- All rows valid: apply the update to the underlying dbo.accounts table
    UPDATE a
    SET
        a.HolderName  = i.HolderName,
        a.AccountType = i.AccountType,
        a.Balance     = i.Balance,
        a.UpdatedAt   = SYSDATETIME()
    FROM dbo.accounts a
    INNER JOIN inserted i
        ON a.AccountID = i.AccountID;
END;
GO

PRINT 'Triggers and views created successfully.';
GO