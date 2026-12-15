# Booking Service Unit Tests (Set 2)

Unit test suite for a travel booking service that isolates business logic from a database and external payment provider using `unittest.mock` (`Mock`, `MagicMock`, `patch`) and `pytest-mock` (`mocker`).

## Project Structure

```text
.
├── booking_service.py
├── pytest.ini
├── COVERAGE_REPORT.md
├── README.md
└── tests/
    └── test_booking_service.py
Setup
Install test and coverage dependencies:

Bash
pip install pytest pytest-cov pytest-mock
Running Tests & Coverage
Run the test suite with coverage reporting enabled via pytest.ini:

Bash
pytest
Generate an additional HTML coverage report in htmlcov/:

Bash
pytest --cov=booking_service --cov-report=html
Key Behaviors Tested
Booking lifecycle & error paths: Succeeds when within cutoff and seats are available; marks PAYMENT_FAILED on declined charges; wraps DAO exceptions in PersistenceError.

Mock call assertions: Verifies exact arguments with assert_called_once_with and guards against unintended calls with assert_not_called.

Time-dependent cutoff rule: Patches booking_service.datetime.now to enforce the 30-minute advance-booking threshold deterministically.

Parameterised seat checks: Covers zero, negative, exact-match, and insufficient-seat cases.