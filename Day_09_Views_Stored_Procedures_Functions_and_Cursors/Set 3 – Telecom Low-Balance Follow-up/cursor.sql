SET NOCOUNT ON;
GO

DELETE FROM dbo.LowBalanceNotifications;
DELETE FROM dbo.Subscribers WHERE SubscriberID >= 2000;
GO

;WITH Tally AS (
    SELECT TOP (5000)
        ROW_NUMBER() OVER (ORDER BY (SELECT NULL)) AS n
    FROM sys.all_objects a
    CROSS JOIN sys.all_objects b
)
INSERT INTO dbo.Subscribers (SubscriberID, MSISDN, FullName, PlanType, CurrentBalance, ValidityEndDate, AccountStatus)
SELECT
    2000 + n,
    CONCAT('99000', RIGHT(CONCAT('00000', n), 5)),
    CONCAT('Prepaid User ', n),
    'PREPAID',
    CAST((n % 100) + 0.50 AS DECIMAL(10, 2)), -- Half of rows have balance < 50.00!
    DATEADD(DAY, (n % 30), CAST(SYSDATETIME() AS DATE)),
    'ACTIVE'
FROM Tally;
GO

-- ============================================================================
-- PART A: CURSOR-BASED PROCEDURE (ROW-BY-ROW ITERATION)
-- ============================================================================
CREATE OR ALTER PROCEDURE dbo.usp_NotifyLowBalance_Cursor
    @Threshold DECIMAL(10, 2) = 50.00,
    @ElapsedMicroseconds BIGINT OUTPUT
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @StartTime    DATETIME2(7) = SYSDATETIME();
    DECLARE @SubscriberID INT;
    DECLARE @MSISDN       VARCHAR(15);
    DECLARE @Balance      DECIMAL(10, 2);
    DECLARE @InsertedRows INT = 0;

    DECLARE cur_LowBalance CURSOR LOCAL FAST_FORWARD FOR
        SELECT
            SubscriberID,
            MSISDN,
            CurrentBalance
        FROM dbo.Subscribers
        WHERE PlanType = 'PREPAID'
          AND AccountStatus = 'ACTIVE'
          AND CurrentBalance < @Threshold;

    OPEN cur_LowBalance;

    FETCH NEXT FROM cur_LowBalance INTO @SubscriberID, @MSISDN, @Balance;

    WHILE @@FETCH_STATUS = 0
    BEGIN
        INSERT INTO dbo.LowBalanceNotifications (
            SubscriberID, MSISDN, BalanceAtAlert, AlertMessage
        )
        VALUES (
            @SubscriberID,
            @MSISDN,
            @Balance,
            CONCAT('[CURSOR] Low Balance Alert: Your balance is ', @Balance, ' units (below 50). Recharge soon!')
        );

        SET @InsertedRows += 1;

        FETCH NEXT FROM cur_LowBalance INTO @SubscriberID, @MSISDN, @Balance;
    END

    CLOSE cur_LowBalance;
    DEALLOCATE cur_LowBalance;

    SET @ElapsedMicroseconds = DATEDIFF_BIG(MICROSECOND, @StartTime, SYSDATETIME());
    PRINT CONCAT('Cursor Inserted Rows: ', @InsertedRows,
                 ' | Execution Time: ', @ElapsedMicroseconds, ' us (',
                 CAST(@ElapsedMicroseconds / 1000.0 AS DECIMAL(10, 2)), ' ms)');
END;
GO

-- ============================================================================
-- PART B: SET-BASED PROCEDURE (SINGLE INSERT ... SELECT)
-- ============================================================================
CREATE OR ALTER PROCEDURE dbo.usp_NotifyLowBalance_SetBased
    @Threshold DECIMAL(10, 2) = 50.00,
    @ElapsedMicroseconds BIGINT OUTPUT
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @StartTime DATETIME2(7) = SYSDATETIME();

    INSERT INTO dbo.LowBalanceNotifications (
        SubscriberID, MSISDN, BalanceAtAlert, AlertMessage
    )
    SELECT
        SubscriberID,
        MSISDN,
        CurrentBalance,
        CONCAT('[SET-BASED] Low Balance Alert: Your balance is ', CurrentBalance, ' units (below 50). Recharge soon!')
    FROM dbo.Subscribers
    WHERE PlanType = 'PREPAID'
      AND AccountStatus = 'ACTIVE'
      AND CurrentBalance < @Threshold;

    DECLARE @InsertedRows INT = @@ROWCOUNT;

    SET @ElapsedMicroseconds = DATEDIFF_BIG(MICROSECOND, @StartTime, SYSDATETIME());
    PRINT CONCAT('Set-Based Inserted Rows: ', @InsertedRows,
                 ' | Execution Time: ', @ElapsedMicroseconds, ' us (',
                 CAST(@ElapsedMicroseconds / 1000.0 AS DECIMAL(10, 2)), ' ms)');
END;
GO

-- ============================================================================
-- RUN SIDE-BY-SIDE EXECUTION TIMING COMPARISON
-- ============================================================================
DECLARE @CursorTimeUs   BIGINT;
DECLARE @SetBasedTimeUs BIGINT;

-- 1. Benchmark Cursor
DELETE FROM dbo.LowBalanceNotifications;
EXEC dbo.usp_NotifyLowBalance_Cursor @Threshold = 50.00, @ElapsedMicroseconds = @CursorTimeUs OUTPUT;

-- 2. Benchmark Set-Based Rewrite on the exact same dataset
DELETE FROM dbo.LowBalanceNotifications;
EXEC dbo.usp_NotifyLowBalance_SetBased @Threshold = 50.00, @ElapsedMicroseconds = @SetBasedTimeUs OUTPUT;

-- 3. Summary Comparison Table
SELECT
    'Cursor (Row-by-Row)' AS ExecutionMethod,
    @CursorTimeUs         AS Duration_Microseconds,
    CAST(@CursorTimeUs / 1000.0 AS DECIMAL(10, 2)) AS Duration_Milliseconds
UNION ALL
SELECT
    'Set-Based (INSERT...SELECT)',
    @SetBasedTimeUs,
    CAST(@SetBasedTimeUs / 1000.0 AS DECIMAL(10, 2))
UNION ALL
SELECT
    'Speedup Factor (Cursor / Set-Based)',
    CAST(@CursorTimeUs / NULLIF(@SetBasedTimeUs, 0) AS BIGINT),
    CAST((@CursorTimeUs * 1.0) / NULLIF(@SetBasedTimeUs, 0) AS DECIMAL(10, 2));
GO