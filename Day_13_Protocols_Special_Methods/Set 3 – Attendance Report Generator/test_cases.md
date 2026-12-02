
# Test Cases – Attendance Report Generator

## 1. Learner Validation Tests

| Test ID | Learner ID | Learner Name | Expected Result |
|---|---|---|---|
| TC01 | L101 | Asha | Valid learner |
| TC02 | L205 | Ravi | Valid learner |
| TC03 | ABC1 | Meena | Invalid learner ID |
| TC04 | L10 | Arjun | Invalid learner ID |
| TC05 | L1001 | Kiran | Invalid learner ID |
| TC06 | L101 | Asha Duplicate | Equal to learner with ID L101 |

## 2. Course Equality and Dictionary Tests

| Test ID | Course Code | Course Name | Expected Result |
|---|---|---|---|
| TC07 | PY101 | Python Programming | Valid course |
| TC08 | PY101 | Python Programming - Batch 2 | Equal to course with code PY101 |
| TC09 | WD101 | Web Development | Different course from PY101 |

| Test ID | Dictionary Input | Expected Result |
|---|---|---|
| TC10 | Two Learner objects with ID L101 | One dictionary key |
| TC11 | Two Course objects with code PY101 | One dictionary key |
| TC12 | Lookup using an equivalent Learner object | Retrieves the value associated with L101 |
| TC13 | Lookup using an equivalent Course object | Retrieves the value associated with PY101 |

## 3. Attendance Line Parsing Tests

| Test ID | Input Line | Expected Result |
|---|---|---|
| TC14 | `L101\|Asha\|2024-03-01\|P` | Valid record, Present |
| TC15 | `L102\|Ravi\|2024-03-01\|A` | Valid record, Absent |
| TC16 | `L10\|Invalid ID\|2024-03-01\|P` | Invalid learner ID |
| TC17 | `L106\|Missing Status\|2024-03-01` | Malformed: expected four fields |
| TC18 | `L107\|\|2024-03-01\|P` | Malformed: empty learner name |
| TC19 | `L108\|Wrong Date\|2024/03/01\|P` | Malformed: invalid date format |
| TC20 | `L109\|Unknown Status\|2024-03-01\|X` | Malformed: status must be P or A |
| TC21 | `L110\|Extra\|Field\|2024-03-01\|P` | Malformed: too many fields |
| TC22 | `L111\|   \|2024-03-01\|P` | Malformed: empty learner name after stripping spaces |

## 4. Immutable AttendanceRecord Tests

| Test ID | Input / Operation | Expected Result |
|---|---|---|
| TC23 | Create record with L101, Asha, 2024-03-01, P | Record created successfully |
| TC24 | Change `record.status` to A | FrozenInstanceError |
| TC25 | Change `record.learner_name` | FrozenInstanceError |
| TC26 | Display record after attempted modification | Original values remain unchanged |

## 5. Static Method and Class Method Tests

| Test ID | Method | Input | Expected Result |
|---|---|---|---|
| TC27 | `is_valid_learner_id()` | L101 | True |
| TC28 | `is_valid_learner_id()` | ABC1 | False |
| TC29 | `from_dictionary()` | `{"learner_id": "L104", "name": "Arjun"}` | Learner object created |
| TC30 | `from_dictionary()` | `{"learner_id": "L10", "name": "Arjun"}` | ValueError |

## 6. Attendance Report Tests

| Test ID | Input | Expected Result |
|---|---|---|
| TC31 | 5 valid records: 4 present, 1 absent | 80.00% attendance |
| TC32 | 4 present, 0 absent | 100.00% attendance |
| TC33 | 0 present, 5 absent | 0.00% attendance |
| TC34 | Empty attendance record list | 0.00% attendance without division by zero |
| TC35 | Report with learner names and dates | Columns are padded and aligned |

## 7. Overall Validation

| Test ID | Validation | Expected Result |
|---|---|---|
| TC36 | Execute `attendance_report.py` | Program runs without errors |
| TC37 | Check malformed-line report | All invalid lines are identified |
| TC38 | Check dictionary key comparison | Equal objects use the same hash |
| TC39 | Check string formatting | Title is centred and percentage has two decimal places |
| TC40 | Check frozen dataclass | Normal attribute reassignment is rejected |
