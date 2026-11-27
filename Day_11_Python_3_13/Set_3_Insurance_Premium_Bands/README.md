# Set 3 – Insurance Premium Bands

A Python 3.13 insurance underwriting and premium calculation module that computes Body Mass Index (BMI), classifies BMI with nested `if` statements, selects base premiums via `match/case` with guards, applies precedence-documented arithmetic/comparison/logical rules, validates applicant batches with `for...break...else`, and safely handles type-conversion errors.

## Folder Structure

```text
Set_3_Insurance_Premium_Bands/
├── insurance_premium_bands.py   # Main implementation, 8-applicant report, batch check & type-conversion demos
├── edge_cases.md                # Detailed explanation of boundary conditions, precedence, batch checks & int() errors
└── README.md                    # Documentation, edge-case analysis, and run instructions
```

## How to Run

1. Open a terminal inside `Set_3_Insurance_Premium_Bands/`.
2. Run the script with Python 3.13:
   ```bash
   python insurance_premium_bands.py
   ```

## Edge Cases Explained

1. **BMI Classification & Loading Boundaries (`18.5`, `25.0`, `30.0`, and sub-bands):**
   * Boundary values such as `bmi < 18.5`, `bmi < 25.0`, and `bmi < 30.0` determine which nested branch executes.
   * Zero or negative `height_m` or `weight_kg` raises a `ValueError` rather than silently dividing by zero or producing negative/non-positive BMI.
2. **Age Band & Policy Term Guards (`match/case` with `case x if ...`):**
   * Applicants outside insurable age bounds (`< 18` or `> 75`) or with non-positive `policy_term` are rejected before or during base-rate lookup.
   * Guard conditions (`and a < 25 and term <= 15`) prevent falling into the wrong term tier when age matches.
3. **Operator Precedence & Discount Stacking:**
   * Multiplication (`*`) has higher precedence than `+` and `-`, so `base_premium * bmi_loading` and `base_premium * smoker_rate` are computed before addition/subtraction.
   * Comparison (`>=`) has higher precedence than logical `and`, which has higher precedence than `or`; explicit parentheses are still used where readability benefits.
   * Wellness credit (`25.0`) only applies when an applicant is a non-smoker, has `normal` BMI, and holds a policy term of at least `10` years.
4. **Batch Validation (`for` + `break` vs `else`):**
   * The `else` block on a `for` loop executes **only** when the loop completes without hitting `break`. When an ineligible applicant triggers `break`, the `else` block is skipped.
5. **Type Conversion Errors (`str` -> `int` and Empty Input):**
   * `int("")` or `int("   ")` raises `ValueError` because an empty/whitespace-only string contains no base-10 digits.
   * `int("thirty")` or `int("25.5")` raises `ValueError` (`int()` does not parse word numbers or decimal strings directly).
   * Wrapping conversion in `try...except ValueError` after checking for empty/whitespace strings prevents unhandled crashes and returns `None` cleanly.
