# Edge Cases & Interpreter Behavior – Set 3 (Insurance Premium Bands)

## 1. BMI Calculation & Nested `if` Classification Boundaries
* **Zero or Negative Height / Weight:** If `height_m <= 0` or `weight_kg <= 0`, `calculate_bmi()` raises a `ValueError` immediately rather than risking a `ZeroDivisionError` or computing a non-positive BMI.
* **Strict Slab Cutoffs (`18.5`, `25.0`, `30.0`):**
  * `bmi < 18.5` routes to `underweight` (`18.5` itself falls into the `else` branch for `normal`).
  * `bmi < 25.0` routes to `normal` (`25.0` itself falls into `overweight`).
  * `bmi < 30.0` routes to `overweight` (`30.0` itself falls into `obese`).
* **Nested Sub-Band Thresholds:**
  * Underweight splits at `bmi < 16.0` (`10.0%` loading) vs. `16.0 <= bmi < 18.5` (`5.0%` loading).
  * Normal splits into optimal `20.0 <= bmi <= 23.0` (`0.0%` loading) vs. outer normal bands (`2.0%` loading).
  * Overweight splits at `bmi < 27.5` (`12.0%` loading) vs. `27.5 <= bmi < 30.0` (`18.0%` loading).
  * Obese splits at `bmi < 35.0` (`25.0%` loading) vs. `bmi >= 35.0` (`35.0%` loading).

## 2. Age Band & Policy Term Guards (`match/case` with `case x if ...`)
* **Out-of-Range Age or Term:** Ages outside `18–75` or non-positive policy terms raise a `ValueError` before matching.
* **Guard Precedence Within `match/case`:** Each tuple pattern `(a, term)` is evaluated alongside its `if` guard (`a < 25 and term <= 15` vs. `a < 25 and term > 15`), ensuring policy term length adjusts the base premium accurately within every age bracket.

## 3. Operator Precedence in Final Premium Calculation
* **Arithmetic Precedence (`*` before `+` and `-`):** In `base_premium + base_premium * bmi_loading + base_premium * smoker_rate - wellness_credit`, multiplication (`*`) executes before addition and subtraction, and `+` / `-` execute left-to-right.
* **Comparison & Logical Precedence (`>=` / `<=` before `and` / `or`):** In `applicant.smoker and applicant.policy_term >= 15`, `>=` evaluates first to a `bool`, then `and` combines it with `applicant.smoker`.
* **Wellness Credit Eligibility:** A `25.00` credit applies only when `(not applicant.smoker) and (bmi_category == "normal") and (applicant.policy_term >= 10)` is `True`.

## 4. Batch Validation (`for` + `break` vs. `else`)
* **When All Applicants Are Valid:** The `for` loop finishes without hitting `break`, so the loop's `else` clause runs and confirms all applicants are eligible.
* **When an Ineligible Applicant Is Found:** The `if not is_eligible(app):` check triggers `break`, exiting the loop early and **skipping** the `else` block.

## 5. Type Conversion Errors (`str` -> `int` and Empty Input) & Interpreter Behavior
* **Empty or Whitespace-Only Input (`""` or `"   "`):** Stripping whitespace produces `""`. Calling `int("")` raises `ValueError` because there are no base-10 digits to parse. Guarding for empty/whitespace strings before `int()` prevents an unhandled exception and returns `None`.
* **Non-Integer Strings (`"thirty"`, `"25.5"`):** The Python interpreter attempts base-10 integer parsing and raises `ValueError` (`invalid literal for int() with base 10: ...`) because word spellings and decimal points are invalid in `int(..., base=10)`. Catching `ValueError` logs the error and returns `None` instead of crashing.
* **Padded Numeric Strings (`" 42 "`):** Stripping surrounding whitespace yields `"42"`, which `int()` parses cleanly to `42`.