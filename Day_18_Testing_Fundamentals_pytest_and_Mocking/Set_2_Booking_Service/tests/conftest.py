"""
Shared pytest fixtures creating Mock/MagicMock instances for BookingDAO
and PaymentGateway along with a baseline BookingRequest.
"""

from datetime import datetime
from unittest.mock import Mock, MagicMock
import pytest

from src.booking_service import BookingRequest, BookingService


@pytest.fixture
def mock_booking_dao():
    """MagicMock BookingDAO configured with default happy-path return values."""
    dao = MagicMock()
    dao.get_available_seats.return_value = 10
    dao.save_booking.return_value = "BKG-9001"
    return dao


@pytest.fixture
def mock_payment_gateway():
    """Mock PaymentGateway configured with default successful charge response."""
    gateway = Mock()
    gateway.charge.return_value = {
        "status": "SUCCESS",
        "transaction_id": "TXN-555123",
    }
    return gateway


@pytest.fixture
def booking_service(mock_booking_dao, mock_payment_gateway):
    """BookingService wired with mocked BookingDAO and PaymentGateway."""
    return BookingService(
        booking_dao=mock_booking_dao,
        payment_gateway=mock_payment_gateway,
    )


@pytest.fixture
def sample_request():
    """Standard valid BookingRequest for deterministic unit testing."""
    return BookingRequest(
        trip_id="TRIP-101",
        customer_id="CUST-42",
        seats_requested=2,
        departure_time=datetime(2026, 12, 20, 14, 0, 0),
        price_per_seat=150.0,
    )
