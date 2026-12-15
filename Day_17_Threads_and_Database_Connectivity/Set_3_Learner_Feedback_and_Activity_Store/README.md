# Day 17 – Threads and Database Connectivity (`pyodbc` and `pymongo`)
## Set 3 – Learner Feedback and Activity Store

A hybrid persistence service combining **SQL Server 2025 (`pyodbc`)** for learner enrolment and progress tracking (`dbo.vw_learner_progress`) with **MongoDB 8.0 (`pymongo`)** for learner feedback (`FeedbackRepository`) and indexed activity logs (Unique + TTL indexes).

## Folder Structure

```text
Set_3_Learner_Feedback_and_Activity_Store/
├── schema.sql                    # SQL Server DDL for Learners, Courses, Enrolments, and vw_learner_progress
├── learner_feedback_service.py   # FeedbackRepository, LearnerDAO, LearnerProfileService, retries & secret redaction
├── run_sample.py                 # Executable sample run covering all 5 tasks and concurrency benchmark
├── sample_run_output.txt         # Captured console output from running run_sample.py
├── DESIGN_NOTE.md                # Architectural design note comparing SQL Server vs. MongoDB responsibilities
└── README.md                     # Project overview, setup instructions, and sample run evidence
```

## How to Run

1. **Self-Contained Sample Run (no external servers required):**
   ```bash
   python run_sample.py
   ```
2. **Live SQL Server 2025 + MongoDB 8.0 Execution:**
   * Run `schema.sql` against your SQL Server database (`LearningPlatformDB`).
   * Install dependencies:
     ```bash
     pip install pyodbc pymongo
     ```
   * Configure environment variables and run:
     ```bash
     export USE_LIVE_DATABASES=1
     export SQLSERVER_CONN_STR="DRIVER={ODBC Driver 18 for SQL Server};SERVER=localhost,1433;DATABASE=LearningPlatformDB;UID=sa;PWD=YourStrong!Passw0rd;TrustServerCertificate=yes;"
     export MONGO_URI="mongodb://app_user:SuperSecretPass123@localhost:27017/?authSource=admin"
     python run_sample.py
     ```

## Sample Run Output

```text
=== TASK 1: FeedbackRepository CRUD (insert_one, find, update_one, delete_one) ===
Inserted feedback IDs: 675f00000000000000000001, 675f00000000000000000002, 675f00000000000000000003
Find LRN-001 (projected without _id): [{'learner_id': 'LRN-001', 'tags': ['pyodbc', 'clear'], 'comment': 'Great hands-on pyodbc exercises!', 'rating': 5, 'course_code': 'PY-201'}, {'learner_id': 'LRN-001', 'tags': ['mongodb'], 'comment': 'Helpful SQL vs NoSQL comparison.', 'rating': 4, 'course_code': 'DB-301'}]
Updated LRN-001/DB-301 modified_count=1 -> [{'learner_id': 'LRN-001', 'tags': ['mongodb'], 'comment': 'Excellent SQL vs MongoDB hybrid lab!', 'rating': 5, 'course_code': 'DB-301'}]
Deleted LRN-002/PY-201 deleted_count=1 -> remaining for LRN-002: []

=== TASK 2: Combine SQL Server vw_learner_progress + MongoDB Feedback ===
Learner: Aarav Nair (LRN-001) | Email: aarav.nair@example.com
  Course DB-301 (Hybrid SQL & NoSQL Architecture): 8/8 (100.0%) | status=COMPLETED | feedback=[{'learner_id': 'LRN-001', 'tags': ['mongodb'], 'comment': 'Excellent SQL vs MongoDB hybrid lab!', 'rating': 5, 'course_code': 'DB-301'}]
  Course PY-201 (Concurrent Python & Data Access): 8/10 (80.0%) | status=ACTIVE | feedback=[{'learner_id': 'LRN-001', 'tags': ['pyodbc', 'clear'], 'comment': 'Great hands-on pyodbc exercises!', 'rating': 5, 'course_code': 'PY-201'}]

=== TASK 3: Unique Index & TTL Index on learner_activity_logs ===
Created Indexes: {'unique_index': 'uq_activity_event_id', 'ttl_index': 'ttl_activity_created_at'}
Inserted activity log EVT-9001 successfully.
Duplicate Event Rejected by Unique Index: E11000 duplicate key error collection: uq_event_id dup key: {event_id: 'EVT-9001'}

=== TASK 4: Concurrent Feedback Load for 50 Learners via ThreadPoolExecutor ===
Learners queried       : 50 (verified=True)
Sequential time        : 0.7954s
ThreadPool (10 workers): 0.0826s (Speedup: 9.63x)

=== TASK 5: Connection Failure/Timeout Retries & Secret Redaction ===
Redacted SQL Conn Str : DRIVER={ODBC Driver 18 for SQL Server};SERVER=db.prod.local;UID=sa;PWD=***REDACTED***;
Redacted Mongo URI    : mongodb://svc_user:***REDACTED***@mongo.prod.local:27017/learning_platform
Transient timeout recovery result: Connected on attempt 3!
Clear Exception Raised (no password leaked): SQLServer.connect failed after 3 attempts against 'DRIVER={ODBC Driver 18 for SQL Server};SERVER=db.prod.local;UID=sa;PWD=***REDACTED***;'. Last error (ConnectionRefusedError): TCP connection refused on port 1433

--- STDERR Retry Logs ---
2026-12-15 13:45:33,319 [WARNING] HybridStore.health_check transient failure on attempt 1/3 (target=mongodb://svc_user:***REDACTED***@mongo.prod.local:27017/learning_platform): TimeoutError
2026-12-15 13:45:33,369 [WARNING] HybridStore.health_check transient failure on attempt 2/3 (target=mongodb://svc_user:***REDACTED***@mongo.prod.local:27017/learning_platform): TimeoutError
2026-12-15 13:45:33,470 [WARNING] SQLServer.connect transient failure on attempt 1/3 (target=DRIVER={ODBC Driver 18 for SQL Server};SERVER=db.prod.local;UID=sa;PWD=***REDACTED***;): ConnectionRefusedError
2026-12-15 13:45:33,521 [WARNING] SQLServer.connect transient failure on attempt 2/3 (target=DRIVER={ODBC Driver 18 for SQL Server};SERVER=db.prod.local;UID=sa;PWD=***REDACTED***;): ConnectionRefusedError
2026-12-15 13:45:33,622 [WARNING] SQLServer.connect transient failure on attempt 3/3 (target=DRIVER={ODBC Driver 18 for SQL Server};SERVER=db.prod.local;UID=sa;PWD=***REDACTED***;): ConnectionRefusedError
```
