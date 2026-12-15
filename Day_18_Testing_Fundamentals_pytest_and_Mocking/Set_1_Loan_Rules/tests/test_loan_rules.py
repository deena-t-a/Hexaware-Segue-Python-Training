"""
Comprehensive pytest test suite for the Day 11 Loan-Eligibility Rules Engine.
Includes:
- @pytest.mark.parametrize for credit score bands and boundary checks
- @pytest.mark.smoke and @pytest.mark.regression markers
- @pytest.mark.skipif conditional test skipping
- pytest.raises for invalid input exception testing
- unittest.mock (MagicMock, patch) for external credit bureau isolation
"""

import os
import sys
import pytest
from unittest.mock import MagicMock, patch

from src.loan_rules import (
    LoanApplicant,
    InvalidApplicantError,
    CreditBureauUnavailableError,
    validate_applicant,
    classify_credit_score,
    calculate_dti,
    fetch_bureau_hard_inquiries,
    evaluate_loan_eligibility,
)


# ==============================================================================
# 1. PARAMETRIZED TESTS: CREDIT SCORE BANDS (Task 2)
# ==============================================================================

@pytest.mark.smoke
@pytest.mark.parametrize(
    "score,expected_band",
    [
        (850, "EXCELLENT"),
        (750, "EXCELLENT"),
        (749, "GOOD"),
        (700, "GOOD"),
        (699, "FAIR"),
        (650, "FAIR"),
        (649, "POOR"),
        (580, "POOR"),
        (579, "VERY_POOR"),
        (300, "VERY_POOR"),
    ],
)
def test_classify_credit_score_bands(score, expected_band):
    """Verify exact credit score band mapping across all boundary thresholds."""
    assert classify_credit_score(score) == expected_band


# ==============================================================================
# 2. SMOKE TESTS: HAPPY PATH & CORE APPROVAL FLOWS (Task 5)
# ==============================================================================

@pytest.mark.smoke
def test_prime_applicant_approved(valid_applicant, bank_policy_config):
    """TC-01: Prime applicant passing all six rules is approved at 5.25% rate."""
    assert valid_applicant.age >= bank_policy_config["min_age"]
    result = evaluate_loan_eligibility(valid_applicant)
    assert result["approved"] is True
    assert result["credit_band"] == "EXCELLENT"
    assert result["dti_percent"] == 20.0
    assert result["interest_rate"] == 5.25
    assert result["reasons"] == []


@pytest.mark.smoke
def test_fair_credit_applicant_approved_with_higher_rate(valid_applicant):
    """TC-02: Applicant with FAIR credit (650) is approved at 8.00% interest rate."""
    valid_applicant.credit_score = 650
    result = evaluate_loan_eligibility(valid_applicant)
    assert result["approved"] is True
    assert result["credit_band"] == "FAIR"
    assert result["interest_rate"] == 8.00


# ==============================================================================
# 3. RULE-BY-RULE BOUNDARY, NEGATIVE & EDGE TESTS (Task 1 & Task 2)
# ==============================================================================

@pytest.mark.regression
@pytest.mark.parametrize(
    "age,expected_approved,expected_reason",
    [
        (20, False, "RULE_1_AGE_OUT_OF_RANGE"),  # Below min boundary
        (21, True, None),                        # Exact lower boundary
        (70, True, None),                        # Exact upper boundary
        (71, False, "RULE_1_AGE_OUT_OF_RANGE"),  # Above max boundary
    ],
)
def test_rule1_age_boundaries(valid_applicant, age, expected_approved, expected_reason):
    """TC-03 to TC-06: Verify Rule 1 minimum (21) and maximum (70) age boundaries."""
    valid_applicant.age = age
    result = evaluate_loan_eligibility(valid_applicant)
    assert result["approved"] is expected_approved
    if expected_reason:
        assert expected_reason in result["reasons"]


@pytest.mark.regression
def test_rule2_credit_score_below_minimum_rejected(valid_applicant):
    """TC-07: Applicant with credit score 649 (1 point below minimum) is rejected."""
    valid_applicant.credit_score = 649
    result = evaluate_loan_eligibility(valid_applicant)
    assert result["approved"] is False
    assert "RULE_2_LOW_CREDIT_SCORE" in result["reasons"]
    assert result["interest_rate"] is None


@pytest.mark.regression
@pytest.mark.parametrize(
    "income,expected_approved",
    [
        (29999.99, False),  # Just below $30,000 threshold
        (30000.00, True),   # Exact $30,000 threshold (with adjusted debt/loan)
    ],
)
def test_rule3_minimum_income_boundary(valid_applicant, income, expected_approved):
    """TC-08 & TC-09: Verify Rule 3 minimum $30,000 annual income threshold."""
    valid_applicant.annual_income = income
    valid_applicant.monthly_debt = 500.0       # Keep DTI <= 20%
    valid_applicant.requested_amount = 50000.0 # Keep within 4x income cap
    result = evaluate_loan_eligibility(valid_applicant)
    assert result["approved"] is expected_approved
    if not expected_approved:
        assert "RULE_3_INSUFFICIENT_INCOME" in result["reasons"]


@pytest.mark.regression
def test_rule4_dti_standard_vs_excellent_credit_exception(valid_applicant):
    """TC-10 & TC-11: DTI of 43% fails for GOOD credit (<=40%) but passes for EXCELLENT (<=45%)."""
    valid_applicant.annual_income = 120000.0  # $10,000 / month
    valid_applicant.monthly_debt = 4300.0     # 43.0% DTI

    # GOOD credit score (720) -> max DTI is 40.0% -> Rejected
    valid_applicant.credit_score = 720
    res_good = evaluate_loan_eligibility(valid_applicant)
    assert res_good["approved"] is False
    assert "RULE_4_HIGH_DTI" in res_good["reasons"]

    # EXCELLENT credit score (750) -> max DTI is 45.0% -> Approved
    valid_applicant.credit_score = 750
    res_excellent = evaluate_loan_eligibility(valid_applicant)
    assert res_excellent["approved"] is True
    assert res_excellent["dti_percent"] == 43.0


@pytest.mark.regression
def test_rule4_dti_exceeds_even_excellent_limit(valid_applicant):
    """TC-12: DTI of 45.01% is rejected even with an 800 EXCELLENT credit score."""
    valid_applicant.annual_income = 120000.0
    valid_applicant.monthly_debt = 4501.0  # 45.01% DTI
    valid_applicant.credit_score = 800
    result = evaluate_loan_eligibility(valid_applicant)
    assert result["approved"] is False
    assert "RULE_4_HIGH_DTI" in result["reasons"]


@pytest.mark.regression
def test_rule5_employment_stability_and_collateral_waiver(valid_applicant):
    """TC-13 & TC-14: <2 years employment fails unless collateral >= 100% of requested loan."""
    valid_applicant.employment_years = 1.5
    valid_applicant.requested_amount = 100000.0
    valid_applicant.collateral_value = 99999.0

    res_no_waiver = evaluate_loan_eligibility(valid_applicant)
    assert res_no_waiver["approved"] is False
    assert "RULE_5_INSUFFICIENT_EMPLOYMENT" in res_no_waiver["reasons"]

    # Full collateral coverage waives employment duration requirement
    valid_applicant.collateral_value = 100000.0
    res_with_waiver = evaluate_loan_eligibility(valid_applicant)
    assert res_with_waiver["approved"] is True


@pytest.mark.regression
def test_rule6_default_history_and_multiple_failure_accumulation(valid_applicant):
    """TC-15: Prior default history triggers rejection alongside any other violated rules."""
    valid_applicant.has_default_history = True
    valid_applicant.requested_amount = 500000.0  # Exceeds 4x annual income ($336,000)
    result = evaluate_loan_eligibility(valid_applicant)
    assert result["approved"] is False
    assert "RULE_6_DEFAULT_HISTORY" in result["reasons"]
    assert "RULE_LOAN_CAP_EXCEEDED" in result["reasons"]


# ==============================================================================
# 4. EXCEPTION TESTING WITH pytest.raises (Task 2)
# ==============================================================================

@pytest.mark.regression
@pytest.mark.parametrize(
    "field_overrides",
    [
        {"applicant_id": "   "},
        {"age": 17},
        {"age": 101},
        {"annual_income": 0.0},
        {"annual_income": -5000.0},
        {"monthly_debt": -100.0},
        {"credit_score": 299},
        {"credit_score": 851},
        {"employment_years": -0.5},
        {"requested_amount": 0.0},
        {"collateral_value": -1.0},
    ],
)
def test_validate_applicant_invalid_inputs_raise(valid_applicant, field_overrides):
    """TC-16: Verify InvalidApplicantError is raised for out-of-domain or malformed fields."""
    for key, val in field_overrides.items():
        setattr(valid_applicant, key, val)

    with pytest.raises(InvalidApplicantError):
        evaluate_loan_eligibility(valid_applicant)


@pytest.mark.regression
def test_none_applicant_and_invalid_helper_inputs_raise():
    """TC-17: Direct calls with None applicant or invalid helper args raise InvalidApplicantError."""
    with pytest.raises(InvalidApplicantError, match="cannot be None"):
        validate_applicant(None)

    with pytest.raises(InvalidApplicantError, match="outside valid range"):
        classify_credit_score(900)

    with pytest.raises(InvalidApplicantError, match="Annual income must be positive"):
        calculate_dti(0, 500)

    with pytest.raises(InvalidApplicantError, match="Monthly debt cannot be negative"):
        calculate_dti(50000, -10)


# ==============================================================================
# 5. MOCKING EXTERNAL CREDIT BUREAU WITH unittest.mock (Topic: unittest.mock)
# ==============================================================================

@pytest.mark.regression
def test_rule6_bureau_excessive_inquiries_mocked(valid_applicant, mock_bureau_client):
    """TC-18: Mocked credit bureau returning >5 hard inquiries rejects the applicant."""
    mock_bureau_client.get_inquiries.return_value = {"hard_inquiries": 6}
    result = evaluate_loan_eligibility(valid_applicant, bureau_client=mock_bureau_client, max_inquiries=5)
    assert result["approved"] is False
    assert "RULE_6_EXCESSIVE_INQUIRIES" in result["reasons"]
    mock_bureau_client.get_inquiries.assert_called_once_with("APP-1001")


@pytest.mark.regression
def test_bureau_api_timeout_raises_custom_exception(valid_applicant, mock_bureau_client):
    """TC-19: Simulated bureau network timeout raises CreditBureauUnavailableError."""
    mock_bureau_client.get_inquiries.side_effect = TimeoutError("Connection timed out")
    with pytest.raises(CreditBureauUnavailableError, match="Bureau lookup failed"):
        evaluate_loan_eligibility(valid_applicant, bureau_client=mock_bureau_client)


@pytest.mark.regression
@patch("src.loan_rules.fetch_bureau_hard_inquiries", return_value=2)
def test_evaluate_with_patched_bureau_function(mock_fetch, valid_applicant):
    """TC-20: Patching fetch_bureau_hard_inquiries directly isolates decision logic."""
    result = evaluate_loan_eligibility(valid_applicant, bureau_client=MagicMock())
    assert result["approved"] is True
    mock_fetch.assert_called_once()


# ==============================================================================
# 6. CONDITIONAL SKIPPING (Task 5)
# ==============================================================================

@pytest.mark.regression
@pytest.mark.skipif(
    os.environ.get("RUN_LIVE_BUREAU_TESTS") != "1",
    reason="Live credit bureau sandbox integration is disabled unless RUN_LIVE_BUREAU_TESTS=1",
)
def test_live_credit_bureau_integration():
    """TC-21: Conditionally skipped integration test requiring live external bureau credentials."""
    assert fetch_bureau_hard_inquiries("LIVE-TEST-001", bureau_client=None) == 0
