SET NOCOUNT ON;
GO

DROP VIEW IF EXISTS dbo.vw_policy_due;

DROP TABLE IF EXISTS dbo.PolicyAuditLog;
DROP TABLE IF EXISTS dbo.Claims;
DROP TABLE IF EXISTS dbo.Policies;
DROP TABLE IF EXISTS dbo.Agents;
DROP TABLE IF EXISTS dbo.Customers;
GO

CREATE TABLE dbo.Customers (
    CustomerID       INT PRIMARY KEY,
    FullName         VARCHAR(100) NOT NULL,
    Email            VARCHAR(150) NOT NULL,
    Phone            VARCHAR(20)  NOT NULL,
    City             VARCHAR(50)  NOT NULL,
    NationalID_SSN   VARCHAR(20)  NOT NULL, -- Sensitive PII column (Must hide)
    MedicalRiskNotes VARCHAR(250) NULL,     -- Sensitive health column (Must hide)
    BankAccountNo    VARCHAR(30)  NOT NULL  -- Sensitive financial column (Must hide)
);

CREATE TABLE dbo.Agents (
    AgentID          INT PRIMARY KEY,
    AgentName        VARCHAR(100) NOT NULL,
    BranchCity       VARCHAR(50)  NOT NULL
);

CREATE TABLE dbo.Policies (
    PolicyID         INT IDENTITY(7001, 1) PRIMARY KEY,
    PolicyNumber     VARCHAR(20)    NOT NULL UNIQUE,
    CustomerID       INT            NOT NULL FOREIGN KEY REFERENCES dbo.Customers(CustomerID),
    AgentID          INT            NOT NULL FOREIGN KEY REFERENCES dbo.Agents(AgentID),
    PolicyType       VARCHAR(30)    NOT NULL CHECK (PolicyType IN ('AUTO', 'HEALTH', 'HOME', 'LIFE')),
    BasePremium      DECIMAL(12, 2) NOT NULL CHECK (BasePremium > 0),
    NoClaimYears     INT            NOT NULL DEFAULT 0 CHECK (NoClaimYears >= 0),
    PolicyStatus     VARCHAR(20)    NOT NULL CHECK (PolicyStatus IN ('ACTIVE', 'LAPSED', 'CANCELLED')),
    NextDueDate      DATE           NOT NULL,
    LastRenewedDate  DATE           NULL
);

CREATE TABLE dbo.Claims (
    ClaimID          INT IDENTITY(9001, 1) PRIMARY KEY,
    PolicyID         INT            NOT NULL FOREIGN KEY REFERENCES dbo.Policies(PolicyID),
    ClaimAmount      DECIMAL(12, 2) NOT NULL,
    ClaimStatus      VARCHAR(20)    NOT NULL CHECK (ClaimStatus IN ('PENDING', 'APPROVED', 'REJECTED', 'SETTLED')),
    FiledDate        DATE           NOT NULL
);

CREATE TABLE dbo.PolicyAuditLog (
    AuditID          INT IDENTITY(1, 1) PRIMARY KEY,
    PolicyID         INT            NOT NULL FOREIGN KEY REFERENCES dbo.Policies(PolicyID),
    ActionType       VARCHAR(30)    NOT NULL,
    OldPremium       DECIMAL(12, 2) NULL,
    NewPremium       DECIMAL(12, 2) NULL,
    OldStatus        VARCHAR(20)    NULL,
    NewStatus        VARCHAR(20)    NULL,
    AuditNote        VARCHAR(250)   NOT NULL,
    LoggedAt         DATETIME2      NOT NULL DEFAULT SYSDATETIME()
);
GO

INSERT INTO dbo.Customers (CustomerID, FullName, Email, Phone, City, NationalID_SSN, MedicalRiskNotes, BankAccountNo)
VALUES
    (101, 'Karthik Raghavan', 'karthik.r@example.com', '98401-11223', 'Chennai',   'ABCDE1234F', 'Mild hypertension',     'HDFC0009182736'),
    (102, 'Meera Sundaram',   'meera.s@example.com',   '98402-33445', 'Bengaluru', 'FGHIJ5678K', 'No known conditions',   'ICIC0004829104'),
    (103, 'Vikramaditya Nair','vikram.n@example.com',  '98403-55667', 'Mumbai',    'KLMNO9012P', 'Asthma - controlled',   'SBIN0007361928'),
    (104, 'Ananya Iyer',      'ananya.i@example.com',  '98404-77889', 'Hyderabad', 'PQRST3456U', 'No known conditions',   'AXIS0002918475');

INSERT INTO dbo.Agents (AgentID, AgentName, BranchCity)
VALUES
    (501, 'Suresh Natarajan', 'Chennai'),
    (502, 'Priya Menon',      'Bengaluru');

-- Seed policies relative to current date (SYSDATETIME())
INSERT INTO dbo.Policies (PolicyNumber, CustomerID, AgentID, PolicyType, BasePremium, NoClaimYears, PolicyStatus, NextDueDate)
VALUES
    ('POL-2026-001', 101, 501, 'AUTO',   15000.00, 3, 'ACTIVE', DATEADD(DAY,  10, CAST(SYSDATETIME() AS DATE))), -- Due in 10 days (Included)
    ('POL-2026-002', 102, 501, 'HEALTH', 24000.00, 2, 'ACTIVE', DATEADD(DAY,  25, CAST(SYSDATETIME() AS DATE))), -- Due in 25 days (Included, has PENDING claim)
    ('POL-2026-003', 103, 502, 'HOME',   18000.00, 4, 'ACTIVE', DATEADD(DAY,  60, CAST(SYSDATETIME() AS DATE))), -- Due in 60 days (Excluded from 30-day view)
    ('POL-2026-004', 104, 502, 'AUTO',   12000.00, 1, 'ACTIVE', DATEADD(DAY, -15, CAST(SYSDATETIME() AS DATE))), -- Overdue by 15 days (For Task 4 Lapsed Cursor)
    ('POL-2026-005', 101, 501, 'LIFE',   30000.00, 0, 'ACTIVE', DATEADD(DAY, -40, CAST(SYSDATETIME() AS DATE))); -- Overdue by 40 days (For Task 4 Lapsed Cursor)

-- Seed Claims (Policy 7002 has an active PENDING claim that must block auto-renewal in Task 2)
INSERT INTO dbo.Claims (PolicyID, ClaimAmount, ClaimStatus, FiledDate)
VALUES
    (7002, 45000.00, 'PENDING', DATEADD(DAY, -5, CAST(SYSDATETIME() AS DATE))),
    (7001, 12000.00, 'SETTLED', DATEADD(DAY, -400, CAST(SYSDATETIME() AS DATE)));
GO

-- ============================================================================
-- TASK 1: VIEW dbo.vw_policy_due
-- Lists ACTIVE policies due within the next 30 days with customer contact info,
-- while hiding sensitive PII/medical/bank columns (NationalID_SSN, MedicalRiskNotes, BankAccountNo).
-- ============================================================================
CREATE OR ALTER VIEW dbo.vw_policy_due
AS
SELECT
    p.PolicyID,
    p.PolicyNumber,
    p.PolicyType,
    p.PolicyStatus,
    p.BasePremium,
    p.NoClaimYears,
    p.NextDueDate,
    DATEDIFF(DAY, CAST(SYSDATETIME() AS DATE), p.NextDueDate) AS DaysUntilDue,
    c.CustomerID,
    c.FullName AS CustomerName,
    c.Email    AS CustomerEmail,
    c.Phone    AS CustomerPhone,
    c.City     AS CustomerCity,
    a.AgentID,
    a.AgentName
    -- Excluded sensitive columns: c.NationalID_SSN, c.MedicalRiskNotes, c.BankAccountNo
FROM dbo.Policies p
INNER JOIN dbo.Customers c
    ON p.CustomerID = c.CustomerID
INNER JOIN dbo.Agents a
    ON p.AgentID = a.AgentID
WHERE p.PolicyStatus = 'ACTIVE'
  AND p.NextDueDate BETWEEN CAST(SYSDATETIME() AS DATE)
                        AND DATEADD(DAY, 30, CAST(SYSDATETIME() AS DATE));
GO

PRINT '=== TASK 1: POLICIES DUE WITHIN 30 DAYS (SENSITIVE COLUMNS HIDDEN) ===';
SELECT * FROM dbo.vw_policy_due ORDER BY NextDueDate ASC;
GO