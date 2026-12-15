# Set 3 — Defect Reproduction and Fix

This archive contains the exact deliverables for **Set 3 – Defect Reproduction and Fix**:

- `discount_engine.py` — Fixed discount calculation engine (`DiscountPolicy`, `DiscountEngine`, and custom exceptions).
- `tests/test_discount_engine.py` — Pytest suite covering defect reproduction, discount cap boundaries, `pytest.raises` exception cases, and an `autouse` fixture that resets shared class-level state between tests.
- `TEST_RUN_OUTPUT.md` — Captured before-and-after `pytest -v` outputs confirming the failure reason before the fix and all-green results after the fix.
- `TEST_STRATEGY.md` — Test strategy note covering manual vs. automated testing and where performance testing fits.
- `README.md` — Overview and usage guide.

## Running the Tests

```bash
pytest -v
```
