from dataclasses import dataclass
from typing import ClassVar


# ---------------------------------------------------------
# TASK 1: LEARNER CLASS
# ---------------------------------------------------------

class Learner:
    def __init__(self, learner_id: str, name: str) -> None:
        learner_id = learner_id.strip().upper()

        if not self.is_valid_learner_id(learner_id):
            raise ValueError(f"Invalid learner ID: {learner_id}")

        self.learner_id = learner_id
        self.name = name.strip()

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Learner):
            return NotImplemented

        return self.learner_id == other.learner_id

    def __hash__(self) -> int:
        return hash(self.learner_id)

    def __str__(self) -> str:
        return f"{self.learner_id} - {self.name}"

    def __repr__(self) -> str:
        return (
            f"Learner(learner_id={self.learner_id!r}, "
            f"name={self.name!r})"
        )

    # -----------------------------------------------------
    # TASK 5: STATIC METHOD
    # -----------------------------------------------------

    @staticmethod
    def is_valid_learner_id(learner_id: str) -> bool:
        """
        Valid format: L followed by exactly three digits.
        Examples: L101, L205
        """
        learner_id = learner_id.strip().upper()

        return (
            len(learner_id) == 4
            and learner_id.startswith("L")
            and learner_id[1:].isdigit()
        )

    # -----------------------------------------------------
    # TASK 5: CLASS METHOD
    # -----------------------------------------------------

    @classmethod
    def from_dictionary(cls, data: dict[str, str]) -> "Learner":
        """Create a Learner object from a dictionary."""

        return cls(
            learner_id=data["learner_id"],
            name=data["name"]
        )


# ---------------------------------------------------------
# TASK 1: COURSE CLASS
# ---------------------------------------------------------

class Course:
    def __init__(self, course_code: str, course_name: str) -> None:
        self.course_code = course_code.strip().upper()
        self.course_name = course_name.strip()

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Course):
            return NotImplemented

        return self.course_code == other.course_code

    def __hash__(self) -> int:
        return hash(self.course_code)

    def __str__(self) -> str:
        return f"{self.course_code} - {self.course_name}"

    def __repr__(self) -> str:
        return (
            f"Course(course_code={self.course_code!r}, "
            f"course_name={self.course_name!r})"
        )


# ---------------------------------------------------------
# TASK 4: IMMUTABLE ATTENDANCE RECORD
# ---------------------------------------------------------

@dataclass(frozen=True)
class AttendanceRecord:
    learner_id: str
    learner_name: str
    attendance_date: str
    status: str

    def __post_init__(self) -> None:
        object.__setattr__(
            self, "learner_id", self.learner_id.strip().upper()
        )
        object.__setattr__(
            self, "learner_name", self.learner_name.strip()
        )
        object.__setattr__(
            self, "attendance_date", self.attendance_date.strip()
        )
        object.__setattr__(
            self, "status", self.status.strip().upper()
        )


# ---------------------------------------------------------
# ATTENDANCE REPORT GENERATOR
# ---------------------------------------------------------

class AttendanceReport:
    TITLE: ClassVar[str] = "TRAINING DEPARTMENT - ATTENDANCE REPORT"

    def __init__(
        self,
        course: Course,
        records: list[AttendanceRecord]
    ) -> None:
        self.course = course
        self.records = records

    def generate_report(self) -> str:
        total = len(self.records)
        present = sum(
            1 for record in self.records
            if record.status == "P"
        )
        absent = sum(
            1 for record in self.records
            if record.status == "A"
        )

        percentage = (present / total * 100) if total else 0.0

        lines = []

        # String API: center()
        lines.append(self.TITLE.center(85, "="))
        lines.append("")
        lines.append(f"Course: {self.course}")
        lines.append("")

        # String API: ljust() and rjust()
        header = (
            "LEARNER ID".ljust(15)
            + "LEARNER NAME".ljust(25)
            + "DATE".ljust(18)
            + "STATUS".rjust(10)
        )

        lines.append(header)
        lines.append("-" * 68)

        for record in self.records:
            row = (
                record.learner_id.ljust(15)
                + record.learner_name.ljust(25)
                + record.attendance_date.ljust(18)
                + record.status.rjust(10)
            )
            lines.append(row)

        lines.append("-" * 68)
        lines.append(f"Total Learners : {total}")
        lines.append(f"Present        : {present}")
        lines.append(f"Absent         : {absent}")

        # String API: format()
        lines.append(
            "Attendance %  : {:>7.2f}%".format(percentage)
        )

        lines.append("=" * 85)

        return "\n".join(lines)


# ---------------------------------------------------------
# TASK 3: PARSE AND VALIDATE ATTENDANCE LINES
# ---------------------------------------------------------

def parse_attendance_line(
    line: str
) -> AttendanceRecord:
    """
    Expected format:
    L101|Asha|2024-03-01|P

    Status:
    P = Present
    A = Absent
    """

    parts = line.strip().split("|")

    if len(parts) != 4:
        raise ValueError("Expected exactly four fields")

    learner_id, name, attendance_date, status = [
        part.strip() for part in parts
    ]

    if not Learner.is_valid_learner_id(learner_id):
        raise ValueError("Invalid learner ID")

    if not name:
        raise ValueError("Learner name cannot be empty")

    # Validate date using the standard date parser
    from datetime import date

    try:
        parsed_date = date.fromisoformat(attendance_date)
    except ValueError:
        raise ValueError("Invalid date; expected YYYY-MM-DD")

    if parsed_date.isoformat() != attendance_date:
        raise ValueError("Date must use YYYY-MM-DD format")

    if status.upper() not in ("P", "A"):
        raise ValueError("Status must be P or A")

    return AttendanceRecord(
        learner_id,
        name,
        attendance_date,
        status
    )


def process_attendance_lines(
    input_lines: list[str]
) -> tuple[list[AttendanceRecord], list[str]]:
    valid_records = []
    malformed_lines = []

    for line_number, line in enumerate(input_lines, start=1):
        try:
            record = parse_attendance_line(line)
            valid_records.append(record)

        except ValueError as error:
            malformed_lines.append(
                f"Line {line_number}: {line!r} -> {error}"
            )

    return valid_records, malformed_lines


# ---------------------------------------------------------
# MAIN PROGRAM
# ---------------------------------------------------------

def main() -> None:

    print("=" * 85)
    print("ATTENDANCE REPORT GENERATOR")
    print("=" * 85)

    # Create learners
    learner1 = Learner("L101", "Asha")
    learner2 = Learner("L102", "Ravi")
    learner3 = Learner("L103", "Meena")

    # Create a learner using classmethod
    learner_data = {
        "learner_id": "L104",
        "name": "Arjun"
    }

    learner4 = Learner.from_dictionary(learner_data)

    learners = [learner1, learner2, learner3, learner4]

    print("\nLEARNER DETAILS")
    for learner in learners:
        print(learner)

    # Demonstrate static method
    print("\nLEARNER ID VALIDATION")
    print("L101:", Learner.is_valid_learner_id("L101"))
    print("ABC1:", Learner.is_valid_learner_id("ABC1"))

    # Create courses
    python_course = Course("PY101", "Python Programming")
    duplicate_course = Course("PY101", "Python Programming - Batch 2")
    web_course = Course("WD101", "Web Development")

    # Use Learner and Course objects as dictionary keys
    attendance_by_learner = {
        learner1: 90.0,
        learner2: 85.0,
        learner3: 95.0
    }

    attendance_by_course = {
        python_course: 90,
        duplicate_course: 88,
        web_course: 92
    }

    print("\nDICTIONARY KEY DEMONSTRATION")
    print("Learner dictionary entries:", len(attendance_by_learner))
    print("Course dictionary entries:", len(attendance_by_course))
    print("Learner lookup using equivalent key:",
          attendance_by_learner[Learner("L101", "Asha Duplicate")])
    print("Course lookup using equivalent key:",
          attendance_by_course[Course("PY101", "Another Name")])

    # Attendance source lines
    input_lines = [
        "L101|Asha|2024-03-01|P",
        "L102|Ravi|2024-03-01|A",
        "L103|Meena|2024-03-01|P",
        "L104|Arjun|2024-03-01|P",
        "L105|Kiran|2024-03-01|P",
        "L10|Invalid ID|2024-03-01|P",
        "L106|Missing Status|2024-03-01",
        "L107||2024-03-01|P",
        "L108|Wrong Date|2024/03/01|P",
        "L109|Unknown Status|2024-03-01|X"
    ]

    valid_records, malformed_lines = process_attendance_lines(
        input_lines
    )

    # Display valid attendance report
    course = Course("PY101", "Python Programming")

    report = AttendanceReport(course, valid_records)

    print("\n")
    print(report.generate_report())

    # Display malformed lines
    print("\nMALFORMED LINE REPORT")
    print("-" * 85)

    for malformed in malformed_lines:
        print(malformed)

    print(f"\nValid records     : {len(valid_records)}")
    print(f"Malformed records : {len(malformed_lines)}")

    # Demonstrate frozen dataclass immutability
    print("\nIMMUTABLE ATTENDANCE RECORD DEMONSTRATION")
    print("-" * 85)

    sample_record = valid_records[0]
    print("Original record:", sample_record)

    try:
        sample_record.status = "A"
    except AttributeError as error:
        print("Modification rejected:", error)

    print("Record after attempted modification:", sample_record)


if __name__ == "__main__":
    main()
