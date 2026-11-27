SET NOCOUNT ON;
GO

PRINT '====================================================================';
PRINT 'BASELINE WARD OCCUPANCY BEFORE TESTS';
PRINT '====================================================================';
SELECT WardID, WardName, Department, TotalCapacity, OccupiedBeds FROM dbo.wards ORDER BY WardID;
GO

-- ============================================================================
-- TEST 1 (TASK 3): MULTI-ROW INSERT WHERE 1 ROW EXCEEDS WARD CAPACITY
-- Batch attempts to admit 3 patients in one statement:
--   Row 1: Ward 10 (General-East: 14/20 -> Available)
--   Row 2: Ward 20 (ICU-North:     5/5  -> FULL! Exceeds capacity)
--   Row 3: Ward 30 (Pediatrics:    8/10 -> Available)
-- ============================================================================
PRINT '====================================================================';
PRINT 'TEST 1: MULTI-ROW INSERT WITH 1 OVER-CAPACITY ROW (ICU-North)';
PRINT '====================================================================';

BEGIN TRY
    INSERT INTO dbo.admissions (PatientName, WardID, BedNumber, AdmissionStatus)
    VALUES
        ('Vikram Malhotra', 10, 'GEN-15', 'ADMITTED'), -- Valid ward
        ('Sonia Kapoor',    20, 'ICU-06', 'ADMITTED'), -- VIOLATION: ICU-North is 5/5 full!
        ('Baby Aarav',      30, 'PED-09', 'ADMITTED'); -- Valid ward
END TRY
BEGIN CATCH
    PRINT CONCAT('CAUGHT EXPECTED ERROR | Number: ', ERROR_NUMBER(), ' | Message: ', ERROR_MESSAGE());
END CATCH;

PRINT 'Ward Occupancy AFTER Failed Multi-Row Insert (ALL wards unchanged: 14, 5, 8):';
SELECT WardID, WardName, TotalCapacity, OccupiedBeds FROM dbo.wards ORDER BY WardID;

PRINT 'Verify NO partial rows from the failed batch were inserted into dbo.admissions:';
SELECT * FROM dbo.admissions WHERE PatientName IN ('Vikram Malhotra', 'Sonia Kapoor', 'Baby Aarav');
GO

-- ============================================================================
-- TEST 2: VALID MULTI-ROW ADMISSION INTO WARDS WITH AVAILABLE BEDS
-- ============================================================================
PRINT '====================================================================';
PRINT 'TEST 2: VALID MULTI-ROW ADMISSION (Ward 10 & Ward 30)';
PRINT '====================================================================';

INSERT INTO dbo.admissions (PatientName, WardID, BedNumber, AdmissionStatus)
VALUES
    ('Vikram Malhotra', 10, 'GEN-15', 'ADMITTED'),
    ('Baby Aarav',      30, 'PED-09', 'ADMITTED');

SELECT WardID, WardName, TotalCapacity, OccupiedBeds FROM dbo.wards ORDER BY WardID;
-- Expected: Ward 10 = 15/20, Ward 20 = 5/5, Ward 30 = 9/10
GO

-- ============================================================================
-- TEST 3: ADMISSION UPDATE (DISCHARGE) & DELETE TO VERIFY FULL AUDIT TRAIL
-- ============================================================================
PRINT '====================================================================';
PRINT 'TEST 3: UPDATE (DISCHARGE) & DELETE AUDIT VERIFICATION';
PRINT '====================================================================';

-- Discharge Vikram Malhotra
UPDATE dbo.admissions
SET AdmissionStatus = 'DISCHARGED',
    DischargedAt    = SYSDATETIME()
WHERE PatientName = 'Vikram Malhotra';

-- Delete a duplicate/erroneous entry
DELETE FROM dbo.admissions
WHERE PatientName = 'Baby Aarav';

PRINT '=== FINAL AUDIT LOG (dbo.admission_audit: INSERT, UPDATE, DELETE) ===';
SELECT AuditID, AdmissionID, ActionType, PatientName, OldWardID, NewWardID, OldStatus, NewStatus, ChangedBy, ChangedAt
FROM dbo.admission_audit
ORDER BY AuditID;
GO