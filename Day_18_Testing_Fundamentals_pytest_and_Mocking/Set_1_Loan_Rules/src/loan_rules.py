"""
Day 11 Business Logic Module: Bank Loan-Eligibility Rules Engine
Provides applicant validation, credit score band classification, debt-to-income (DTI)
calculations, external credit bureau verification hooks, and final loan decisioning.
"""

from dataclasses import dataclass
from typing import Dict, Any, Optional


class InvalidApplicantError(ValueError):
    """Raised when applicant input data violates domain constraints."""
    pass


class CreditBureauUnavailableError(RuntimeError):
    """Raised when the external credit bureau API fails or times out."""
    pass


@dataclass
class LoanApplicant:
    applicant_id: str
    age: int
    annual_income: float
    monthly_debt: float
    credit_score: int
    employment_years: float
    requested_amount: float
    has_default_history: bool = False
    collateral_value: float = 0.0


def validate_applicant(applicant: LoanApplicant) -> None:
    """Validate input boundaries and types before rule evaluation."""
    if applicant is None:
        raise InvalidApplicantError("Applicant cannot be None.")
    if not applicant.applicant_id or not applicant.applicant_id.strip():
        raise InvalidApplicantError("Applicant ID must be non-empty.")
    if applicant.age < 18 or applicant.age > 100:
        raise InvalidApplicantError(f"Invalid age: {applicant.age}. Must be between 18 and 100.")
    if applicant.annual_income <= 0:
        raise InvalidApplicantError("Annual income must be strictly positive.")
    if applicant.monthly_debt < 0:
        raise InvalidApplicantError("Monthly debt cannot be negative.")
    if not (300 <= applicant.credit_score <= 850):
        raise InvalidApplicantError(f"Credit score {applicant.credit_score} outside valid range [300, 850].")
    if applicant.employment_years < 0:
        raise InvalidApplicantError("Employment years cannot be negative.")
    if applicant.requested_amount <= 0:
        raise InvalidApplicantError("Requested loan amount must be strictly positive.")
    if applicant.collateral_value < 0:
        raise InvalidApplicantError("Collateral value cannot be negative.")


def classify_credit_score(score: int) -> str:
    """
    Rule 1: Credit Score Band Classification
    - 750 - 850: EXCELLENT
    - 700 - 749: GOOD
    - 650 - 699: FAIR
    - 580 - 649: POOR
    - 300 - 579: VERY_POOR
    """
    if not (300 <= score <= 850):
        raise InvalidApplicantError(f"Credit score {score} outside valid range [300, 850].")
    if score >= 750:
        return "EXCELLENT"
    if score >= 700:
        return "GOOD"
    if score >= 650:
        return "FAIR"
    if score >= 580:
        return "POOR"
    return "VERY_POOR"


def calculate_dti(annual_income: float, monthly_debt: float) -> float:
    """Calculate Debt-to-Income (DTI) ratio as a percentage."""
    if annual_income <= 0:
        raise InvalidApplicantError("Annual income must be positive to compute DTI.")
    if monthly_debt < 0:
        raise InvalidApplicantError("Monthly debt cannot be negative.")
    monthly_income = annual_income / 12.0
    return round((monthly_debt / monthly_income) * 100.0, 2)


def fetch_bureau_hard_inquiries(applicant_id: str, bureau_client: Optional[Any] = None) -> int:
    """
    External service integration hook for checking recent hard credit inquiries.
    Designed to be mocked in unit tests using unittest.mock.
    """
    if bureau_client is None:
        return 0
    try:
        response = bureau_client.get_inquiries(applicant_id)
        return int(response.get("hard_inquiries", 0))
    except Exception as exc:
        raise CreditBureauUnavailableError(f"Bureau lookup failed: {exc}") from exc


def evaluate_loan_eligibility(
    applicant: LoanApplicant,
    bureau_client: Optional[Any] = None,
    max_inquiries: int = 5
) -> Dict[str, Any]:
    """
    Evaluate an applicant across six core banking rules:
      Rule 1 (Age): Must be between 21 and 70 inclusive at application.
      Rule 2 (Credit Score): Minimum score of 650 required (FAIR or better).
      Rule 3 (Minimum Income): Minimum annual income of $30,000 required.
      Rule 4 (DTI Ratio): Maximum DTI of 40.0% (or up to 45.0% if credit score >= 750).
      Rule 5 (Employment Stability): At least 2.0 years of employment (waived if collateral >= 100% of loan).
      Rule 6 (Credit History & Inquiries): No default history and hard inquiries <= max_inquiries.
    """
    validate_applicant(applicant)

    reasons = []
    credit_band = classify_credit_score(applicant.credit_score)
    dti = calculate_dti(applicant.annual_income, applicant.monthly_debt)

    # Rule 1: Age eligibility
    if applicant.age < 21 or applicant.age > 70:
        reasons.append("RULE_1_AGE_OUT_OF_RANGE")

    # Rule 2: Minimum Credit Score
    if applicant.credit_score < 650:
        reasons.append("RULE_2_LOW_CREDIT_SCORE")

    # Rule 3: Minimum Annual Income
    if applicant.annual_income < 30000.0:
        reasons.append("RULE_3_INSUFFICIENT_INCOME")

    # Rule 4: Debt-to-Income Ratio
    max_allowed_dti = 45.0 if applicant.credit_score >= 750 else 40.0
    if dti > max_allowed_dti:
        reasons.append("RULE_4_HIGH_DTI")

    # Rule 5: Employment Stability (waived with 100%+ collateral coverage)
    collateral_waiver = applicant.collateral_value >= applicant.requested_amount
    if applicant.employment_years < 2.0 and not collateral_waiver:
        reasons.append("RULE_5_INSUFFICIENT_EMPLOYMENT")

    # Rule 6: Default History & External Bureau Hard Inquiries
    if applicant.has_default_history:
        reasons.append("RULE_6_DEFAULT_HISTORY")

    inquiries = fetch_bureau_hard_inquiries(applicant.applicant_id, bureau_client)
    if inquiries > max_inquiries:
        reasons.append("RULE_6_EXCESSIVE_INQUIRIES")

    # Loan-to-Income Cap Check (Bonus Tiered Interest Rate Assignment)
    if applicant.requested_amount > applicant.annual_income * 4.0 and not collateral_waiver:
        reasons.append("RULE_LOAN_CAP_EXCEEDED")

    approved = len(reasons) == 0
    interest_rate = None
    if approved:
        rate_map = {
            "EXCELLENT": 5.25,
            "GOOD": 6.50,
            "FAIR": 8.00,
        }
        interest_rate = rate_map[credit_band]

    return {
        "applicant_id": applicant.applicant_id,
        "approved": approved,
        "credit_band": credit_band,
        "dti_percent": dti,
        "interest_rate": interest_rate,
        "reasons": reasons,
    }
