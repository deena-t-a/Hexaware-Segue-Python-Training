class MenuItem:

    def __init__(self, item_id=0, item_name="", price=0.0,
                 restaurant_id=0):
        self.item_id = item_id
        self.restaurant_id = restaurant_id
        self.item_name = item_name
        self.price = price

    @property
    def price(self):
        return self._price

    @price.setter
    def price(self, value):
        if value < 0:
            raise ValueError("Price cannot be negative.")
        self._price = value

    def update_price(self, new_price):
        self.price = new_price

    def __str__(self):
        return f"{self.item_name} - Rs.{self.price:.2f}"