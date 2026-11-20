SET NOCOUNT ON;
GO

-- ============================================================================
-- TASK 2: STORED PROCEDURE – dbo.usp_Recharge
-- ============================================================================
CREATE OR ALTER PROCEDURE dbo.usp_Recharge
    @SubscriberID INT,
    @PlanID       INT,
    @Amount       DECIMAL(10, 2),
    @NewBalance   DECIMAL(10, 2) OUTPUT
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    DECLARE @PlanType       VARCHAR(10);
    DECLARE @AccountStatus  VARCHAR(15);
    DECLARE @CurrentBal     DECIMAL(10, 2);
    DECLARE @CurrentValid   DATE;
    DECLARE @ExpectedAmount DECIMAL(10, 2);
    DECLARE @CreditToAdd    DECIMAL(10, 2);
    DECLARE @DaysToAdd      INT;
    DECLARE @PlanIsActive   BIT;
    DECLARE @Today          DATE = CAST(SYSDATETIME() AS DATE);

    SET @NewBalance = NULL;

    BEGIN TRY
        IF @Amount <= 0
            THROW 55001, 'Recharge amount must be greater than zero.', 1;

        -- 1. Validate Recharge Plan
        SELECT
            @ExpectedAmount = PlanAmount,
            @CreditToAdd    = TalktimeCredit,
            @DaysToAdd      = ValidityDays,
            @PlanIsActive   = IsActive
        FROM dbo.RechargePlans
        WHERE PlanID = @PlanID;

        IF @ExpectedAmount IS NULL
            THROW 55002, 'Invalid PlanID specified.', 1;

        IF @PlanIsActive = 0
            THROW 55003, 'Selected recharge plan is discontinued/inactive.', 1;

        IF @Amount <> @ExpectedAmount
            THROW 55004, 'Recharge amount does not match the selected plan tariff.', 1;

        BEGIN TRANSACTION;

        -- 2. Lock Subscriber row (UPDLOCK, HOLDLOCK) & validate eligibility
        SELECT
            @PlanType      = PlanType,
            @AccountStatus = AccountStatus,
            @CurrentBal    = CurrentBalance,
            @CurrentValid  = ValidityEndDate
        FROM dbo.Subscribers WITH (UPDLOCK, HOLDLOCK)
        WHERE SubscriberID = @SubscriberID;

        IF @PlanType IS NULL
            THROW 55005, 'Subscriber does not exist.', 1;

        IF @PlanType <> 'PREPAID'
            THROW 55006, 'Recharges are only applicable to PREPAID subscribers.', 1;

        IF @AccountStatus <> 'ACTIVE'
            THROW 55007, 'Subscriber account is SUSPENDED.', 1;

        -- 3. Calculate new balance & extend validity from MAX(Today, CurrentValidityEndDate)
        SET @NewBalance = @CurrentBal + @CreditToAdd;

        DECLARE @BaseValidityDate DATE = CASE
            WHEN @CurrentValid IS NULL OR @CurrentValid < @Today THEN @Today
            ELSE @CurrentValid
        END;

        UPDATE dbo.Subscribers
        SET
            CurrentBalance  = @NewBalance,
            ValidityEndDate = DATEADD(DAY, @DaysToAdd, @BaseValidityDate)
        WHERE SubscriberID = @SubscriberID;

        -- 4. Insert Recharge History record
        INSERT INTO dbo.RechargeHistory (
            SubscriberID, PlanID, AmountPaid, CreditedBalance, RechargeDate
        )
        VALUES (
            @SubscriberID, @PlanID, @Amount, @CreditToAdd, SYSDATETIME()
        );

        COMMIT TRANSACTION;
        PRINT CONCAT('SUCCESS: Subscriber ', @SubscriberID, ' recharged. New Balance = ', @NewBalance);
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0
            ROLLBACK TRANSACTION;

        SET @NewBalance = -1.00;
        PRINT CONCAT('RECHARGE FAILED & ROLLED BACK | Error ', ERROR_NUMBER(), ': ', ERROR_MESSAGE());
        THROW;
    END CATCH
END;
GO

-- Test Task 2A: Valid Recharge for Subscriber 1001 with Plan 20 (Amount = 199.00)
PRINT '=== TASK 2A: VALID RECHARGE WITH @NewBalance OUTPUT ===';
DECLARE @UpdatedBal DECIMAL(10, 2);

EXEC dbo.usp_Recharge
    @SubscriberID = 1001,
    @PlanID       = 20,
    @Amount       = 199.00,
    @NewBalance   = @UpdatedBal OUTPUT;

SELECT @UpdatedBal AS ReturnedNewBalance;
SELECT SubscriberID, MSISDN, CurrentBalance, ValidityEndDate FROM dbo.Subscribers WHERE SubscriberID = 1001;
GO

-- Test Task 2B: Validation Failure (Wrong Amount for Plan 20 -> Rolls Back)
PRINT '=== TASK 2B: INVALID AMOUNT ROLLBACK TEST ===';
DECLARE @FailedBal DECIMAL(10, 2);
BEGIN TRY
    EXEC dbo.usp_Recharge
        @SubscriberID = 1003,
        @PlanID       = 20,
        @Amount       = 150.00, -- Mismatch (Plan 20 requires 199.00)
        @NewBalance   = @FailedBal OUTPUT;
END TRY
BEGIN CATCH
    SELECT @FailedBal AS ReturnedBalanceOnError;
END CATCH;
GO

-- ============================================================================
-- TASK 3A: SCALAR FUNCTION – dbo.fn_ValidityDaysLeft
-- ============================================================================
CREATE OR ALTER FUNCTION dbo.fn_ValidityDaysLeft
(
    @SubscriberID INT
)
RETURNS INT
AS
BEGIN
    DECLARE @DaysLeft INT;
    DECLARE @EndDate  DATE;

    SELECT @EndDate = ValidityEndDate
    FROM dbo.Subscribers
    WHERE SubscriberID = @SubscriberID
      AND PlanType = 'PREPAID';

    IF @EndDate IS NULL
        RETURN NULL; -- Postpaid or non-existent subscriber

    SET @DaysLeft = DATEDIFF(DAY, CAST(SYSDATETIME() AS DATE), @EndDate);

    RETURN CASE WHEN @DaysLeft < 0 THEN 0 ELSE @DaysLeft END;
END;
GO

PRINT '=== TASK 3A: VALIDITY DAYS LEFT FOR PREPAID SUBSCRIBERS ===';
SELECT
    SubscriberID,
    MSISDN,
    FullName,
    CurrentBalance,
    ValidityEndDate,
    dbo.fn_ValidityDaysLeft(SubscriberID) AS ValidityDaysLeft
FROM dbo.vw_prepaid_subscribers;
GO

-- ============================================================================
-- TASK 3B: INLINE TABLE-VALUED FUNCTION – dbo.fn_GetLastFiveRecharges
-- ============================================================================
CREATE OR ALTER FUNCTION dbo.fn_GetLastFiveRecharges
(
    @SubscriberID INT
)
RETURNS TABLE
AS
RETURN
(
    SELECT TOP (5)
        rh.RechargeID,
        rh.SubscriberID,
        rp.PlanName,
        rh.AmountPaid,
        rh.CreditedBalance,
        rp.ValidityDays,
        rh.RechargeDate
    FROM dbo.RechargeHistory rh
    INNER JOIN dbo.RechargePlans rp
        ON rh.PlanID = rp.PlanID
    WHERE rh.SubscriberID = @SubscriberID
    ORDER BY rh.RechargeDate DESC, rh.RechargeID DESC
);
GO

PRINT '=== TASK 3B: LAST 5 RECHARGES FOR SUBSCRIBER 1002 ===';
SELECT * FROM dbo.fn_GetLastFiveRecharges(1002);
GO