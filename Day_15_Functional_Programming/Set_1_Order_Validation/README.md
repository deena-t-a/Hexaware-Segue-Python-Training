# Order Validation Engine

A modular Python implementation demonstrating functional programming paradigms, safe `None`-handling patterns, and timezone-aware date/time validation for an e-commerce order processing pipeline.

## Topics Demonstrated
* **Callables & Lambdas:** Stateless lambdas, callable classes (`__call__`), and bound methods used interchangeably as validation predicates.
* **Functional Combinators:** Higher-order `and_`, `or_`, and `negate` functions composed with `filter()`.
* **Data Aggregation:** Transforming and reducing order collections via `map()` and `functools.reduce()`.
* **Partial Application:** State-specific tax calculators created using `functools.partial`.
* **Explicit `None`-Handling:** Replacing silent `None` returns with guard clauses and a typed `Result[T, E]` wrapper, alongside walrus operator (`:=`) consumption for `Order | None` lookups.
* **Timezone-Aware Dates:** Coupon expiration checks using `datetime` and `zoneinfo.ZoneInfo`.

## Project Files
* `models.py` — Domain dataclasses (`Order`, `Result`).
* `rules.py` — Five validation rules, functional combinators (`and_`, `or_`, `negate`), and `functools.partial` tax calculators.
* `pipeline.py` — Order filtering, payable totals, max order calculation, and `find_order_by_id` lookup.
* `none_handling_comparison.py` — Side-by-side before/after refactoring of silent `None` returns.
* `test_orders.py` — `unittest` suite covering rules, combinators, aggregations, partial tax functions, and `None`-handling.

## Running the Project
Requires Python 3.10+ (uses standard library only).

```bash
# Run the demonstration pipeline
python3 pipeline.py

# Run the before/after None-handling comparison
python3 none_handling_comparison.py

# Run all unit tests
python3 -m unittest test_orders.py -v