"""Custom exception hierarchy for payment settlement ingestion."""

from __future__ import annotations


class PaymentError(Exception):
    """Base exception for all payment ingestion and settlement errors."""


class ValidationError(PaymentError):
    """Raised when required fields are missing or malformed."""


class ReconciliationError(PaymentError):
    """Raised when settlement amounts or states fail reconciliation checks."""


class InvalidAmountError(ValidationError):
    """Raised when a transaction amount cannot be parsed or is non-positive."""
