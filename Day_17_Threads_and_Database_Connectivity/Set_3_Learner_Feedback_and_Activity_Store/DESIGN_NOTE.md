# Design Note: SQL Server vs. MongoDB Responsibilities

## Architectural Split in the Learning Platform

This platform adopts a **polyglot persistence** architecture where **SQL Server 2025 (`pyodbc`)** acts as the system of record for structured transactional entities, while **MongoDB 8.0 (`pymongo`)** stores high-volume, semi-structured learner feedback and telemetry logs.

| Dimension | SQL Server (`Learners`, `Courses`, `Enrolments`, `vw_learner_progress`) | MongoDB (`learner_feedback`, `learner_activity_logs`) |
| :--- | :--- | :--- |
| **Primary Responsibility** | Core identity, course catalog, seat enrolments, module completion counts, and compliance progress reporting. | Free-form learner reviews, dynamic tag arrays, ratings, and high-throughput clickstream/activity events. |
| **Schema & Integrity** | Rigid relational schema with `PRIMARY KEY`, `FOREIGN KEY`, `UNIQUE`, and `CHECK` constraints guaranteeing referential integrity across learners and courses. | Flexible BSON document schema allowing optional fields (`tags`, `updated_at`, event metadata) to evolve without `ALTER TABLE` migrations. |
| **Transaction & Consistency Model** | Strict ACID transactions and relational joins (`vw_learner_progress`) ensuring accurate completion percentages and enrolment states. | Single-document atomicity, fast indexed reads by `learner_id`, and horizontal write scalability for bursty feedback and telemetry. |
| **Data Lifecycle & Retention** | Long-lived authoritative records retained for academic transcripts, audits, and billing. | Automated data lifecycle management via **TTL indexes** (`expireAfterSeconds`) on `learner_activity_logs` to purge stale logs without manual batch deletes. |

## Purpose of Activity Log Indexes (Task 3)

1. **Unique Index (`uq_activity_event_id` on `event_id`):**
   * **Purpose:** Guarantees idempotency during telemetry ingestion. If a mobile client or message consumer retries sending an activity event after a network hiccup, MongoDB rejects the duplicate `event_id` (`E11000 duplicate key error`), keeping completion analytics accurate.
2. **TTL Index (`ttl_activity_created_at` on `created_at` with `expireAfterSeconds`):**
   * **Purpose:** Automatically deletes expired activity log documents in the background once `created_at` ages past the retention window (e.g., 30 days). This bounds storage growth and enforces data-retention policies with zero application-level cron jobs.

## Concurrency & Resilience Rationale (Tasks 4 & 5)

* **Concurrent Feedback Loading (`ThreadPoolExecutor`):** Fetching feedback for 50 learners involves 50 independent network round-trips. Because CPython releases the GIL during socket I/O, a 10-worker `ThreadPoolExecutor` overlaps network waits and delivers a multi-fold wall-clock speedup over sequential queries.
* **Retries & Secret Hygiene:** Transient socket timeouts are retried with exponential backoff before raising a clear `PersistenceConnectionError`. Both ODBC `PWD=...` parameters and MongoDB `mongodb://user:pass@` URIs are scrubbed via `redact_connection_secrets()` before writing any warning or exception message.
