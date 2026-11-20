
from datetime import datetime

from entity.person import Person


class Rider(Person):

    def __init__(self, rider_id=0, first_name="", last_name="",
                 phone="Not provided", vehicle_type="Bike",
                 status="Offline"):
        super().__init__(first_name, last_name, phone)
        self.rider_id = rider_id
        self.vehicle_type = vehicle_type
        self.status = status
        self.available_since = datetime.now()
        self.current_order = None

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}".strip()

    def accept_order(self, order):
        if self.status.upper() in ("BUSY", "OFFLINE"):
            raise ValueError("Rider is not available.")

        self.current_order = order
        self.status = "BUSY"

    def complete_delivery(self):
        if self.current_order is None:
            raise ValueError("Rider has no active delivery.")

        self.current_order.mark_delivered()
        self.current_order = None
        self.status = "Available"
        self.available_since = datetime.now()

    def __str__(self):
        return f"Rider({self.rider_id}, {self.get_full_name()}, {self.status})"
