
from entity.person import Person


class Customer(Person):

    def __init__(self, customer_id=0, first_name="", last_name="",
                 phone="Not provided", address=""):
        super().__init__(first_name, last_name, phone)
        self.customer_id = customer_id
        self.address = address
        self._order_history = []

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}".strip()

    @property
    def order_history(self):
        return self._order_history

    def place_order(self, order):
        order.customer = self
        self._order_history.append(order)

    def __str__(self):
        return f"Customer({self.customer_id}, {self.get_full_name()})"
