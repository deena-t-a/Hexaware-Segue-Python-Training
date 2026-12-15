-- ============================================================================
-- Day 17 - Set 3: Learner Feedback and Activity Store (SQL Server 2025 T-SQL)
-- ============================================================================

IF OBJECT_ID('dbo.vw_learner_progress', 'V') IS NOT NULL
    DROP VIEW dbo.vw_learner_progress;
GO

IF OBJECT_ID('dbo.Enrolments', 'U') IS NOT NULL
    DROP TABLE dbo.Enrolments;
GO

IF OBJECT_ID('dbo.Courses', 'U') IS NOT NULL
    DROP TABLE dbo.Courses;
GO

IF OBJECT_ID('dbo.Learners', 'U') IS NOT NULL
    DROP TABLE dbo.Learners;
GO

CREATE TABLE dbo.Learners (
    LearnerId    NVARCHAR(32)  PRIMARY KEY,
    FullName     NVARCHAR(120) NOT NULL,
    Email        NVARCHAR(160) NOT NULL UNIQUE,
    JoinedAtUtc  DATETIME2     NOT NULL DEFAULT SYSUTCDATETIME()
);
GO

CREATE TABLE dbo.Courses (
    CourseCode   NVARCHAR(32)  PRIMARY KEY,
    Title        NVARCHAR(160) NOT NULL,
    TotalModules INT           NOT NULL CHECK (TotalModules > 0)
);
GO

CREATE TABLE dbo.Enrolments (
    EnrolmentId      INT           IDENTITY(1,1) PRIMARY KEY,
    LearnerId        NVARCHAR(32)  NOT NULL FOREIGN KEY REFERENCES dbo.Learners(LearnerId),
    CourseCode       NVARCHAR(32)  NOT NULL FOREIGN KEY REFERENCES dbo.Courses(CourseCode),
    CompletedModules INT           NOT NULL CHECK (CompletedModules >= 0),
    Status           NVARCHAR(24)  NOT NULL DEFAULT 'ACTIVE',
    UpdatedAtUtc     DATETIME2     NOT NULL DEFAULT SYSUTCDATETIME(),
    CONSTRAINT UQ_Learner_Course UNIQUE (LearnerId, CourseCode)
);
GO

CREATE VIEW dbo.vw_learner_progress AS
SELECT
    l.LearnerId,
    l.FullName,
    l.Email,
    c.CourseCode,
    c.Title AS CourseTitle,
    e.CompletedModules,
    c.TotalModules,
    CAST(ROUND((e.CompletedModules * 100.0) / c.TotalModules, 2) AS DECIMAL(5,2)) AS CompletionPct,
    e.Status
FROM dbo.Enrolments e
INNER JOIN dbo.Learners l ON e.LearnerId = l.LearnerId
INNER JOIN dbo.Courses c  ON e.CourseCode = c.CourseCode;
GO

-- Seed initial learners, courses, and enrolments
INSERT INTO dbo.Learners (LearnerId, FullName, Email) VALUES
    ('LRN-001', 'Aarav Nair',    'aarav.nair@example.com'),
    ('LRN-002', 'Meera Krishnan','meera.k@example.com'),
    ('LRN-003', 'Rohan Pillai',  'rohan.pillai@example.com');
GO

INSERT INTO dbo.Courses (CourseCode, Title, TotalModules) VALUES
    ('PY-201', 'Concurrent Python & Data Access', 10),
    ('DB-301', 'Hybrid SQL & NoSQL Architecture',  8);
GO

INSERT INTO dbo.Enrolments (LearnerId, CourseCode, CompletedModules, Status) VALUES
    ('LRN-001', 'PY-201', 8, 'ACTIVE'),
    ('LRN-001', 'DB-301', 8, 'COMPLETED'),
    ('LRN-002', 'PY-201', 5, 'ACTIVE'),
    ('LRN-003', 'DB-301', 3, 'ACTIVE');
GO
