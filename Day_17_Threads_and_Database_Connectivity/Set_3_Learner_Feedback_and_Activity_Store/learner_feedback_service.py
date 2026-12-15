"""Hybrid Persistence Service: SQL Server (pyodbc) + MongoDB (pymongo) with Retries & Concurrency."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
import logging
import os
import re
import time
from typing import Any, Callable, Iterator, TypeVar

try:
    import pyodbc
except ImportError:  # pragma: no cover
    pyodbc = None  # type: ignore[assignment]

try:
    import pymongo
    from pymongo import MongoClient
    from pymongo.errors import ConnectionFailure, ExecutionTimeout, PyMongoError, ServerSelectionTimeoutError
except ImportError:  # pragma: no cover
    pymongo = None  # type: ignore[assignment]
    MongoClient = None  # type: ignore[assignment]
    ConnectionFailure = Exception  # type: ignore[assignment,misc]
    ExecutionTimeout = Exception  # type: ignore[assignment,misc]
    PyMongoError = Exception  # type: ignore[assignment,misc]
    ServerSelectionTimeoutError = Exception  # type: ignore[assignment,misc]


T = TypeVar("T")

logger = logging.getLogger("learner_platform")
if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s"))
    logger.addHandler(handler)
logger.setLevel(logging.INFO)


DEFAULT_SQL_CONN_STR = os.getenv(
    "SQLSERVER_CONN_STR",
    "DRIVER={ODBC Driver 18 for SQL Server};"
    "SERVER=localhost,1433;"
    "DATABASE=LearningPlatformDB;"
    "UID=sa;"
    "PWD=YourStrong!Passw0rd;"
    "TrustServerCertificate=yes;",
)

DEFAULT_MONGO_URI = os.getenv(
    "MONGO_URI",
    "mongodb://app_user:SuperSecretPass123@localhost:27017/?authSource=admin",
)


# ---------------------------------------------------------------------------
# Task 5: Secret Redaction, Retries, and Clear Domain Exceptions
# ---------------------------------------------------------------------------

class PersistenceConnectionError(RuntimeError):
    """Raised when SQL Server or MongoDB remains unreachable or times out after retries."""


def redact_connection_secrets(conn_string: str) -> str:
    """Strip credentials from ODBC connection strings and MongoDB URIs before logging."""
    # Redact ODBC PWD=... or Password=...
    redacted = re.sub(r"(?i)(PWD|PASSWORD)\s*=\s*[^;]+", r"\1=***REDACTED***", conn_string)
    # Redact MongoDB URI credentials mongodb://user:pass@host -> mongodb://user:***REDACTED***@host
    redacted = re.sub(r"(mongodb(?:\+srv)?://[^:/?#\s]+):([^@\s]+)@", r"\1:***REDACTED***@", redacted)
    return redacted


def execute_with_retry(
    operation: Callable[[], T],
    *,
    service_name: str,
    target_endpoint: str,
    max_attempts: int = 3,
    base_delay_sec: float = 0.25,
    retryable_exceptions: tuple[type[BaseException], ...] = (Exception,),
) -> T:
    """Retry transient connection/timeout failures with exponential backoff and safe logging."""
    safe_target = redact_connection_secrets(target_endpoint)
    last_exc: BaseException | None = None

    for attempt in range(1, max_attempts + 1):
        try:
            return operation()
        except retryable_exceptions as exc:
            last_exc = exc
            logger.warning(
                "%s transient failure on attempt %d/%d (target=%s): %s",
                service_name,
                attempt,
                max_attempts,
                safe_target,
                type(exc).__name__,
            )
            if attempt < max_attempts:
                time.sleep(base_delay_sec * (2 ** (attempt - 1)))

    raise PersistenceConnectionError(
        f"{service_name} failed after {max_attempts} attempts against '{safe_target}'. "
        f"Last error ({type(last_exc).__name__}): {last_exc}"
    ) from last_exc


# ---------------------------------------------------------------------------
# Task 1 & Task 3: MongoDB FeedbackRepository + Unique & TTL Indexes
# ---------------------------------------------------------------------------

class FeedbackRepository:
    """MongoDB repository managing learner feedback and indexed activity logs."""

    def __init__(
        self,
        mongo_uri: str = DEFAULT_MONGO_URI,
        db_name: str = "learning_platform",
        timeout_ms: int = 2000,
        client: Any | None = None,
    ) -> None:
        self.mongo_uri = mongo_uri
        self.db_name = db_name
        self.timeout_ms = timeout_ms
        if client is not None:
            self.client = client
        else:
            if MongoClient is None:
                raise RuntimeError("pymongo is not installed. Run: pip install pymongo")
            self.client = MongoClient(
                mongo_uri,
                serverSelectionTimeoutMS=timeout_ms,
                connectTimeoutMS=timeout_ms,
                socketTimeoutMS=timeout_ms,
            )
        self.db = self.client[db_name]
        self.feedback_col = self.db["learner_feedback"]
        self.activity_col = self.db["learner_activity_logs"]

    def ensure_activity_indexes(self, ttl_seconds: int = 30 * 24 * 3600) -> dict[str, str]:
        """Task 3: Create a unique index and a TTL index on the activity log collection."""
        def _create() -> dict[str, str]:
            # 1. Unique index on event_id (or learner_id + session_id + event_seq) prevents duplicate log ingestion
            unique_idx = self.activity_col.create_index(
                [("event_id", 1)],
                unique=True,
                name="uq_activity_event_id",
            )
            # 2. TTL index on created_at automatically purges stale activity logs after ttl_seconds
            ttl_idx = self.activity_col.create_index(
                [("created_at", 1)],
                expireAfterSeconds=ttl_seconds,
                name="ttl_activity_created_at",
            )
            return {"unique_index": unique_idx, "ttl_index": ttl_idx}

        return execute_with_retry(
            _create,
            service_name="MongoDB.ensure_activity_indexes",
            target_endpoint=self.mongo_uri,
            retryable_exceptions=(ConnectionFailure, ServerSelectionTimeoutError, ExecutionTimeout, PyMongoError),
        )

    def insert_feedback(
        self,
        learner_id: str,
        course_code: str,
        rating: int,
        comment: str,
        tags: list[str] | None = None,
    ) -> str:
        """Task 1: insert_one into learner_feedback."""
        doc = {
            "learner_id": learner_id,
            "course_code": course_code,
            "rating": rating,
            "comment": comment,
            "tags": tags or [],
            "submitted_at": datetime.now(timezone.utc),
        }

        def _op() -> str:
            res = self.feedback_col.insert_one(doc)
            return str(res.inserted_id)

        return execute_with_retry(
            _op,
            service_name="MongoDB.insert_one",
            target_endpoint=self.mongo_uri,
            retryable_exceptions=(ConnectionFailure, ServerSelectionTimeoutError, ExecutionTimeout, PyMongoError),
        )

    def find_feedback(
        self,
        learner_id: str,
        course_code: str | None = None,
        include_id: bool = False,
    ) -> list[dict[str, Any]]:
        """Task 1: find with filter and explicit projection."""
        query_filter: dict[str, Any] = {"learner_id": learner_id}
        if course_code is not None:
            query_filter["course_code"] = course_code

        projection: dict[str, int] = {
            "_id": 1 if include_id else 0,
            "learner_id": 1,
            "course_code": 1,
            "rating": 1,
            "comment": 1,
            "tags": 1,
        }

        def _op() -> list[dict[str, Any]]:
            cursor = self.feedback_col.find(query_filter, projection)
            return list(cursor)

        return execute_with_retry(
            _op,
            service_name="MongoDB.find",
            target_endpoint=self.mongo_uri,
            retryable_exceptions=(ConnectionFailure, ServerSelectionTimeoutError, ExecutionTimeout, PyMongoError),
        )

    def update_feedback_comment(
        self, learner_id: str, course_code: str, new_rating: int, new_comment: str
    ) -> int:
        """Task 1: update_one with $set."""
        def _op() -> int:
            res = self.feedback_col.update_one(
                {"learner_id": learner_id, "course_code": course_code},
                {
                    "$set": {
                        "rating": new_rating,
                        "comment": new_comment,
                        "updated_at": datetime.now(timezone.utc),
                    }
                },
            )
            return int(res.modified_count)

        return execute_with_retry(
            _op,
            service_name="MongoDB.update_one",
            target_endpoint=self.mongo_uri,
            retryable_exceptions=(ConnectionFailure, ServerSelectionTimeoutError, ExecutionTimeout, PyMongoError),
        )

    def delete_feedback(self, learner_id: str, course_code: str) -> int:
        """Task 1: delete_one."""
        def _op() -> int:
            res = self.feedback_col.delete_one(
                {"learner_id": learner_id, "course_code": course_code}
            )
            return int(res.deleted_count)

        return execute_with_retry(
            _op,
            service_name="MongoDB.delete_one",
            target_endpoint=self.mongo_uri,
            retryable_exceptions=(ConnectionFailure, ServerSelectionTimeoutError, ExecutionTimeout, PyMongoError),
        )


# ---------------------------------------------------------------------------
# Task 2 & Task 4: SQL Server LearnerDAO + Hybrid Service + Concurrent Loader
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class LearnerProgressRow:
    learner_id: str
    full_name: str
    email: str
    course_code: str
    course_title: str
    completed_modules: int
    total_modules: int
    completion_pct: float
    status: str


@contextmanager
def open_sql_connection(conn_str: str = DEFAULT_SQL_CONN_STR, timeout_sec: int = 3) -> Iterator[Any]:
    if pyodbc is None:
        raise RuntimeError("pyodbc is not installed. Run: pip install pyodbc")
    conn = pyodbc.connect(conn_str, timeout=timeout_sec, autocommit=True)
    try:
        yield conn
    finally:
        conn.close()


class LearnerDAO:
    """Task 2: pyodbc DAO reading the dbo.vw_learner_progress SQL Server view."""

    def __init__(self, conn_str: str = DEFAULT_SQL_CONN_STR, timeout_sec: int = 3) -> None:
        self.conn_str = conn_str
        self.timeout_sec = timeout_sec

    def get_learner_progress(self, learner_id: str) -> list[LearnerProgressRow]:
        sql = """
            SELECT
                LearnerId, FullName, Email, CourseCode, CourseTitle,
                CompletedModules, TotalModules, CompletionPct, Status
            FROM dbo.vw_learner_progress
            WHERE LearnerId = ?
            ORDER BY CourseCode;
        """

        def _query() -> list[LearnerProgressRow]:
            with open_sql_connection(self.conn_str, timeout_sec=self.timeout_sec) as conn:
                cur = conn.cursor()
                cur.execute(sql, (learner_id,))
                rows = cur.fetchall()
                return [
                    LearnerProgressRow(
                        learner_id=str(r[0]),
                        full_name=str(r[1]),
                        email=str(r[2]),
                        course_code=str(r[3]),
                        course_title=str(r[4]),
                        completed_modules=int(r[5]),
                        total_modules=int(r[6]),
                        completion_pct=float(r[7]),
                        status=str(r[8]),
                    )
                    for r in rows
                ]

        retryable = (pyodbc.Error,) if pyodbc is not None else (Exception,)
        return execute_with_retry(
            _query,
            service_name="SQLServer.get_learner_progress",
            target_endpoint=self.conn_str,
            retryable_exceptions=retryable,
        )


class LearnerProfileService:
    """Combines relational SQL Server progress rows with document-oriented MongoDB feedback."""

    def __init__(self, learner_dao: Any, feedback_repo: FeedbackRepository) -> None:
        self.learner_dao = learner_dao
        self.feedback_repo = feedback_repo

    def get_combined_learner_profile(self, learner_id: str) -> dict[str, Any]:
        """Task 2: Merge SQL vw_learner_progress rows and MongoDB learner_feedback documents."""
        progress_rows = self.learner_dao.get_learner_progress(learner_id)
        feedback_docs = self.feedback_repo.find_feedback(learner_id=learner_id, include_id=False)

        feedback_by_course: dict[str, list[dict[str, Any]]] = {}
        for doc in feedback_docs:
            feedback_by_course.setdefault(doc["course_code"], []).append(doc)

        enrolments: list[dict[str, Any]] = []
        for row in progress_rows:
            enrolments.append(
                {
                    "course_code": row.course_code,
                    "course_title": row.course_title,
                    "completed_modules": row.completed_modules,
                    "total_modules": row.total_modules,
                    "completion_pct": row.completion_pct,
                    "status": row.status,
                    "feedback": feedback_by_course.get(row.course_code, []),
                }
            )

        return {
            "learner_id": learner_id,
            "full_name": progress_rows[0].full_name if progress_rows else None,
            "email": progress_rows[0].email if progress_rows else None,
            "enrolments": enrolments,
            "total_feedback_entries": len(feedback_docs),
        }

    def load_feedback_for_many_learners_concurrently(
        self, learner_ids: list[str], max_workers: int = 10
    ) -> tuple[dict[str, list[dict[str, Any]]], float]:
        """Task 4: Fetch feedback for N learners concurrently using ThreadPoolExecutor."""
        t0 = time.perf_counter()
        results: dict[str, list[dict[str, Any]]] = {}

        with ThreadPoolExecutor(max_workers=max_workers, thread_name_prefix="FeedbackReader") as pool:
            future_map = {
                pool.submit(self.feedback_repo.find_feedback, lid): lid
                for lid in learner_ids
            }
            for fut in as_completed(future_map):
                lid = future_map[fut]
                results[lid] = fut.result()

        elapsed = time.perf_counter() - t0
        return results, elapsed
