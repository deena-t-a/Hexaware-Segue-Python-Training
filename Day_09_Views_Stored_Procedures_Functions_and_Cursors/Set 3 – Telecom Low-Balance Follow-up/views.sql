SET NOCOUNT ON;
GO

-- ============================================================================
-- 0. SCHEMA SETUP & SEED DATA
-- ============================================================================
DROP VIEW IF EXISTS dbo.vw_recharge_summary;
DROP VIEW IF EXISTS dbo.vw_prepaid_subscribers;

DROP TABLE IF EXISTS dbo.LowBalanceNotifications;
DROP TABLE IF EXISTS dbo.RechargeHistory;
DROP TABLE IF EXISTS dbo.RechargePlans;
DROP TABLE IF EXISTS dbo.Subscribers;
GO

CREATE TABLE dbo.Subscribers (
    SubscriberID    INT PRIMARY KEY,
    MSISDN          VARCHAR(15)    NOT NULL UNIQUE, -- Mobile number
    FullName        VARCHAR(100)   NOT NULL,
    PlanType        VARCHAR(10)    NOT NULL CHECK (PlanType IN ('PREPAID', 'POSTPAID')),
    CurrentBalance  DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    ValidityEndDate DATE           NULL,            -- NULL for postpaid
    AccountStatus   VARCHAR(15)    NOT NULL CHECK (AccountStatus IN ('ACTIVE', 'SUSPENDED'))
);

CREATE TABLE dbo.RechargePlans (
    PlanID          INT PRIMARY KEY,
    PlanName        VARCHAR(100)   NOT NULL,
    PlanAmount      DECIMAL(10, 2) NOT NULL CHECK (PlanAmount > 0),
    TalktimeCredit  DECIMAL(10, 2) NOT NULL CHECK (TalktimeCredit >= 0),
    ValidityDays    INT            NOT NULL CHECK (ValidityDays > 0),
    IsActive        BIT            NOT NULL DEFAULT 1
);

CREATE TABLE dbo.RechargeHistory (
    RechargeID      INT IDENTITY(80001, 1) PRIMARY KEY,
    SubscriberID    INT            NOT NULL FOREIGN KEY REFERENCES dbo.Subscribers(SubscriberID),
    PlanID          INT            NOT NULL FOREIGN KEY REFERENCES dbo.RechargePlans(PlanID),
    AmountPaid      DECIMAL(10, 2) NOT NULL,
    CreditedBalance DECIMAL(10, 2) NOT NULL,
    RechargeDate    DATETIME2      NOT NULL DEFAULT SYSDATETIME()
);

CREATE TABLE dbo.LowBalanceNotifications (
    NotificationID  INT IDENTITY(1, 1) PRIMARY KEY,
    SubscriberID    INT            NOT NULL FOREIGN KEY REFERENCES dbo.Subscribers(SubscriberID),
    MSISDN          VARCHAR(15)    NOT NULL,
    BalanceAtAlert  DECIMAL(10, 2) NOT NULL,
    AlertMessage    VARCHAR(250)   NOT NULL,
    CreatedAt       DATETIME2      NOT NULL DEFAULT SYSDATETIME()
);
GO

INSERT INTO dbo.RechargePlans (PlanID, PlanName, PlanAmount, TalktimeCredit, ValidityDays, IsActive)
VALUES
    (10, 'Starter Top-Up 49',     49.00,  38.00,  14, 1),
    (20, 'Smart Value 199',      199.00, 199.00,  28, 1),
    (30, 'Super Unlimited 499',  499.00, 499.00,  56, 1),
    (99, 'Legacy Promo 99',       99.00,  80.00,  28, 0); -- Inactive plan

-- Seed Prepaid & Postpaid Subscribers (including balances < 50 for Task 4)
INSERT INTO dbo.Subscribers (SubscriberID, MSISDN, FullName, PlanType, CurrentBalance, ValidityEndDate, AccountStatus)
VALUES
    (1001, '9840010001', 'Arjun Subramanian', 'PREPAID',   18.50, DATEADD(DAY,  5, CAST(SYSDATETIME() AS DATE)), 'ACTIVE'),
    (1002, '9840010002', 'Priya Dharshini',   'PREPAID',  245.00, DATEADD(DAY, 22, CAST(SYSDATETIME() AS DATE)), 'ACTIVE'),
    (1003, '9840010003', 'Karthik Narayanan', 'PREPAID',   42.00, DATEADD(DAY,  2, CAST(SYSDATETIME() AS DATE)), 'ACTIVE'),
    (1004, '9840010004', 'Divya Bharathi',    'PREPAID',    9.75, DATEADD(DAY, -1, CAST(SYSDATETIME() AS DATE)), 'ACTIVE'), -- Expired validity
    (1005, '9840010005', 'Vikramaditya Rao',  'POSTPAID',   0.00, NULL,                                         'ACTIVE'), -- Hidden by view
    (1006, '9840010006', 'Meera Krishnan',    'POSTPAID',   0.00, NULL,                                         'ACTIVE'); -- Hidden by view

-- Seed 6 recharges for Subscriber 1002 so Task 3's "Last 5 Recharges" TVF is clearly testable
INSERT INTO dbo.RechargeHistory (SubscriberID, PlanID, AmountPaid, CreditedBalance, RechargeDate)
VALUES
    (1002, 10,  49.00,  38.00, DATEADD(DAY, -90, SYSDATETIME())), -- 6th oldest (excluded by TOP 5)
    (1002, 20, 199.00, 199.00, DATEADD(DAY, -70, SYSDATETIME())),
    (1002, 10,  49.00,  38.00, DATEADD(DAY, -50, SYSDATETIME())),
    (1002, 20, 199.00, 199.00, DATEADD(DAY, -35, SYSDATETIME())),
    (1002, 30, 499.00, 499.00, DATEADD(DAY, -15, SYSDATETIME())),
    (1002, 20, 199.00, 199.00, DATEADD(DAY,  -2, SYSDATETIME())),
    (1001, 10,  49.00,  38.00, DATEADD(DAY, -10, SYSDATETIME())),
    (1003, 10,  49.00,  38.00, DATEADD(DAY, -12, SYSDATETIME()));
GO

-- ============================================================================
-- 1A. VIEW: vw_prepaid_subscribers (Row-level hiding of POSTPAID users)
-- ============================================================================
CREATE OR ALTER VIEW dbo.vw_prepaid_subscribers
AS
SELECT
    SubscriberID,
    MSISDN,
    FullName,
    PlanType,
    CurrentBalance,
    ValidityEndDate,
    AccountStatus
FROM dbo.Subscribers
WHERE PlanType = 'PREPAID'
WITH CHECK OPTION;
GO

PRINT '=== VIEW 1: vw_prepaid_subscribers (POSTPAID Users Hidden at Row Level) ===';
SELECT * FROM dbo.vw_prepaid_subscribers ORDER BY SubscriberID;
GO

-- ============================================================================
-- 1B. VIEW: vw_recharge_summary (Aggregated Recharge History per Prepaid User)
-- ============================================================================
CREATE OR ALTER VIEW dbo.vw_recharge_summary
AS
SELECT
    s.SubscriberID,
    s.MSISDN,
    s.FullName,
    s.CurrentBalance,
    s.ValidityEndDate,
    COUNT(rh.RechargeID)          AS TotalRecharges,
    ISNULL(SUM(rh.AmountPaid), 0) AS TotalAmountSpent,
    MAX(rh.RechargeDate)          AS LastRechargeDate
FROM dbo.Subscribers s
LEFT JOIN dbo.RechargeHistory rh
    ON s.SubscriberID = rh.SubscriberID
WHERE s.PlanType = 'PREPAID'
GROUP BY
    s.SubscriberID,
    s.MSISDN,
    s.FullName,
    s.CurrentBalance,
    s.ValidityEndDate;
GO

PRINT '=== VIEW 2: vw_recharge_summary ===';
SELECT * FROM dbo.vw_recharge_summary ORDER BY TotalAmountSpent DESC;
GO