SET NOCOUNT ON;
GO

-- ============================================================================
-- TASK 3A: SCALAR FUNCTION – dbo.fn_PremiumWithNoClaimDiscount
-- Applies 3% base indexation and 5% No-Claim Discount per claim-free year
-- ============================================================================
CREATE OR ALTER FUNCTION dbo.fn_PremiumWithNoClaimDiscount
(
    @BasePremium  DECIMAL(12, 2),
    @NoClaimYears INT
)
RETURNS DECIMAL(12, 2)
AS
BEGIN
    DECLARE @InflationFactor DECIMAL(6, 4) = 1.0300; -- +3% annual base adjustment
    DECLARE @DiscountRate    DECIMAL(6, 4);
    DECLARE @FinalPremium    DECIMAL(12, 2);

    -- 5% discount per claim-free year, capped at 25% (0.25)
    SET @DiscountRate = CASE
        WHEN @NoClaimYears <= 0 THEN 0.00
        WHEN @NoClaimYears >= 5 THEN 0.25
        ELSE @NoClaimYears * 0.05
    END;

    SET @FinalPremium = CAST(
        (@BasePremium * @InflationFactor) * (1.00 - @DiscountRate)
        AS DECIMAL(12, 2)
    );

    RETURN @FinalPremium;
END;
GO

-- ============================================================================
-- TASK 3B: INLINE TABLE-VALUED FUNCTION – dbo.fn_GetAgentRenewalQuotes
-- Returns renewal quotes for all ACTIVE policies managed by a specific agent.
-- ============================================================================
CREATE OR ALTER FUNCTION dbo.fn_GetAgentRenewalQuotes
(
    @AgentID INT
)
RETURNS TABLE
AS
RETURN
(
    SELECT
        a.AgentID,
        a.AgentName,
        p.PolicyID,
        p.PolicyNumber,
        p.PolicyType,
        c.FullName AS CustomerName,
        c.Email    AS CustomerEmail,
        p.NextDueDate AS CurrentDueDate,
        p.BasePremium AS CurrentPremium,
        p.NoClaimYears,
        dbo.fn_PremiumWithNoClaimDiscount(p.BasePremium, p.NoClaimYears) AS QuotedRenewalPremium,
        (dbo.fn_PremiumWithNoClaimDiscount(p.BasePremium, p.NoClaimYears) - p.BasePremium) AS NetPremiumChange
    FROM dbo.Policies p
    INNER JOIN dbo.Customers c
        ON p.CustomerID = c.CustomerID
    INNER JOIN dbo.Agents a
        ON p.AgentID = a.AgentID
    WHERE p.AgentID = @AgentID
      AND p.PolicyStatus = 'ACTIVE'
);
GO

PRINT '=== TASK 3: RENEWAL QUOTES FOR AGENT 501 ===';
SELECT * FROM dbo.fn_GetAgentRenewalQuotes(501) ORDER BY CurrentDueDate;
GO

-- ============================================================================
-- TASK 2: STORED PROCEDURE – dbo.usp_RenewPolicy
-- ============================================================================
CREATE OR ALTER PROCEDURE dbo.usp_RenewPolicy
    @PolicyID INT
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    DECLARE @PolicyNumber  VARCHAR(20);
    DECLARE @CurrentStatus VARCHAR(20);
    DECLARE @OldPremium    DECIMAL(12, 2);
    DECLARE @NewPremium    DECIMAL(12, 2);
    DECLARE @NoClaimYears  INT;
    DECLARE @OldDueDate    DATE;
    DECLARE @NewDueDate    DATE;

    BEGIN TRY
        BEGIN TRANSACTION;

        -- 1. Lock policy row (UPDLOCK, HOLDLOCK) to prevent concurrent renewal races
        SELECT
            @PolicyNumber  = PolicyNumber,
            @CurrentStatus = PolicyStatus,
            @OldPremium    = BasePremium,
            @NoClaimYears  = NoClaimYears,
            @OldDueDate    = NextDueDate
        FROM dbo.Policies WITH (UPDLOCK, HOLDLOCK)
        WHERE PolicyID = @PolicyID;

        IF @PolicyNumber IS NULL
            THROW 54001, 'PolicyID does not exist.', 1;

        -- Validation 1: Policy must be ACTIVE
        IF @CurrentStatus <> 'ACTIVE'
            THROW 54002, 'Renewal rejected: Policy status is not ACTIVE.', 1;

        -- Validation 2: Policy must have NO PENDING claims
        IF EXISTS (
            SELECT 1
            FROM dbo.Claims WITH (HOLDLOCK)
            WHERE PolicyID = @PolicyID
              AND ClaimStatus = 'PENDING'
        )
            THROW 54003, 'Renewal blocked: Policy has an unresolved PENDING claim under review.', 1;

        -- 2. Recalculate renewal premium using the deterministic scalar function
        --    (Increment NoClaimYears by 1 upon clean renewal)
        SET @NewPremium = dbo.fn_PremiumWithNoClaimDiscount(@OldPremium, @NoClaimYears + 1);
        SET @NewDueDate = DATEADD(YEAR, 1, @OldDueDate);

        -- 3. Update Policy record
        UPDATE dbo.Policies
        SET
            BasePremium     = @NewPremium,
            NoClaimYears    = @NoClaimYears + 1,
            NextDueDate     = @NewDueDate,
            LastRenewedDate = CAST(SYSDATETIME() AS DATE)
        WHERE PolicyID = @PolicyID;

        -- 4. Insert Audit Log entry
        INSERT INTO dbo.PolicyAuditLog (
            PolicyID, ActionType, OldPremium, NewPremium, OldStatus, NewStatus, AuditNote
        )
        VALUES (
            @PolicyID,
            'POLICY_RENEWED',
            @OldPremium,
            @NewPremium,
            @CurrentStatus,
            'ACTIVE',
            CONCAT('Policy ', @PolicyNumber, ' renewed until ', CONVERT(VARCHAR(10), @NewDueDate, 23),
                   ' with ', (@NoClaimYears + 1), ' no-claim years.')
        );

        COMMIT TRANSACTION;
        PRINT CONCAT('SUCCESS: Policy ', @PolicyNumber, ' renewed. New Premium = ', @NewPremium);
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0
            ROLLBACK TRANSACTION;

        PRINT CONCAT('RENEWAL FAILED & ROLLED BACK | Error ', ERROR_NUMBER(), ': ', ERROR_MESSAGE());
        THROW;
    END CATCH
END;
GO

-- Test Task 2A: Valid renewal on Policy 7001 (ACTIVE, no pending claims)
PRINT '=== TASK 2A: VALID RENEWAL ON POLICY 7001 ===';
EXEC dbo.usp_RenewPolicy @PolicyID = 7001;
SELECT PolicyID, PolicyNumber, BasePremium, NoClaimYears, NextDueDate, LastRenewedDate
FROM dbo.Policies WHERE PolicyID = 7001;
SELECT * FROM dbo.PolicyAuditLog;
GO

-- Test Task 2B: Blocked renewal on Policy 7002 (has PENDING claim 9001 -> rolls back)
PRINT '=== TASK 2B: BLOCKED RENEWAL ON POLICY 7002 (PENDING CLAIM) ===';
BEGIN TRY
    EXEC dbo.usp_RenewPolicy @PolicyID = 7002;
END TRY
BEGIN CATCH
    PRINT 'Verified: Policy 7002 renewal rejected and rolled back cleanly.';
END CATCH;
GO