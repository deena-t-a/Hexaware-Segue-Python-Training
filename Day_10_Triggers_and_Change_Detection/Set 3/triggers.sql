SET NOCOUNT ON;
GO

DROP TRIGGER IF EXISTS dbo.trg_admissions_CheckWardCapacity;
DROP TRIGGER IF EXISTS dbo.trg_admissions_Audit;

DROP TABLE IF EXISTS dbo.admission_audit;
DROP TABLE IF EXISTS dbo.admissions;
DROP TABLE IF EXISTS dbo.wards;
GO

CREATE TABLE dbo.wards (
    WardID        INT PRIMARY KEY,
    WardName      VARCHAR(50) NOT NULL UNIQUE,
    Department    VARCHAR(50) NOT NULL,
    TotalCapacity INT         NOT NULL CHECK (TotalCapacity > 0),
    OccupiedBeds  INT         NOT NULL DEFAULT 0 CHECK (OccupiedBeds >= 0)
);

CREATE TABLE dbo.admissions (
    AdmissionID     INT IDENTITY(4001, 1) PRIMARY KEY,
    PatientName     VARCHAR(100) NOT NULL,
    WardID          INT          NOT NULL FOREIGN KEY REFERENCES dbo.wards(WardID),
    BedNumber       VARCHAR(15)  NOT NULL,
    AdmissionStatus VARCHAR(20)  NOT NULL CHECK (AdmissionStatus IN ('ADMITTED', 'DISCHARGED', 'TRANSFERRED')),
    AdmittedAt      DATETIME2    NOT NULL DEFAULT SYSDATETIME(),
    DischargedAt    DATETIME2    NULL
);

CREATE TABLE dbo.admission_audit (
    AuditID         INT IDENTITY(1, 1) PRIMARY KEY,
    AdmissionID     INT          NOT NULL,
    ActionType      VARCHAR(10)  NOT NULL CHECK (ActionType IN ('INSERT', 'UPDATE', 'DELETE')),
    PatientName     VARCHAR(100) NOT NULL,
    OldWardID       INT          NULL,
    NewWardID       INT          NULL,
    OldStatus       VARCHAR(20)  NULL,
    NewStatus       VARCHAR(20)  NULL,
    ChangedBy       SYSNAME      NOT NULL DEFAULT ORIGINAL_LOGIN(),
    ChangedAt       DATETIME2    NOT NULL DEFAULT SYSDATETIME()
);
GO

-- Seed Wards (Notice Ward 20 'ICU-North' is already at FULL capacity: 5/5!)
INSERT INTO dbo.wards (WardID, WardName, Department, TotalCapacity, OccupiedBeds)
VALUES
    (10, 'General-East',   'General Medicine', 20, 14),
    (20, 'ICU-North',      'Critical Care',     5,  5), -- FULL (OccupiedBeds == TotalCapacity)
    (30, 'Pediatrics-West','Pediatrics',       10,  8);

-- Seed existing active admissions matching the occupied bed counts
INSERT INTO dbo.admissions (PatientName, WardID, BedNumber, AdmissionStatus)
VALUES
    ('Ramesh Kumar',   20, 'ICU-01', 'ADMITTED'),
    ('Lakshmi Devi',   20, 'ICU-02', 'ADMITTED'),
    ('Suresh Babu',    20, 'ICU-03', 'ADMITTED'),
    ('Meena Kumari',   20, 'ICU-04', 'ADMITTED'),
    ('Anand Raj',      20, 'ICU-05', 'ADMITTED'),
    ('Kavya Nair',     10, 'GEN-01', 'ADMITTED');
GO

-- ============================================================================
-- TASK 2: AFTER INSERT, UPDATE, DELETE TRIGGER ON dbo.admissions
-- Records every admission insert, update, and deletion into dbo.admission_audit.
-- ============================================================================
CREATE OR ALTER TRIGGER dbo.trg_admissions_Audit
ON dbo.admissions
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @HasIns BIT = CASE WHEN EXISTS (SELECT 1 FROM inserted) THEN 1 ELSE 0 END;
    DECLARE @HasDel BIT = CASE WHEN EXISTS (SELECT 1 FROM deleted)  THEN 1 ELSE 0 END;

    IF @HasIns = 0 AND @HasDel = 0
        RETURN;

    -- Case A: INSERT
    IF @HasIns = 1 AND @HasDel = 0
    BEGIN
        INSERT INTO dbo.admission_audit (
            AdmissionID, ActionType, PatientName, NewWardID, NewStatus, ChangedBy, ChangedAt
        )
        SELECT
            i.AdmissionID,
            'INSERT',
            i.PatientName,
            i.WardID,
            i.AdmissionStatus,
            ORIGINAL_LOGIN(),
            SYSDATETIME()
        FROM inserted i;
    END

    -- Case B: DELETE
    ELSE IF @HasIns = 0 AND @HasDel = 1
    BEGIN
        INSERT INTO dbo.admission_audit (
            AdmissionID, ActionType, PatientName, OldWardID, OldStatus, ChangedBy, ChangedAt
        )
        SELECT
            d.AdmissionID,
            'DELETE',
            d.PatientName,
            d.WardID,
            d.AdmissionStatus,
            ORIGINAL_LOGIN(),
            SYSDATETIME()
        FROM deleted d;
    END

    -- Case C: UPDATE
    ELSE
    BEGIN
        INSERT INTO dbo.admission_audit (
            AdmissionID, ActionType, PatientName,
            OldWardID, NewWardID,
            OldStatus, NewStatus,
            ChangedBy, ChangedAt
        )
        SELECT
            i.AdmissionID,
            'UPDATE',
            i.PatientName,
            d.WardID,
            i.WardID,
            d.AdmissionStatus,
            i.AdmissionStatus,
            ORIGINAL_LOGIN(),
            SYSDATETIME()
        FROM inserted i
        INNER JOIN deleted d
            ON i.AdmissionID = d.AdmissionID;
    END
END;
GO

-- ============================================================================
-- TASK 1: INSTEAD OF INSERT TRIGGER BLOCKING ADMISSIONS WHEN WARD IS FULL
-- Set-based & multi-row safe: aggregates incoming ADMITTED rows per WardID
-- and checks whether (OccupiedBeds + IncomingAdmissions) > TotalCapacity.
-- ============================================================================
CREATE OR ALTER TRIGGER dbo.trg_admissions_CheckWardCapacity
ON dbo.admissions
INSTEAD OF INSERT
AS
BEGIN
    SET NOCOUNT ON;

    IF NOT EXISTS (SELECT 1 FROM inserted)
        RETURN;

    DECLARE @FullWardName VARCHAR(50);
    DECLARE @Occupied     INT;
    DECLARE @Capacity     INT;
    DECLARE @Requested    INT;

    -- Lock affected ward rows (UPDLOCK, HOLDLOCK) to prevent concurrent over-admission
    -- and detect if any ward in the batch is already full or would exceed capacity
    SELECT TOP 1
        @FullWardName = w.WardName,
        @Occupied     = w.OccupiedBeds,
        @Capacity     = w.TotalCapacity,
        @Requested    = req.IncomingCount
    FROM (
        SELECT WardID, COUNT(*) AS IncomingCount
        FROM inserted
        WHERE AdmissionStatus = 'ADMITTED'
        GROUP BY WardID
    ) req
    INNER JOIN dbo.wards w WITH (UPDLOCK, HOLDLOCK)
        ON req.WardID = w.WardID
    WHERE (w.OccupiedBeds + req.IncomingCount) > w.TotalCapacity;

    IF @FullWardName IS NOT NULL
    BEGIN
        DECLARE @ErrMsg NVARCHAR(2048) = FORMATMESSAGE(
            'ADMISSION BLOCKED: Ward [%s] cannot accept %d new admission(s) (Occupied: %d / Capacity: %d). Entire batch rolled back.',
            @FullWardName, @Requested, @Occupied, @Capacity
        );
        THROW 57001, @ErrMsg, 1;
    END

    -- All wards have sufficient beds: insert rows into dbo.admissions
    -- (This automatically fires dbo.trg_admissions_Audit AFTER INSERT!)
    INSERT INTO dbo.admissions (
        PatientName,
        WardID,
        BedNumber,
        AdmissionStatus,
        AdmittedAt,
        DischargedAt
    )
    SELECT
        PatientName,
        WardID,
        BedNumber,
        AdmissionStatus,
        COALESCE(AdmittedAt, SYSDATETIME()),
        DischargedAt
    FROM inserted;

    -- Increment OccupiedBeds on dbo.wards for newly admitted patients
    UPDATE w
    SET w.OccupiedBeds = w.OccupiedBeds + req.IncomingCount
    FROM dbo.wards w
    INNER JOIN (
        SELECT WardID, COUNT(*) AS IncomingCount
        FROM inserted
        WHERE AdmissionStatus = 'ADMITTED'
        GROUP BY WardID
    ) req
        ON w.WardID = req.WardID;
END;
GO

PRINT 'Hospital triggers created successfully.';
GO