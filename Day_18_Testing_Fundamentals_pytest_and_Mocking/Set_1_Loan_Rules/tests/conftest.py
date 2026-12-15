"""
Shared pytest fixtures (module and function scoped) for building LoanApplicant objects
and mock external bureau dependencies.
"""

import pytest
from unittest.mock import MagicMock
from src.loan_rules import LoanApplicant


@pytest.fixture(scope="module")
def bank_policy_config():
    """Module-scoped fixture providing bank baseline policy thresholds."""
    return {
        "min_age": 21,
        "max_age": 70,
        "min_credit_score": 650,
        "min_income": 30000.0,
        "standard_max_dti": 40.0,
        "excellent_max_dti": 45.0,
        "min_employment_years": 2.0,
        "max_hard_inquiries": 5,
    }


@pytest.fixture(scope="function")
def valid_applicant():
    """Function-scoped fixture returning a fresh, eligible prime loan applicant."""
    return LoanApplicant(
        applicant_id="APP-1001",
        age=35,
        annual_income=84000.0,  # $7,000 / month
        monthly_debt=1400.0,    # 20.0% DTI
        credit_score=760,       # EXCELLENT
        employment_years=5.0,
        requested_amount=150000.0,
        has_default_history=False,
        collateral_value=0.0,
    )


@pytest.fixture(scope="function")
def mock_bureau_client():
    """Function-scoped fixture providing a mocked credit bureau API client."""
    client = MagicMock()
    client.get_inquiries.return_value = {"hard_inquiries": 1}
    return client
