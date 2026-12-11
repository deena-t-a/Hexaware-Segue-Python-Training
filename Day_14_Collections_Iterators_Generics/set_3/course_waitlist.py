from __future__ import annotations

from dataclasses import dataclass, field
from functools import total_ordering
import heapq
from typing import Iterator

MANDATORY_PREREQUISITES: frozenset[str] = frozenset(
    {"PY-101", "SQL-101", "GIT-101"}
)


@total_ordering
@dataclass(frozen=True)
class LearnerRegistration:
    learner_id: str
    name: str
    course: str
    score: float
    seniority_level: int          # Higher means more senior (e.g., 3=Senior, 2=Mid, 1=Junior)
    registration_seq: int         # Lower means earlier registration (1, 2, 3, ...)
    completed_courses: frozenset[str] = field(default_factory=frozenset)

    def has_prerequisites(self, required: frozenset[str] = MANDATORY_PREREQUISITES) -> bool:
        """Check eligibility using frozenset subset/difference set operations."""
        return required.issubset(self.completed_courses)

    def missing_prerequisites(self, required: frozenset[str] = MANDATORY_PREREQUISITES) -> set[str]:
        """Return any missing mandatory prerequisite course codes."""
        return set(required - self.completed_courses)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, LearnerRegistration):
            return NotImplemented
        # Comparator-style natural order: course asc, score desc, name asc, learner_id asc
        return (self.course, -self.score, self.name, self.learner_id) == (
            other.course,
            -other.score,
            other.name,
            other.learner_id,
        )

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, LearnerRegistration):
            return NotImplemented
        return (self.course, -self.score, self.name, self.learner_id) < (
            other.course,
            -other.score,
            other.name,
            other.learner_id,
        )


def deduplicate_registrations(
    registrations: list[LearnerRegistration],
) -> tuple[list[LearnerRegistration], int]:
    """Remove duplicate registrations using a set and report how many were removed."""
    unique_set: set[LearnerRegistration] = set(registrations)
    removed_count: int = len(registrations) - len(unique_set)
    seen: set[LearnerRegistration] = set()
    unique_list: list[LearnerRegistration] = []
    for reg in registrations:
        if reg not in seen:
            seen.add(reg)
            unique_list.append(reg)
    return unique_list, removed_count


class CourseWaitlist:
    """Min-heap waitlist promoting higher seniority and earlier registration sequence first."""

    def __init__(self) -> None:
        # Tuple stored in heap: (-seniority_level, registration_seq, learner_id, learner)
        self._heap: list[tuple[int, int, str, LearnerRegistration]] = []

    def enqueue(self, learner: LearnerRegistration) -> None:
        priority_tuple = (
            -learner.seniority_level,
            learner.registration_seq,
            learner.learner_id,
            learner,
        )
        heapq.heappush(self._heap, priority_tuple)

    def promote_next(self) -> LearnerRegistration | None:
        if not self._heap:
            return None
        _, _, _, learner = heapq.heappop(self._heap)
        return learner

    def __len__(self) -> int:
        return len(self._heap)


def sort_by_key_function(learners: list[LearnerRegistration]) -> list[LearnerRegistration]:
    """Sort roster by course asc, score desc, and name asc using a key function."""
    return sorted(
        learners,
        key=lambda item: (item.course, -item.score, item.name),
    )


def sort_by_comparator_total_ordering(
    learners: list[LearnerRegistration],
) -> list[LearnerRegistration]:
    """Sort roster using LearnerRegistration's @total_ordering comparison methods."""
    return sorted(learners)


def batch_iterator(
    learners: list[LearnerRegistration], batch_size: int
) -> Iterator[list[LearnerRegistration]]:
    """Generator-based iterator yielding learners one batch at a time lazily."""
    if batch_size <= 0:
        raise ValueError("batch_size must be positive.")
    for start in range(0, len(learners), batch_size):
        yield learners[start : start + batch_size]


def get_sample_data() -> list[LearnerRegistration]:
    """Return sample registrations including duplicates, varied seniority, and prereq states."""
    base_items = [
        LearnerRegistration(
            "L-101", "Aarav Sharma", "Cloud-201", 88.5,
            seniority_level=2, registration_seq=3,
            completed_courses=frozenset({"PY-101", "SQL-101", "GIT-101", "NET-102"}),
        ),
        LearnerRegistration(
            "L-102", "Diya Nair", "Cloud-201", 94.0,
            seniority_level=3, registration_seq=5,
            completed_courses=frozenset({"PY-101", "SQL-101", "GIT-101"}),
        ),
        LearnerRegistration(
            "L-103", "Kabir Mehta", "Data-301", 79.0,
            seniority_level=3, registration_seq=2,
            completed_courses=frozenset({"PY-101", "SQL-101"}),  # Missing GIT-101
        ),
        LearnerRegistration(
            "L-104", "Ananya Iyer", "Data-301", 91.5,
            seniority_level=1, registration_seq=1,
            completed_courses=frozenset({"PY-101", "SQL-101", "GIT-101"}),
        ),
        LearnerRegistration(
            "L-105", "Rohan Verma", "Cloud-201", 88.5,
            seniority_level=2, registration_seq=1,
            completed_courses=frozenset({"PY-101", "SQL-101", "GIT-101"}),
        ),
        LearnerRegistration(
            "L-106", "Sneha Rao", "Data-301", 91.5,
            seniority_level=2, registration_seq=4,
            completed_courses=frozenset({"PY-101", "GIT-101"}),  # Missing SQL-101
        ),
        LearnerRegistration(
            "L-107", "Vikram Joshi", "Cloud-201", 76.0,
            seniority_level=1, registration_seq=6,
            completed_courses=frozenset({"PY-101", "SQL-101", "GIT-101"}),
        ),
    ]
    return base_items + [base_items[0], base_items[2]]


def run_demo() -> None:
    raw_registrations = get_sample_data()
    print(f"Total raw registrations received: {len(raw_registrations)}")

    unique_learners, removed_count = deduplicate_registrations(raw_registrations)
    print(f"Duplicates removed: {removed_count} | Unique learners remaining: {len(unique_learners)}")

    print(f"\nMandatory prerequisites: {sorted(MANDATORY_PREREQUISITES)}")
    eligible_learners: list[LearnerRegistration] = []
    for learner in unique_learners:
        if learner.has_prerequisites():
            eligible_learners.append(learner)
            print(f"  [ELIGIBLE]   {learner.learner_id} - {learner.name} ({learner.course})")
        else:
            missing = sorted(learner.missing_prerequisites())
            print(f"  [INELIGIBLE] {learner.learner_id} - {learner.name} ({learner.course}) -> missing {missing}")

    waitlist = CourseWaitlist()
    for learner in eligible_learners:
        waitlist.enqueue(learner)

    print("\n--- Waitlist Promotion Order (heapq: seniority desc, seq asc) ---")
    promoted_roster: list[LearnerRegistration] = []
    rank = 1
    while len(waitlist) > 0:
        promoted = waitlist.promote_next()
        if promoted is not None:
            promoted_roster.append(promoted)
            print(
                f"  #{rank} Promoted: {promoted.learner_id} - {promoted.name:<15} "
                f"| course={promoted.course:<10} | seniority={promoted.seniority_level} | seq={promoted.registration_seq}"
            )
            rank += 1

    by_key = sort_by_key_function(promoted_roster)
    by_comparator = sort_by_comparator_total_ordering(promoted_roster)

    print("\n--- Final Roster Sorted by Key Function (course asc, score desc, name asc) ---")
    for item in by_key:
        print(f"  {item.course:<10} | score={item.score:>5.1f} | {item.name:<15} ({item.learner_id})")

    print("\n--- Final Roster Sorted via Comparator (@total_ordering) ---")
    for item in by_comparator:
        print(f"  {item.course:<10} | score={item.score:>5.1f} | {item.name:<15} ({item.learner_id})")

    print(f"\nKey-function sort matches @total_ordering sort: {by_key == by_comparator}")

    print("\n--- Lazy Batch Iterator (batch_size=2) ---")
    for batch_num, batch in enumerate(batch_iterator(by_key, batch_size=2), start=1):
        names = [f"{x.learner_id}:{x.name}" for x in batch]
        print(f"  Batch {batch_num} ({len(batch)}): {names}")


if __name__ == "__main__":
    run_demo()