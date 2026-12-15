-- ============================================================================
-- Day 17 - Set 2: Bank Transfer Service with Concurrency (SQL Server 2025 T-SQL)
-- ============================================================================

IF OBJECT_ID('dbo.usp_TransferFunds', 'P') IS NOT NULL
    DROP PROCEDURE dbo.usp_TransferFunds;
GO

IF OBJECT_ID('dbo.TransferLedger', 'U') IS NOT NULL
    DROP TABLE dbo.TransferLedger;
GO

IF OBJECT_ID('dbo.BankAccounts', 'U') IS NOT NULL
    DROP TABLE dbo.BankAccounts;
GO

CREATE TABLE dbo.BankAccounts (
    AccountId     INT            IDENTITY(1,1) PRIMARY KEY,
    AccountNumber NVARCHAR(24)   NOT NULL UNIQUE,
    HolderName    NVARCHAR(120)  NOT NULL,
    Balance       DECIMAL(14,2)  NOT NULL CHECK (Balance >= 0)
);
GO

CREATE TABLE dbo.TransferLedger (
    TransferId    INT            IDENTITY(1,1) PRIMARY KEY,
    FromAccountId INT            NOT NULL FOREIGN KEY REFERENCES dbo.BankAccounts(AccountId),
    ToAccountId   INT            NOT NULL FOREIGN KEY REFERENCES dbo.BankAccounts(AccountId),
    Amount        DECIMAL(14,2)  NOT NULL CHECK (Amount > 0),
    Status        NVARCHAR(24)   NOT NULL,
    CreatedAtUtc  DATETIME2      NOT NULL DEFAULT SYSUTCDATETIME()
);
GO

INSERT INTO dbo.BankAccounts (AccountNumber, HolderName, Balance)
VALUES
    ('ACC-1001', 'Alice Treasury', 5000.00),
    ('ACC-1002', 'Bob Operations', 2000.00),
    ('ACC-1003', 'Carol Escrow',    300.00);
GO

-- Stored procedure with OUTPUT status parameter and deadlock-safe ordering
CREATE PROCEDURE dbo.usp_TransferFunds
    @FromAccountId INT,
    @ToAccountId   INT,
    @Amount        DECIMAL(14,2),
    @StatusMessage NVARCHAR(200) OUTPUT
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    IF @FromAccountId = @ToAccountId
    BEGIN
        SET @StatusMessage = 'FAILED: Source and destination accounts must differ.';
        RETURN;
    END

    IF @Amount <= 0
    BEGIN
        SET @StatusMessage = 'FAILED: Transfer amount must be positive.';
        RETURN;
    END

    BEGIN TRY
        BEGIN TRANSACTION;

        -- Lock accounts in deterministic AccountId order to prevent deadlocks
        DECLARE @FirstId  INT = CASE WHEN @FromAccountId < @ToAccountId THEN @FromAccountId ELSE @ToAccountId END;
        DECLARE @SecondId INT = CASE WHEN @FromAccountId < @ToAccountId THEN @ToAccountId ELSE @FromAccountId END;

        PERFORM_LOCK:
        SELECT AccountId
        FROM dbo.BankAccounts WITH (UPDLOCK, HOLDLOCK)
        WHERE AccountId IN (@FirstId, @SecondId);

        DECLARE @SourceBalance DECIMAL(14,2);
        SELECT @SourceBalance = Balance
        FROM dbo.BankAccounts
        WHERE AccountId = @FromAccountId;

        IF @SourceBalance IS NULL OR NOT EXISTS (SELECT 1 FROM dbo.BankAccounts WHERE AccountId = @ToAccountId)
        BEGIN
            ROLLBACK TRANSACTION;
            SET @StatusMessage = 'FAILED: One or both accounts do not exist.';
            RETURN;
        END

        IF @SourceBalance < @Amount
        BEGIN
            ROLLBACK TRANSACTION;
            SET @StatusMessage = 'FAILED: Insufficient funds. Transaction rolled back.';
            RETURN;
        END

        UPDATE dbo.BankAccounts
        SET Balance = Balance - @Amount
        WHERE AccountId = @FromAccountId;

        UPDATE dbo.BankAccounts
        SET Balance = Balance + @Amount
        WHERE AccountId = @ToAccountId;

        INSERT INTO dbo.TransferLedger (FromAccountId, ToAccountId, Amount, Status)
        VALUES (@FromAccountId, @ToAccountId, @Amount, 'COMPLETED');

        COMMIT TRANSACTION;
        SET @StatusMessage = 'SUCCESS: Transfer committed.';
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0
            ROLLBACK TRANSACTION;
        SET @StatusMessage = CONCAT('ERROR: ', ERROR_MESSAGE());
        THROW;
    END CATCH
END;
GO
