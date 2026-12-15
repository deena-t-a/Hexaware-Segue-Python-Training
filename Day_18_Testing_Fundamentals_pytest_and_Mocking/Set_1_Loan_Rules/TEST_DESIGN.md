# Loan-Eligibility Rules — Test Design Matrix (Task 1)

Before writing any automated `pytest` code, test cases were designed across **Positive**, **Negative**, **Boundary**, and **Edge** categories covering all six banking eligibility rules plus input validation and external bureau dependencies.

## 1. Summary of Business Rules (`src/loan_rules.py`)
1. **Rule 1 (Applicant Age):** Must be between `21` and `70` years inclusive.
2. **Rule 2 (Credit Score & Band):** Valid score `[300, 850]`; minimum `650` (`FAIR` or better) required for approval.
   - `750–850`: `EXCELLENT` (5.25% APR)
   - `700–749`: `GOOD` (6.50% APR)
   - `650–699`: `FAIR` (8.00% APR)
   - `580–649`: `POOR` (Ineligible)
   - `300–579`: `VERY_POOR` (Ineligible)
3. **Rule 3 (Minimum Annual Income):** Must be at least `$30,000.00`.
4. **Rule 4 (Debt-to-Income Ratio - DTI):** Maximum DTI is `40.0%` standard, elevated to `45.0%` for `EXCELLENT` credit (`>= 750`).
5. **Rule 5 (Employment Stability):** Minimum `2.0` years of continuous employment, **waived** if `collateral_value >= requested_amount`.
6. **Rule 6 (Credit History & Bureau Inquiries):** Zero prior defaults (`has_default_history == False`) and external bureau hard inquiries `<= 5`.

---

## 2. Test-Design Table

| Test ID | Rule Covered | Test Type | Scenario Description | Input Highlights | Expected Outcome | Automated Test Function |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **TC-01** | All Rules (1–6) | **Positive** | Prime applicant satisfies all six rules cleanly | Age `35`, Score `760`, Income `$84k`, DTI `20%`, Emp `5y`, No defaults | `approved=True`, Band `EXCELLENT`, Rate `5.25%` | `test_prime_applicant_approved` |
| **TC-02** | Rule 2 (Credit Band) | **Positive** | Applicant at minimum acceptable credit tier (`FAIR`) | Score `650`, all other prime metrics valid | `approved=True`, Band `FAIR`, Rate `8.00%` | `test_fair_credit_applicant_approved_with_higher_rate` |
| **TC-03** | Rule 1 (Age) | **Boundary** | Applicant 1 year below minimum age threshold | Age `20` | `approved=False`, `RULE_1_AGE_OUT_OF_RANGE` | `test_rule1_age_boundaries[20]` |
| **TC-04** | Rule 1 (Age) | **Boundary** | Applicant at exact minimum age threshold | Age `21` | `approved=True` | `test_rule1_age_boundaries[21]` |
| **TC-05** | Rule 1 (Age) | **Boundary** | Applicant at exact maximum age threshold | Age `70` | `approved=True` | `test_rule1_age_boundaries[70]` |
| **TC-06** | Rule 1 (Age) | **Boundary** | Applicant 1 year above maximum age threshold | Age `71` | `approved=False`, `RULE_1_AGE_OUT_OF_RANGE` | `test_rule1_age_boundaries[71]` |
| **TC-07** | Rule 2 (Credit Score) | **Boundary / Negative** | Credit score 1 point below `650` cutoff | Score `649` (`POOR`) | `approved=False`, `RULE_2_LOW_CREDIT_SCORE`, Rate `None` | `test_rule2_credit_score_below_minimum_rejected` |
| **TC-08** | Rule 3 (Income) | **Boundary / Negative** | Annual income 1 cent below `$30,000` minimum | Income `$29,999.99` | `approved=False`, `RULE_3_INSUFFICIENT_INCOME` | `test_rule3_minimum_income_boundary[29999.99]` |
| **TC-09** | Rule 3 (Income) | **Boundary** | Annual income at exact `$30,000` minimum | Income `$30,000.00`, Debt `$500/mo`, Loan `$50k` | `approved=True` | `test_rule3_minimum_income_boundary[30000.0]` |
| **TC-10** | Rule 4 (DTI Ratio) | **Negative / Edge** | DTI at `43.0%` with `GOOD` credit (`720` <= `40%` limit) | Income `$120k`, Debt `$4,300/mo` (`43%`), Score `720` | `approved=False`, `RULE_4_HIGH_DTI` | `test_rule4_dti_standard_vs_excellent_credit_exception` |
| **TC-11** | Rule 4 (DTI Ratio) | **Edge** | DTI at `43.0%` granted exception via `EXCELLENT` credit (`750`) | Income `$120k`, Debt `$4,300/mo` (`43%`), Score `750` | `approved=True`, `dti_percent=43.0` | `test_rule4_dti_standard_vs_excellent_credit_exception` |
| **TC-12** | Rule 4 (DTI Ratio) | **Boundary / Negative** | DTI at `45.01%` exceeds even `EXCELLENT` credit cap | Income `$120k`, Debt `$4,501/mo` (`45.01%`), Score `800` | `approved=False`, `RULE_4_HIGH_DTI` | `test_rule4_dti_exceeds_even_excellent_limit` |
| **TC-13** | Rule 5 (Employment) | **Boundary / Negative** | Employment `< 2.0` yrs with partial (`$99,999` vs `$100k`) collateral | Emp `1.5y`, Loan `$100k`, Collateral `$99,999` | `approved=False`, `RULE_5_INSUFFICIENT_EMPLOYMENT` | `test_rule5_employment_stability_and_collateral_waiver` |
| **TC-14** | Rule 5 (Employment) | **Edge** | Employment `< 2.0` yrs waived via `100%` collateral coverage | Emp `1.5y`, Loan `$100k`, Collateral `$100k` | `approved=True` | `test_rule5_employment_stability_and_collateral_waiver` |
| **TC-15** | Rule 6 (Defaults) | **Negative / Edge** | Prior default history + loan amount exceeding `4x` income | `has_default_history=True`, Loan `$500k` (`>4x` `$84k`) | `approved=False`, both `RULE_6_DEFAULT_HISTORY` & `RULE_LOAN_CAP_EXCEEDED` | `test_rule6_default_history_and_multiple_failure_accumulation` |
| **TC-16** | Input Validation | **Negative** | Out-of-domain values (`age=17`, `score=851`, negative debt/income) | Parameterized invalid field overrides | Raises `InvalidApplicantError` | `test_validate_applicant_invalid_inputs_raise` |
| **TC-17** | Input Validation | **Edge / Negative** | `None` applicant object or invalid standalone helper inputs | `applicant=None`, `score=900`, `income=0` | Raises `InvalidApplicantError` | `test_none_applicant_and_invalid_helper_inputs_raise` |
| **TC-18** | Rule 6 (Bureau Mock) | **Negative** | External credit bureau reports `6` hard inquiries (`> 5` limit) | Mocked `get_inquiries` returning `{"hard_inquiries": 6}` | `approved=False`, `RULE_6_EXCESSIVE_INQUIRIES` | `test_rule6_bureau_excessive_inquiries_mocked` |
| **TC-19** | Rule 6 (Bureau Mock) | **Edge** | External credit bureau raises `TimeoutError` during lookup | Mocked `get_inquiries` raising `TimeoutError` | Raises `CreditBureauUnavailableError` | `test_bureau_api_timeout_raises_custom_exception` |
| **TC-20** | Rule 6 (Patching) | **Positive / Edge** | Direct function patch of `fetch_bureau_hard_inquiries` | `@patch` returning `2` inquiries | `approved=True` | `test_evaluate_with_patched_bureau_function` |
| **TC-21** | Live Bureau Check | **Edge (Skipped)** | Live sandbox API test gated by environment variable | `RUN_LIVE_BUREAU_TESTS != "1"` | Skipped cleanly via `@pytest.mark.skipif` | `test_live_credit_bureau_integration` |
