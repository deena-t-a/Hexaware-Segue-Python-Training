"""Runnable verification & benchmark script for Day 17 Set 3.

Executes all 5 tasks end-to-end:
1. FeedbackRepository CRUD (insert_one, find with filter & projection, update_one, delete_one).
2. LearnerDAO reading vw_learner_progress + LearnerProfileService combining SQL & MongoDB.
3. Creating unique & TTL indexes on learner_activity_logs and verifying duplicate rejection.
4. ThreadPoolExecutor loading feedback for 50 learners concurrently vs. sequential baseline.
5. Connection failure & timeout retry handling with credential redaction in logs.
"""

from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timezone
import os
import sqlite3
import tempfile
import time
from typing import Any, Iterator

from learner_feedback_service import (
    FeedbackRepository,
    LearnerDAO,
    LearnerProfileService,
    LearnerProgressRow,
    PersistenceConnectionError,
    execute_with_retry,
    redact_connection_secrets,
)


# ---------------------------------------------------------------------------
# Lightweight In-Process Store Adapters (used when external servers are offline)
# ---------------------------------------------------------------------------

class LocalSQLProgressAdapter:
    """Mirrors SQL Server dbo.vw_learner_progress for self-contained execution."""

    def __init__(self, db_path: str) -> None:
        self.db_path = db_path
        self._setup()

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.db_path)
        try:
            yield conn
        finally:
            conn.close()

    def _setup(self) -> None:
        with self.connect() as conn:
            conn.executescript(
                """
                CREATE TABLE Learners (
                    LearnerId TEXT PRIMARY KEY,
                    FullName  TEXT NOT NULL,
                    Email     TEXT NOT NULL UNIQUE
                );
                CREATE TABLE Courses (
                    CourseCode   TEXT PRIMARY KEY,
                    Title        TEXT NOT NULL,
                    TotalModules INTEGER NOT NULL
                );
                CREATE TABLE Enrolments (
                    LearnerId        TEXT NOT NULL,
                    CourseCode       TEXT NOT NULL,
                    CompletedModules INTEGER NOT NULL,
                    Status           TEXT NOT NULL
                );
                CREATE VIEW vw_learner_progress AS
                SELECT
                    l.LearnerId, l.FullName, l.Email, c.CourseCode, c.Title AS CourseTitle,
                    e.CompletedModules, c.TotalModules,
                    ROUND((e.CompletedModules * 100.0) / c.TotalModules, 2) AS CompletionPct,
                    e.Status
                FROM Enrolments e
                JOIN Learners l ON e.LearnerId = l.LearnerId
                JOIN Courses c  ON e.CourseCode = c.CourseCode;

                INSERT INTO Learners VALUES
                    ('LRN-001', 'Aarav Nair', 'aarav.nair@example.com'),
                    ('LRN-002', 'Meera Krishnan', 'meera.k@example.com'),
                    ('LRN-003', 'Rohan Pillai', 'rohan.pillai@example.com');
                INSERT INTO Courses VALUES
                    ('PY-201', 'Concurrent Python & Data Access', 10),
                    ('DB-301', 'Hybrid SQL & NoSQL Architecture', 8);
                INSERT INTO Enrolments VALUES
                    ('LRN-001', 'PY-201', 8, 'ACTIVE'),
                    ('LRN-001', 'DB-301', 8, 'COMPLETED'),
                    ('LRN-002', 'PY-201', 5, 'ACTIVE'),
                    ('LRN-003', 'DB-301', 3, 'ACTIVE');
                """
            )

    def get_learner_progress(self, learner_id: str) -> list[LearnerProgressRow]:
        with self.connect() as conn:
            rows = conn.execute(
                """
                SELECT LearnerId, FullName, Email, CourseCode, CourseTitle,
                       CompletedModules, TotalModules, CompletionPct, Status
                FROM vw_learner_progress
                WHERE LearnerId = ?
                ORDER BY CourseCode;
                """,
                (learner_id,),
            ).fetchall()
            return [
                LearnerProgressRow(
                    learner_id=r[0],
                    full_name=r[1],
                    email=r[2],
                    course_code=r[3],
                    course_title=r[4],
                    completed_modules=int(r[5]),
                    total_modules=int(r[6]),
                    completion_pct=float(r[7]),
                    status=r[8],
                )
                for r in rows
            ]


class InMemoryCollection:
    """Simulates pymongo Collection semantics (insert_one, find projection, update_one, delete_one, create_index)."""

    def __init__(self, simulated_io_latency_sec: float = 0.0) -> None:
        self._docs: list[dict[str, Any]] = []
        self._seq = 1
        self._unique_fields: list[str] = []
        self._indexes: dict[str, dict[str, Any]] = {}
        self.simulated_io_latency_sec = simulated_io_latency_sec

    def create_index(self, keys: list[tuple[str, int]], **kwargs: Any) -> str:
        name = kwargs.get("name", "_".join(k for k, _ in keys))
        self._indexes[name] = {"keys": keys, **kwargs}
        if kwargs.get("unique") and len(keys) == 1:
            self._unique_fields.append(keys[0][0])
        return name

    def insert_one(self, doc: dict[str, Any]) -> Any:
        if self.simulated_io_latency_sec > 0:
            time.sleep(self.simulated_io_latency_sec)
        for ufield in self._unique_fields:
            if ufield in doc and any(existing.get(ufield) == doc[ufield] for existing in self._docs):
                raise ValueError(f"E11000 duplicate key error collection: uq_{ufield} dup key: {{{ufield}: {doc[ufield]!r}}}")
        stored = {"_id": f"675f{self._seq:020x}", **doc}
        self._seq += 1
        self._docs.append(stored)

        class _InsertRes:
            inserted_id = stored["_id"]

        return _InsertRes()

    def find(self, query_filter: dict[str, Any], projection: dict[str, int] | None = None) -> list[dict[str, Any]]:
        if self.simulated_io_latency_sec > 0:
            time.sleep(self.simulated_io_latency_sec)
        matched = [
            d for d in self._docs
            if all(d.get(k) == v for k, v in query_filter.items())
        ]
        if not projection:
            return [dict(d) for d in matched]
        include_keys = {k for k, flag in projection.items() if flag == 1}
        out: list[dict[str, Any]] = []
        for d in matched:
            projected = {k: d[k] for k in include_keys if k in d}
            if projection.get("_id", 1) == 1 and "_id" in d:
                projected["_id"] = d["_id"]
            out.append(projected)
        return out

    def update_one(self, query_filter: dict[str, Any], update_doc: dict[str, Any]) -> Any:
        modified = 0
        for d in self._docs:
            if all(d.get(k) == v for k, v in query_filter.items()):
                if "$set" in update_doc:
                    d.update(update_doc["$set"])
                modified = 1
                break

        class _UpdateRes:
            modified_count = modified

        return _UpdateRes()

    def delete_one(self, query_filter: dict[str, Any]) -> Any:
        deleted = 0
        for idx, d in enumerate(self._docs):
            if all(d.get(k) == v for k, v in query_filter.items()):
                self._docs.pop(idx)
                deleted = 1
                break

        class _DeleteRes:
            deleted_count = deleted

        return _DeleteRes()


class InMemoryMongoClient:
    def __init__(self, simulated_io_latency_sec: float = 0.0) -> None:
        self._dbs: dict[str, dict[str, InMemoryCollection]] = {}
        self.simulated_io_latency_sec = simulated_io_latency_sec

    def __getitem__(self, db_name: str) -> dict[str, InMemoryCollection]:
        if db_name not in self._dbs:
            self._dbs[db_name] = {
                "learner_feedback": InMemoryCollection(self.simulated_io_latency_sec),
                "learner_activity_logs": InMemoryCollection(0.0),
            }
        return self._dbs[db_name]


def run_sample() -> None:
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tmp:
        db_path = tmp.name

    try:
        sql_adapter = LocalSQLProgressAdapter(db_path)
        mongo_client = InMemoryMongoClient(simulated_io_latency_sec=0.015)  # 15ms simulated network RTT
        feedback_repo = FeedbackRepository(
            mongo_uri="mongodb://admin:TopSecretPass@localhost:27017/",
            client=mongo_client,
        )
        profile_service = LearnerProfileService(learner_dao=sql_adapter, feedback_repo=feedback_repo)

        print("=== TASK 1: FeedbackRepository CRUD (insert_one, find, update_one, delete_one) ===")
        id1 = feedback_repo.insert_feedback("LRN-001", "PY-201", 5, "Great hands-on pyodbc exercises!", ["pyodbc", "clear"])
        id2 = feedback_repo.insert_feedback("LRN-001", "DB-301", 4, "Helpful SQL vs NoSQL comparison.", ["mongodb"])
        id3 = feedback_repo.insert_feedback("LRN-002", "PY-201", 3, "Temporary note to delete.", ["draft"])
        print(f"Inserted feedback IDs: {id1}, {id2}, {id3}")

        found = feedback_repo.find_feedback("LRN-001", include_id=False)
        print("Find LRN-001 (projected without _id):", found)

        mod_count = feedback_repo.update_feedback_comment(
            "LRN-001", "DB-301", new_rating=5, new_comment="Excellent SQL vs MongoDB hybrid lab!"
        )
        print(f"Updated LRN-001/DB-301 modified_count={mod_count} ->", feedback_repo.find_feedback("LRN-001", "DB-301"))

        del_count = feedback_repo.delete_feedback("LRN-002", "PY-201")
        print(f"Deleted LRN-002/PY-201 deleted_count={del_count} -> remaining for LRN-002:", feedback_repo.find_feedback("LRN-002"))

        print("\n=== TASK 2: Combine SQL Server vw_learner_progress + MongoDB Feedback ===")
        combined_profile = profile_service.get_combined_learner_profile("LRN-001")
        print(f"Learner: {combined_profile['full_name']} ({combined_profile['learner_id']}) | Email: {combined_profile['email']}")
        for enr in combined_profile["enrolments"]:
            print(
                f"  Course {enr['course_code']} ({enr['course_title']}): "
                f"{enr['completed_modules']}/{enr['total_modules']} ({enr['completion_pct']}%) "
                f"| status={enr['status']} | feedback={enr['feedback']}"
            )

        print("\n=== TASK 3: Unique Index & TTL Index on learner_activity_logs ===")
        created_indexes = feedback_repo.ensure_activity_indexes(ttl_seconds=2_592_000)  # 30 days
        print("Created Indexes:", created_indexes)
        feedback_repo.activity_col.insert_one(
            {
                "event_id": "EVT-9001",
                "learner_id": "LRN-001",
                "action": "MODULE_COMPLETED",
                "created_at": datetime.now(timezone.utc),
            }
        )
        print("Inserted activity log EVT-9001 successfully.")
        try:
            feedback_repo.activity_col.insert_one(
                {
                    "event_id": "EVT-9001",
                    "learner_id": "LRN-001",
                    "action": "MODULE_COMPLETED",
                    "created_at": datetime.now(timezone.utc),
                }
            )
        except ValueError as dup_err:
            print(f"Duplicate Event Rejected by Unique Index: {dup_err}")

        print("\n=== TASK 4: Concurrent Feedback Load for 50 Learners via ThreadPoolExecutor ===")
        fifty_learners = [f"LRN-{i:03d}" for i in range(101, 151)]
        for lid in fifty_learners:
            feedback_repo.insert_feedback(lid, "PY-201", 5, f"Feedback from {lid}")

        # Sequential baseline (50 x ~15ms RTT)
        t_seq_start = time.perf_counter()
        seq_map = {lid: feedback_repo.find_feedback(lid) for lid in fifty_learners}
        seq_elapsed = time.perf_counter() - t_seq_start

        # Concurrent ThreadPoolExecutor (10 workers)
        conc_map, conc_elapsed = profile_service.load_feedback_for_many_learners_concurrently(
            fifty_learners, max_workers=10
        )
        speedup = seq_elapsed / conc_elapsed
        print(f"Learners queried       : {len(fifty_learners)} (verified={len(seq_map) == len(conc_map) == 50})")
        print(f"Sequential time        : {seq_elapsed:.4f}s")
        print(f"ThreadPool (10 workers): {conc_elapsed:.4f}s (Speedup: {speedup:.2f}x)")

        print("\n=== TASK 5: Connection Failure/Timeout Retries & Secret Redaction ===")
        raw_sql_secret = "DRIVER={ODBC Driver 18 for SQL Server};SERVER=db.prod.local;UID=sa;PWD=UltraSecret99!;"
        raw_mongo_secret = "mongodb://svc_user:MongoSecret42@mongo.prod.local:27017/learning_platform"
        print("Redacted SQL Conn Str :", redact_connection_secrets(raw_sql_secret))
        print("Redacted Mongo URI    :", redact_connection_secrets(raw_mongo_secret))

        attempt_counter = {"count": 0}

        def flaky_db_call() -> str:
            attempt_counter["count"] += 1
            if attempt_counter["count"] < 3:
                raise TimeoutError("Simulated socket read timeout")
            return "Connected on attempt 3!"

        recovered = execute_with_retry(
            flaky_db_call,
            service_name="HybridStore.health_check",
            target_endpoint=raw_mongo_secret,
            max_attempts=3,
            base_delay_sec=0.05,
            retryable_exceptions=(TimeoutError,),
        )
        print("Transient timeout recovery result:", recovered)

        def permanently_down_call() -> str:
            raise ConnectionRefusedError("TCP connection refused on port 1433")

        try:
            execute_with_retry(
                permanently_down_call,
                service_name="SQLServer.connect",
                target_endpoint=raw_sql_secret,
                max_attempts=3,
                base_delay_sec=0.05,
                retryable_exceptions=(ConnectionRefusedError,),
            )
        except PersistenceConnectionError as clear_err:
            print(f"Clear Exception Raised (no password leaked): {clear_err}")
    finally:
        if os.path.exists(db_path):
            os.remove(db_path)


if __name__ == "__main__":
    if os.getenv("USE_LIVE_DATABASES") == "1":
        dao = LearnerDAO()
        repo = FeedbackRepository()
        repo.ensure_activity_indexes()
        svc = LearnerProfileService(dao, repo)
        print(svc.get_combined_learner_profile("LRN-001"))
    else:
        run_sample()
