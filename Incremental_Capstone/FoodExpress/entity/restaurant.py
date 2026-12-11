from exception.custom_exceptions import RestaurantAtCapacityException


class Restaurant:

    def __init__(self, restaurant_id=0, name="", cuisine="",
                 city="", capacity_per_hour=1):
        self.restaurant_id = restaurant_id
        self.name = name
        self.cuisine = cuisine
        self.city = city
        self.capacity_per_hour = capacity_per_hour
        self.menu = []
        self.current_queue_size = 0

    @property
    def capacity_per_hour(self):
        return self._capacity_per_hour

    @capacity_per_hour.setter
    def capacity_per_hour(self, value):
        if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            raise ValueError("Capacity must be a positive integer.")

        self._capacity_per_hour = value

    def add_menu_item(self, item):
        self.menu.append(item)

    def is_at_capacity(self):
        return self.current_queue_size >= self.capacity_per_hour

    def accept_order(self, order):
        if self.is_at_capacity():
            raise RestaurantAtCapacityException(
                f"{self.name} has reached its order capacity."
            )

        self.current_queue_size += 1

    def __str__(self):
        return f"Restaurant({self.restaurant_id}, {self.name})"