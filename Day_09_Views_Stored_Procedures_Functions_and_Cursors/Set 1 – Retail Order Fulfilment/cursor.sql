SET NOCOUNT ON;
GO

-- ============================================================================
-- PART A: CURSOR-BASED PROCEDURE (ROW-BY-ROW ITERATION)
-- ============================================================================
CREATE OR ALTER PROCEDURE dbo.usp_FlagOverdueOrders_Cursor
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @OrderID    INT;
    DECLARE @CustomerID INT;
    DECLARE @OrderDate  DATETIME2;
    DECLARE @DaysOpen   INT;
    DECLARE @RowsAdded  INT = 0;

    -- Use LOCAL FAST_FORWARD for the lightest read-only forward cursor overhead
    DECLARE cur_OverdueOrders CURSOR LOCAL FAST_FORWARD FOR
        SELECT
            o.OrderID,
            o.CustomerID,
            o.OrderDate
        FROM dbo.Orders o
        WHERE o.OrderStatus = 'PENDING'
          AND o.OrderDate < DATEADD(DAY, -3, SYSDATETIME())
          AND NOT EXISTS (
              SELECT 1
              FROM dbo.OrderFollowUps f
              WHERE f.OrderID = o.OrderID
          );

    OPEN cur_OverdueOrders;

    FETCH NEXT FROM cur_OverdueOrders INTO @OrderID, @CustomerID, @OrderDate;

    WHILE @@FETCH_STATUS = 0
    BEGIN
        SET @DaysOpen = DATEDIFF(DAY, @OrderDate, SYSDATETIME());

        INSERT INTO dbo.OrderFollowUps (OrderID, FollowUpNote)
        VALUES (
            @OrderID,
            CONCAT('[CURSOR] Escalation: Order #', @OrderID, ' for Customer ', @CustomerID,
                   ' has been PENDING for ', @DaysOpen, ' days.')
        );

        SET @RowsAdded += 1;

        FETCH NEXT FROM cur_OverdueOrders INTO @OrderID, @CustomerID, @OrderDate;
    END

    CLOSE cur_OverdueOrders;
    DEALLOCATE cur_OverdueOrders;

    PRINT CONCAT('Cursor Execution Complete: ', @RowsAdded, ' follow-up rows inserted.');
END;
GO

-- Run Cursor Procedure & Verify Output
DELETE FROM dbo.OrderFollowUps;
EXEC dbo.usp_FlagOverdueOrders_Cursor;
SELECT * FROM dbo.OrderFollowUps;
GO

-- ============================================================================
-- PART B: SET-BASED REWRITE (SINGLE DECLARATIVE STATEMENT)
-- ============================================================================
CREATE OR ALTER PROCEDURE dbo.usp_FlagOverdueOrders_SetBased
AS
BEGIN
    SET NOCOUNT ON;

    INSERT INTO dbo.OrderFollowUps (OrderID, FollowUpNote)
    SELECT
        o.OrderID,
        CONCAT('[SET-BASED] Escalation: Order #', o.OrderID, ' for Customer ', o.CustomerID,
               ' has been PENDING for ', DATEDIFF(DAY, o.OrderDate, SYSDATETIME()), ' days.')
    FROM dbo.Orders o
    WHERE o.OrderStatus = 'PENDING'
      AND o.OrderDate < DATEADD(DAY, -3, SYSDATETIME())
      AND NOT EXISTS (
          SELECT 1
          FROM dbo.OrderFollowUps f
          WHERE f.OrderID = o.OrderID
      );

    PRINT CONCAT('Set-Based Execution Complete: ', @@ROWCOUNT, ' follow-up rows inserted.');
END;
GO

-- Reset and Run Set-Based Rewrite to Prove Identical Outcome
DELETE FROM dbo.OrderFollowUps;
EXEC dbo.usp_FlagOverdueOrders_SetBased;
SELECT * FROM dbo.OrderFollowUps;
GO