# Day 18 – Testing Fundamentals, `pytest` and Mocking
## Set 1 – Loan Rules Test Suite

A complete regression test suite protecting a bank's Day 11 loan-eligibility rules engine using `pytest`, fixtures, parametrization, exception assertions, markers, `unittest.mock`, and `pytest-cov`.

---

## Project Structure

```text
day18_loan_rules_test_suite/
├── README.md                 # Setup instructions, architecture overview, and task mapping
├── TEST_DESIGN.md            # Task 1: Complete test-design table (Positive, Negative, Boundary, Edge)
├── COVERAGE_REPORT.md        # Task 4: pytest-cov report (100% coverage) & coverage limitations analysis
├── pytest.ini                # Pytest configuration and registered custom markers (smoke, regression)
├── src/
│   ├── __init__.py
│   └── loan_rules.py         # Day 11 loan-eligibility business logic module (6 core rules)
└── tests/
    ├── __init__.py
    ├── conftest.py           # Task 3: Module-scoped and function-scoped pytest fixtures
    └── test_loan_rules.py    # Tasks 2 & 5: 39 parametrized & standalone tests, raises, mocks, skipif
```

---

## Deliverables Mapping

1. **Test-Design Table (`TEST_DESIGN.md`):** Documents 21 structured test scenarios covering positive, negative, boundary, and edge cases across all six banking rules before test implementation.
2. **Pytest Test Suite (`tests/test_loan_rules.py`):** Contains 39 collected test items (38 passed, 1 conditionally skipped — well above the 15-test minimum), including:
   - `@pytest.mark.parametrize` for all five credit score bands (`EXCELLENT`, `GOOD`, `FAIR`, `POOR`, `VERY_POOR`), age boundaries, income boundaries, and invalid input combinations.
   - `pytest.raises(InvalidApplicantError)` and `pytest.raises(CreditBureauUnavailableError)` for defensive error verification.
   - `unittest.mock` (`MagicMock` and `@patch`) isolating external credit bureau API calls and simulating network timeouts.
3. **Fixtures (`tests/conftest.py`):**
   - `bank_policy_config` (`scope="module"`): Shared baseline bank policy thresholds.
   - `valid_applicant` (`scope="function"`): Fresh mutable `LoanApplicant` instance per test to prevent cross-test state pollution.
   - `mock_bureau_client` (`scope="function"`): Isolated external credit bureau stub.
4. **Coverage Report (`COVERAGE_REPORT.md`):** Achieves **100% statement coverage** on `src/loan_rules.py` (exceeding the 90% target) and includes a detailed explanation of what high code coverage does *not* prove.
5. **Markers & Conditional Skipping (`pytest.ini`, `tests/test_loan_rules.py`):**
   - Custom markers `@pytest.mark.smoke` and `@pytest.mark.regression`.
   - Conditional skip via `@pytest.mark.skipif` when `RUN_LIVE_BUREAU_TESTS != "1"`.

---

## How to Run

### 1. Install Dependencies
```bash
pip install pytest pytest-cov
```

### 2. Run the Full Test Suite with Coverage
```bash
pytest --cov=src --cov-report=term-missing
```

### 3. Run Specific Marker Groups
```bash
# Run only fast smoke tests
pytest -m smoke

# Run only regression tests
pytest -m regression
```
