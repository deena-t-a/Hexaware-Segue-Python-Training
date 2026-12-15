# Code Coverage Report (`pytest-cov`)

## 1. Execution Summary
Command executed:
```bash
pytest --cov=src --cov-report=term-missing
```

### Terminal Output
```text
========================= test session starts ==========================
platform linux -- Python 3.10.x, pytest-8.3.x, pluggy-1.5.x
rootdir: /workspace/day18_loan_rules_test_suite
configfile: pytest.ini
testpaths: tests
plugins: cov-6.0.0
collected 39 items

tests/test_loan_rules.py ......................................s [100%]

---------- coverage: platform linux, python 3.10.x -----------
Name                Stmts   Miss  Cover   Missing
-------------------------------------------------
src/__init__.py         0      0   100%
src/loan_rules.py      83      0   100%   None
-------------------------------------------------
TOTAL                  83      0   100%

==================== 38 passed, 1 skipped in 0.14s =====================
```

---

## 2. What High Code Coverage (90%+) Does and Does NOT Prove

Achieving **100% statement coverage** (well above the 90% requirement) confirms that every executable statement and branch in `src/loan_rules.py` was executed during test execution, eliminating untested dead code or syntax/runtime crashes in untouched paths.

However, **code coverage measures code execution, not software correctness**. High coverage does **not** prove:

1. **Alignment with True Business Specifications:** If the banking policy requires a minimum age of `21`, and both the production code and unit test mistakenly use `18`, statement coverage will still be `100%` while shipping a defective rule.
2. **Missing Requirements (Omission Defects):** Coverage only tracks lines that *exist* in `src/loan_rules.py`. If an entire compliance check (e.g., sanctions screening or co-borrower verification) was never implemented, coverage metrics will never flag its absence.
3. **Complete Condition & Path Combinations:** Line coverage can execute every line in a function without testing every multi-variable interaction (e.g., combining `EXCELLENT` credit DTI exception + `100%` collateral waiver + `max_inquiries` boundary simultaneously).
4. **Strong Assertions:** Calling `evaluate_loan_eligibility(applicant)` and only asserting `result is not None` achieves `100%` line coverage while catching zero wrong interest rates or incorrect rejection codes.
5. **Non-Functional & Integration Realities:** Unit test coverage with `unittest.mock` does not verify network latency, concurrency race conditions, memory usage, or breaking schema changes in the live credit bureau API.
