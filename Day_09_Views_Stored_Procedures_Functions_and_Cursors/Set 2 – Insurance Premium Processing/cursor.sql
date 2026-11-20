SET NOCOUNT ON;
GO

-- ============================================================================
-- PART A: CURSOR-BASED PROCEDURE (ROW-BY-ROW ITERATION)
-- ============================================================================
CREATE OR ALTER PROCEDURE dbo.usp_MarkLapsedPolicies_Cursor
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @PolicyID     INT;
    DECLARE @PolicyNumber VARCHAR(20);
    DECLARE @DueDate      DATE;
    DECLARE @BasePremium  DECIMAL(12, 2);
    DECLARE @LapsedCount  INT = 0;

    DECLARE cur_LapsedPolicies CURSOR LOCAL FAST_FORWARD FOR
        SELECT
            PolicyID,
            PolicyNumber,
            NextDueDate,
            BasePremium
        FROM dbo.Policies
        WHERE PolicyStatus = 'ACTIVE'
          AND NextDueDate < CAST(SYSDATETIME() AS DATE);

    OPEN cur_LapsedPolicies;

    FETCH NEXT FROM cur_LapsedPolicies
    INTO @PolicyID, @PolicyNumber, @DueDate, @BasePremium;

    WHILE @@FETCH_STATUS = 0
    BEGIN
        BEGIN TRANSACTION;

        UPDATE dbo.Policies
        SET PolicyStatus = 'LAPSED'
        WHERE PolicyID = @PolicyID;

        INSERT INTO dbo.PolicyAuditLog (
            PolicyID, ActionType, OldPremium, NewPremium, OldStatus, NewStatus, AuditNote
        )
        VALUES (
            @PolicyID,
            'MARKED_LAPSED_CURSOR',
            @BasePremium,
            @BasePremium,
            'ACTIVE',
            'LAPSED',
            CONCAT('[CURSOR] Policy ', @PolicyNumber, ' lapsed; due date ',
                   CONVERT(VARCHAR(10), @DueDate, 23), ' passed without payment.')
        );

        COMMIT TRANSACTION;

        SET @LapsedCount += 1;

        FETCH NEXT FROM cur_LapsedPolicies
        INTO @PolicyID, @PolicyNumber, @DueDate, @BasePremium;
    END

    CLOSE cur_LapsedPolicies;
    DEALLOCATE cur_LapsedPolicies;

    PRINT CONCAT('Cursor Complete: ', @LapsedCount, ' policies marked as LAPSED.');
END;
GO

-- Execute Cursor Procedure & Inspect Results
EXEC dbo.usp_MarkLapsedPolicies_Cursor;
SELECT PolicyID, PolicyNumber, PolicyStatus, NextDueDate FROM dbo.Policies WHERE PolicyID IN (7004, 7005);
SELECT * FROM dbo.PolicyAuditLog WHERE ActionType = 'MARKED_LAPSED_CURSOR';
GO

-- ============================================================================
-- PART B: SET-BASED REWRITE (SINGLE ATOMIC UPDATE + OUTPUT INTO AUDIT LOG)
-- ============================================================================
-- Reset policies 7004 & 7005 back to ACTIVE to demonstrate the set-based rewrite
UPDATE dbo.Policies
SET PolicyStatus = 'ACTIVE'
WHERE PolicyID IN (7004, 7005);
GO

CREATE OR ALTER PROCEDURE dbo.usp_MarkLapsedPolicies_SetBased
AS
BEGIN
    SET NOCOUNT ON;

    BEGIN TRANSACTION;

    UPDATE dbo.Policies
    SET PolicyStatus = 'LAPSED'
    OUTPUT
        inserted.PolicyID,
        'MARKED_LAPSED_SETBASED',
        deleted.BasePremium,
        inserted.BasePremium,
        deleted.PolicyStatus,
        inserted.PolicyStatus,
        CONCAT('[SET-BASED] Policy ', inserted.PolicyNumber, ' lapsed; due date ',
               CONVERT(VARCHAR(10), inserted.NextDueDate, 23), ' passed without payment.')
    INTO dbo.PolicyAuditLog (
        PolicyID, ActionType, OldPremium, NewPremium, OldStatus, NewStatus, AuditNote
    )
    WHERE PolicyStatus = 'ACTIVE'
      AND NextDueDate < CAST(SYSDATETIME() AS DATE);

    DECLARE @Affected INT = @@ROWCOUNT;

    COMMIT TRANSACTION;

    PRINT CONCAT('Set-Based Complete: ', @Affected, ' policies marked as LAPSED in one atomic sweep.');
END;
GO

EXEC dbo.usp_MarkLapsedPolicies_SetBased;
SELECT PolicyID, PolicyNumber, PolicyStatus, NextDueDate FROM dbo.Policies WHERE PolicyID IN (7004, 7005);
SELECT * FROM dbo.PolicyAuditLog WHERE ActionType = 'MARKED_LAPSED_SETBASED';
GO