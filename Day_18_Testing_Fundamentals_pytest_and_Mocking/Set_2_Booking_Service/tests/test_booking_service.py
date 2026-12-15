"""
Unit test suite for BookingService (Set 2 – Booking Service with a Mocked DAO):
- Mocks BookingDAO and PaymentGateway with Mock / MagicMock
- Uses return_value and side_effect for success, payment-failure, and database-failure paths
- Verifies interactions using assert_called_once_with and assert_not_called
- Patches datetime using unittest.mock.patch for time-dependent booking cutoff rules
- Uses @pytest.mark.parametrize for seat-availability boundary & rule checks
"""

from datetime import datetime
from unittest.mock import patch
import pytest

from src.booking_service import (
    BookingRequest,
    InsufficientSeatsError,
    BookingCutoffError,
    PaymentFailedError,
    DatabasePersistenceError,
)


# ==============================================================================
# 1. SUCCESS, PAYMENT-FAILURE & DATABASE-FAILURE PATHS (Tasks 2 & 3)
# ==============================================================================

@patch("src.booking_service.datetime")
def test_create_booking_success_path(
    mock_datetime, booking_service, mock_booking_dao, mock_payment_gateway, sample_request
):
    """Happy path: verifies return_value handling and exact mock interactions."""
    mock_datetime.now.return_value = datetime(2026, 12, 20, 10, 0, 0)  # 4h before departure

    result = booking_service.create_booking(sample_request)

    assert result == {
        "booking_id": "BKG-9001",
        "trip_id": "TRIP-101",
        "customer_id": "CUST-42",
        "seats": 2,
        "total_amount": 300.0,
        "transaction_id": "TXN-555123",
        "status": "CONFIRMED",
    }

    mock_booking_dao.get_available_seats.assert_called_once_with("TRIP-101")
    mock_payment_gateway.charge.assert_called_once_with(
        "CUST-42", 300.0, "PAY-TRIP-101-CUST-42"
    )
    mock_booking_dao.save_booking.assert_called_once_with(
        {
            "trip_id": "TRIP-101",
            "customer_id": "CUST-42",
            "seats": 2,
            "total_amount": 300.0,
            "transaction_id": "TXN-555123",
            "status": "CONFIRMED",
        }
    )


@patch("src.booking_service.datetime")
def test_payment_failure_declined_status_aborts_db_save(
    mock_datetime, booking_service, mock_booking_dao, mock_payment_gateway, sample_request
):
    """Payment declined via return_value raises PaymentFailedError and never calls save_booking."""
    mock_datetime.now.return_value = datetime(2026, 12, 20, 9, 0, 0)
    mock_payment_gateway.charge.return_value = {
        "status": "DECLINED",
        "reason": "Insufficient funds",
    }

    with pytest.raises(PaymentFailedError, match="Insufficient funds"):
        booking_service.create_booking(sample_request)

    mock_booking_dao.get_available_seats.assert_called_once_with("TRIP-101")
    mock_payment_gateway.charge.assert_called_once_with(
        "CUST-42", 300.0, "PAY-TRIP-101-CUST-42"
    )
    mock_booking_dao.save_booking.assert_not_called()


@patch("src.booking_service.datetime")
def test_payment_gateway_exception_via_side_effect(
    mock_datetime, booking_service, mock_booking_dao, mock_payment_gateway, sample_request
):
    """Payment gateway network timeout via side_effect raises PaymentFailedError without saving."""
    mock_datetime.now.return_value = datetime(2026, 12, 20, 9, 0, 0)
    mock_payment_gateway.charge.side_effect = TimeoutError("Gateway connection timed out")

    with pytest.raises(PaymentFailedError, match="Gateway connection timed out"):
        booking_service.create_booking(sample_request)

    mock_payment_gateway.charge.assert_called_once_with(
        "CUST-42", 300.0, "PAY-TRIP-101-CUST-42"
    )
    mock_booking_dao.save_booking.assert_not_called()


@patch("src.booking_service.datetime")
def test_database_failure_on_inventory_lookup_skips_payment(
    mock_datetime, booking_service, mock_booking_dao, mock_payment_gateway, sample_request
):
    """DAO read failure via side_effect raises DatabasePersistenceError and skips payment."""
    mock_datetime.now.return_value = datetime(2026, 12, 20, 9, 0, 0)
    mock_booking_dao.get_available_seats.side_effect = ConnectionError("DB read replica down")

    with pytest.raises(DatabasePersistenceError, match="Failed to query seat inventory"):
        booking_service.create_booking(sample_request)

    mock_booking_dao.get_available_seats.assert_called_once_with("TRIP-101")
    mock_payment_gateway.charge.assert_not_called()
    mock_booking_dao.save_booking.assert_not_called()


@patch("src.booking_service.datetime")
def test_database_failure_on_save_booking_via_side_effect(
    mock_datetime, booking_service, mock_booking_dao, mock_payment_gateway, sample_request
):
    """DAO write failure via side_effect after payment raises DatabasePersistenceError."""
    mock_datetime.now.return_value = datetime(2026, 12, 20, 9, 0, 0)
    mock_booking_dao.save_booking.side_effect = RuntimeError("Unique constraint / DB write error")

    with pytest.raises(DatabasePersistenceError, match="Failed to persist booking"):
        booking_service.create_booking(sample_request)

    mock_payment_gateway.charge.assert_called_once_with(
        "CUST-42", 300.0, "PAY-TRIP-101-CUST-42"
    )
    mock_booking_dao.save_booking.assert_called_once()


# ==============================================================================
# 2. TIME-DEPENDENT CUTOFF RULE WITH PATCHED DATETIME (Task 4)
# ==============================================================================

@patch("src.booking_service.datetime")
def test_booking_allowed_at_exact_cutoff_boundary(
    mock_datetime, booking_service, mock_booking_dao, sample_request
):
    """Booking at exactly 2 hours before departure (12:00 for 14:00 departure) succeeds."""
    mock_datetime.now.return_value = datetime(2026, 12, 20, 12, 0, 0)

    result = booking_service.create_booking(sample_request)
    assert result["status"] == "CONFIRMED"
    mock_booking_dao.get_available_seats.assert_called_once_with("TRIP-101")


@patch("src.booking_service.datetime")
def test_booking_rejected_inside_cutoff_window_skips_dao_and_payment(
    mock_datetime, booking_service, mock_booking_dao, mock_payment_gateway, sample_request
):
    """Booking 1 second inside the 2-hour window raises BookingCutoffError with zero I/O."""
    mock_datetime.now.return_value = datetime(2026, 12, 20, 12, 0, 1)

    with pytest.raises(BookingCutoffError, match="at least 2 hours before departure"):
        booking_service.create_booking(sample_request)

    mock_booking_dao.get_available_seats.assert_not_called()
    mock_payment_gateway.charge.assert_not_called()
    mock_booking_dao.save_booking.assert_not_called()


# ==============================================================================
# 3. PARAMETRIZED TESTS FOR SEAT-AVAILABILITY RULE (Task 5)
# ==============================================================================

@pytest.mark.parametrize(
    "available_seats,requested_seats,should_succeed",
    [
        (10, 1, True),    # Single seat available out of 10
        (10, 10, True),   # Exact boundary: requesting all remaining seats
        (5, 6, False),    # Exceeds available seats by 1
        (0, 1, False),    # Sold-out trip
        (10, 0, False),   # Invalid zero seats requested
        (10, -2, False),  # Invalid negative seats requested
    ],
)
@patch("src.booking_service.datetime")
def test_seat_availability_rule_parametrized(
    mock_datetime,
    booking_service,
    mock_booking_dao,
    mock_payment_gateway,
    available_seats,
    requested_seats,
    should_succeed,
):
    """Parametrized verification of seat-availability boundaries and invalid seat counts."""
    mock_datetime.now.return_value = datetime(2026, 12, 20, 8, 0, 0)
    mock_booking_dao.get_available_seats.return_value = available_seats

    req = BookingRequest(
        trip_id="TRIP-202",
        customer_id="CUST-99",
        seats_requested=requested_seats,
        departure_time=datetime(2026, 12, 20, 14, 0, 0),
        price_per_seat=100.0,
    )

    if should_succeed:
        res = booking_service.create_booking(req)
        assert res["status"] == "CONFIRMED"
        assert res["seats"] == requested_seats
        mock_booking_dao.get_available_seats.assert_called_once_with("TRIP-202")
        mock_payment_gateway.charge.assert_called_once_with(
            "CUST-99", float(requested_seats * 100.0), "PAY-TRIP-202-CUST-99"
        )
        mock_booking_dao.save_booking.assert_called_once()
    else:
        with pytest.raises(InsufficientSeatsError):
            booking_service.create_booking(req)
        mock_payment_gateway.charge.assert_not_called()
        mock_booking_dao.save_booking.assert_not_called()
