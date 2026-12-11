# School Fee and Discount Engine

A Python implementation demonstrating functional programming concepts—callable classes, `functools.reduce` chaining, comprehensions, bound methods, constructor references, and closure variable binding—applied to a school fee calculation engine.

## Topics Covered
* **Callable Classes (`__call__`):** `DiscountRule` configured for early-bird, sibling, and scholarship discounts with timezone-aware deadline checks (`zoneinfo`).
* **Sequential Chaining (`functools.reduce`):** Applying multiple discount rules in strict order and verifying non-commutative stacking behavior.
* **Procedural-to-Functional Refactoring:** Replacing imperative `for` loops and nested `if` blocks with list/dictionary comprehensions and lambdas with identical behavior.
* **First-Class Callables:** Passing bound methods (`invoice.apply_late_fee`, `ledger.net_payable`) and class constructors (`FeeSummary`, `InstallmentPlan`) into `sorted()`, `map()`, and a dictionary dispatch table.
* **Closure Late-Binding Trap:** Demonstrating how loop-created lambdas capture variables by reference rather than value, and fixing it via default argument binding (`rate=rate`) and `functools.partial`.

## File Guide
* `models.py` — Data models (`StudentFeeRecord`, `FeeSummary`, `InstallmentPlan`, `FeeLedger`).
* `discounts.py` — `DiscountRule` callable class, three discount configurations, `functools.reduce` discount chain, and callable dispatch/sorting/mapping helpers.
* `functional_refactor.py` — Side-by-side comparison of the original procedural fee processor and the refactored comprehension/lambda version.
* `closures_demo.py` — Runnable demonstration of the late-binding closure bug and its fixes.
* `test_fees.py` — Complete `unittest` test suite with assertions verifying every task.

## Running the Project
Requires Python 3.10+ (standard library only).

```bash
# Run the main discount & callable dispatch pipeline
python3 discounts.py

# Compare procedural vs functional implementations
python3 functional_refactor.py

# Demonstrate the closure late-binding bug and fix
python3 closures_demo.py

# Run all unit tests
python3 -m unittest test_fees.py -v