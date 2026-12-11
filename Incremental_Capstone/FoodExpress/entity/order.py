from datetime import datetime

from exception.custom_exceptions import (
    EmptyOrderException,
    RiderUnavailableException
)


class Order:

    def __init__(self, order_id=0, customer=None, restaurant=None,
                 items=None, rider=None, status="Placed",
                 order_date=None, delivered_at=None):
        self.order_id = order_id
        self.customer = customer
        self.restaurant = restaurant
        self.items = items if items is not None else []
        self.rider = rider
        self.status = status
        self.order_date = order_date or datetime.now()
        self.delivered_at = delivered_at

    def add_item(self, order_item):
        self.items.append(order_item)

    def calculate_total(self):
        if not self.items:
            raise EmptyOrderException(
                "An order must contain at least one item."
            )

        return sum(item.subtotal() for item in self.items)

    def assign_rider(self, rider):
        if rider is None or rider.status.strip().upper() != "AVAILABLE":
            raise RiderUnavailableException(
                "Cannot assign an unavailable rider."
            )

        if rider.current_order is not None:
            raise RiderUnavailableException(
                "Rider already has an active delivery."
            )

        rider.accept_order(self)
        self.rider = rider

    def mark_delivered(self):
        self.status = "Delivered"
        self.delivered_at = datetime.now()

    def __str__(self):
        return f"Order({self.order_id}, {self.status})"