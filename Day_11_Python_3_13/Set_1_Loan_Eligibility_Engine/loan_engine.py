"""Business rules for the Loan Eligibility Engine."""

from typing import Any


def validate_applicant(applicant: dict[str, Any]) -> str | None:
    """Return an error message when an applicant record is invalid."""
    age: int = applicant["age"]
    income: float = applicant["monthly_income"]
    score: int = applicant["credit_score"]

    if age < 0:
        return "Negative age"
    elif income <= 0:
        return "Income must be greater than zero"
    elif score < 300 or score > 900:
        return "Credit score must be between 300 and 900"

    return None


def evaluate_applicant(applicant: dict[str, Any]) -> dict[str, Any]:
    """Evaluate one valid applicant and return a decision record."""
    age: int = applicant["age"]
    income: float = applicant["monthly_income"]
    score: int = applicant["credit_score"]
    employment: str = applicant["employment_type"].strip().lower()
    proposed_emi: float = applicant["proposed_emi"]
    existing_emi: float = applicant["existing_emi"]
    existing_loans: int = applicant["existing_loan_count"]

    age_status: str = "PASS"
    emi_status: str = "PASS"
    credit_status: str = "PASS"
    employment_status: str = "PASS"
    existing_loan_status: str = "PASS"
    reasons: list[str] = []

    # Rule 1: Age band using an if-elif ladder.
    if age < 21:
        age_status = "FAIL"
        reasons.append("Age below 21")
    elif age <= 60:
        age_status = "PASS"
    else:
        age_status = "FAIL"
        reasons.append("Age above 60")

    # Rule 2: Total EMI must not exceed 40% of monthly income.
    total_emi: float = existing_emi + proposed_emi
    emi_ratio: float = (total_emi / income) * 100

    if emi_ratio <= 40:
        emi_status = "PASS"
    else:
        emi_status = "FAIL"
        reasons.append("EMI ratio above 40%")

    # Rule 3: Credit-score band.
    if score >= 750:
        credit_band: str = "Excellent"
    elif score >= 700:
        credit_band = "Good"
    elif score >= 650:
        credit_band = "Fair"
    else:
        credit_band = "Poor"
        credit_status = "FAIL"
        reasons.append("Credit score below 650")

    # Rule 3 continued: match/case maps the score band to product and rate.
    match credit_band:
        case "Excellent":
            interest_rate: float = 8.5
            loan_product: str = "Premium Loan"
        case "Good":
            interest_rate = 10.0
            loan_product = "Standard Loan"
        case "Fair":
            interest_rate = 12.0
            loan_product = "Basic Loan"
        case _:
            interest_rate = 0.0
            loan_product = "No Loan"

    # Rule 4: Employment type, with nested conditions.
    if employment == "salaried":
        if age_status == "PASS":
            employment_status = "PASS"
        else:
            employment_status = "FAIL"
            reasons.append("Salaried applicant failed age check")
    elif employment == "self-employed":
        if income >= 25000:
            employment_status = "PASS"
        else:
            employment_status = "FAIL"
            reasons.append("Self-employed income below 25000")
    else:
        employment_status = "FAIL"
        reasons.append("Unsupported employment type")

    # Rule 5: Existing-loan limit.
    if existing_loans <= 2:
        existing_loan_status = "PASS"
    else:
        existing_loan_status = "FAIL"
        reasons.append("More than 2 existing loans")

    # Rule 6: Final decision using nested conditions.
    if age_status == "PASS":
        if emi_status == "PASS":
            if credit_status == "PASS":
                if employment_status == "PASS":
                    if existing_loan_status == "PASS":
                        decision: str = "APPROVED"
                    else:
                        decision = "REJECTED"
                else:
                    decision = "REJECTED"
            else:
                decision = "REJECTED"
        else:
            decision = "REJECTED"
    else:
        decision = "REJECTED"

    reason_text: str = ", ".join(reasons) if reasons else "All rules passed"

    return {
        "applicant_id": applicant["applicant_id"],
        "name": applicant["name"],
        "age_status": age_status,
        "emi_ratio": emi_ratio,
        "emi_status": emi_status,
        "credit_band": credit_band,
        "credit_status": credit_status,
        "interest_rate": interest_rate,
        "loan_product": loan_product,
        "employment_status": employment_status,
        "existing_loan_status": existing_loan_status,
        "decision": decision,
        "reason": reason_text,
    }
