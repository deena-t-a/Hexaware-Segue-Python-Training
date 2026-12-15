"""
Set 2 – Travel Booking Service Module
Depends on BookingDAO and PaymentGateway abstractions, enforces seat availability
and time-dependent booking cutoff rules, and coordinates payment & persistence.
"""

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Dict, Any, Protocol


class BookingError(Exception):
    """Base exception for booking domain failures."""
    pass


class InsufficientSeatsError(BookingError):
    """Raised when requested seats exceed available inventory or are invalid."""
    pass


class BookingCutoffError(BookingError):
    """Raised when a booking is attempted too close to or after departure time."""
    pass


class PaymentFailedError(BookingError):
    """Raised when the external payment gateway declines or errors."""
    pass


class DatabasePersistenceError(BookingError):
    """Raised when BookingDAO fails while reading or persisting records."""
    pass


@dataclass
class BookingRequest:
    trip_id: str
    customer_id: str
    seats_requested: int
    departure_time: datetime
    price_per_seat: float


class BookingDAO(Protocol):
    """Data Access Object interface for trip inventory and booking persistence."""

    def get_available_seats(self, trip_id: str) -> int:
        ...

    def save_booking(self, booking_record: Dict[str, Any]) -> str:
        ...


class PaymentGateway(Protocol):
    """External payment processor interface."""

    def charge(self, customer_id: str, amount: float, reference: str) -> Dict[str, Any]:
        ...


class BookingService:
    """
    Coordinates trip seat-availability validation, time-dependent booking cutoff
    checks, payment processing, and database persistence via BookingDAO.
    """

    MIN_HOURS_BEFORE_DEPARTURE = 2

    def __init__(self, booking_dao: BookingDAO, payment_gateway: PaymentGateway) -> None:
        self.booking_dao = booking_dao
        self.payment_gateway = payment_gateway

    def _validate_booking_window(self, departure_time: datetime) -> None:
        """
        Time-dependent rule: Bookings must be placed at least 2 hours before
        the scheduled departure_time. Uses datetime.now() so tests can patch datetime.
        """
        now = datetime.now()
        cutoff_deadline = departure_time - timedelta(hours=self.MIN_HOURS_BEFORE_DEPARTURE)
        if now > cutoff_deadline:
            raise BookingCutoffError(
                f"Booking closed: bookings must be made at least "
                f"{self.MIN_HOURS_BEFORE_DEPARTURE} hours before departure."
            )

    def create_booking(self, request: BookingRequest) -> Dict[str, Any]:
        """
        Execute end-to-end trip booking workflow:
          1. Validate positive seat count and booking cutoff window.
          2. Query BookingDAO for available seats and enforce seat-availability rule.
          3. Charge customer via PaymentGateway.
          4. Persist confirmed booking via BookingDAO.
        """
        if request.seats_requested <= 0:
            raise InsufficientSeatsError("Requested seats must be at least 1.")

        self._validate_booking_window(request.departure_time)

        try:
            available_seats = self.booking_dao.get_available_seats(request.trip_id)
        except Exception as exc:
            raise DatabasePersistenceError(f"Failed to query seat inventory: {exc}") from exc

        if request.seats_requested > available_seats:
            raise InsufficientSeatsError(
                f"Requested {request.seats_requested} seats, but only {available_seats} available."
            )

        total_amount = round(request.seats_requested * request.price_per_seat, 2)
        payment_ref = f"PAY-{request.trip_id}-{request.customer_id}"

        try:
            payment_result = self.payment_gateway.charge(
                request.customer_id, total_amount, payment_ref
            )
        except Exception as exc:
            raise PaymentFailedError(f"Payment gateway error: {exc}") from exc

        if not payment_result or payment_result.get("status") != "SUCCESS":
            reason = payment_result.get("reason", "Declined") if isinstance(payment_result, dict) else "Invalid response"
            raise PaymentFailedError(f"Payment failed: {reason}")

        booking_payload = {
            "trip_id": request.trip_id,
            "customer_id": request.customer_id,
            "seats": request.seats_requested,
            "total_amount": total_amount,
            "transaction_id": payment_result.get("transaction_id"),
            "status": "CONFIRMED",
        }

        try:
            booking_id = self.booking_dao.save_booking(booking_payload)
        except Exception as exc:
            raise DatabasePersistenceError(f"Failed to persist booking: {exc}") from exc

        return {
            "booking_id": booking_id,
            "trip_id": request.trip_id,
            "customer_id": request.customer_id,
            "seats": request.seats_requested,
            "total_amount": total_amount,
            "transaction_id": payment_result.get("transaction_id"),
            "status": "CONFIRMED",
        }
