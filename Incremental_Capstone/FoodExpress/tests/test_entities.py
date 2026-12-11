
import unittest
from datetime import datetime

from entity.customer import Customer
from entity.rider import Rider
from entity.restaurant import Restaurant
from entity.menu_item import MenuItem
from entity.order import Order
from entity.order_item import OrderItem
from exception.custom_exceptions import (
    EmptyOrderException,
    RiderUnavailableException,
    RestaurantAtCapacityException
)


class TestFoodExpressEntities(unittest.TestCase):

    def setUp(self):
        self.customer = Customer(
            1, "Alice", "Brown", "9876543210", "Chennai"
        )

        self.restaurant = Restaurant(
            1, "Spice Garden", "South Indian", "Chennai", 10
        )

        self.menu_item = MenuItem(1, "Mini Meals", 120)

        self.rider = Rider(
            1, "Arun", "Kumar", "9876543211", "Bike", "Available"
        )

    def test_customer_full_name(self):
        self.assertEqual(self.customer.get_full_name(), "Alice Brown")

    def test_blank_phone_rejected(self):
        with self.assertRaises(ValueError):
            self.customer.phone = " "

    def test_menu_item_price_update(self):
        self.menu_item.update_price(150)
        self.assertEqual(self.menu_item.price, 150)

    def test_negative_price_rejected(self):
        with self.assertRaises(ValueError):
            self.menu_item.update_price(-50)

    def test_order_item_subtotal(self):
        item = OrderItem(1, self.menu_item, 2)
        self.assertEqual(item.subtotal(), 240)

    def test_invalid_quantity_rejected(self):
        with self.assertRaises(ValueError):
            OrderItem(1, self.menu_item, 0)

    def test_empty_order_rejected(self):
        order = Order(1)

        with self.assertRaisesRegex(
            EmptyOrderException,
            "An order must contain at least one item."
        ):
            order.calculate_total()

    def test_order_total(self):
        order = Order(1)
        order.add_item(OrderItem(1, self.menu_item, 2))
        self.assertEqual(order.calculate_total(), 240)

    def test_rider_accepts_order(self):
        order = Order(1)
        order.add_item(OrderItem(1, self.menu_item, 1))

        self.rider.accept_order(order)

        self.assertEqual(self.rider.status, "BUSY")
        self.assertIs(self.rider.current_order, order)

    def test_busy_rider_rejected(self):
        order = Order(1)
        self.rider.status = "BUSY"

        with self.assertRaisesRegex(
            RiderUnavailableException,
            "Rider is not available to accept a new order."
        ):
            self.rider.accept_order(order)

    def test_rider_completes_delivery(self):
        order = Order(1)
        order.add_item(OrderItem(1, self.menu_item, 1))

        self.rider.accept_order(order)
        self.rider.complete_delivery()

        self.assertEqual(order.status, "Delivered")
        self.assertEqual(self.rider.status, "Available")
        self.assertIsNone(self.rider.current_order)

    def test_restaurant_accepts_order(self):
        order = Order(1)
        self.restaurant.accept_order(order)

        self.assertEqual(self.restaurant.current_queue_size, 1)

    def test_restaurant_capacity(self):
        restaurant = Restaurant(1, "Test", "Indian", "Chennai", 1)
        restaurant.accept_order(Order(1))

        with self.assertRaisesRegex(
            RestaurantAtCapacityException,
            "Test has reached its order capacity."
        ):
            restaurant.accept_order(Order(2))

    def test_customer_places_order(self):
        order = Order(1)
        self.customer.place_order(order)

        self.assertIs(order.customer, self.customer)
        self.assertEqual(len(self.customer.order_history), 1)

    def test_order_timestamp_defaults_and_custom_values(self):
        order = Order(1)
        delivered_at = datetime(2026, 11, 20, 20, 30)
        custom_order = Order(2, order_date=delivered_at, delivered_at=delivered_at)

        self.assertIsInstance(order.order_date, datetime)
        self.assertIsNone(order.delivered_at)
        self.assertEqual(custom_order.order_date, delivered_at)
        self.assertEqual(custom_order.delivered_at, delivered_at)

    def test_rider_available_since_updates_on_completion(self):
        old_timestamp = datetime(2020, 1, 1)
        self.rider.available_since = old_timestamp
        order = Order(1)
        order.add_item(OrderItem(1, self.menu_item, 1))

        self.rider.accept_order(order)
        self.rider.complete_delivery()

        self.assertIsInstance(self.rider.available_since, datetime)
        self.assertNotEqual(self.rider.available_since, old_timestamp)

    def test_runtime_polymorphism(self):
        people = [
            Customer(1, "Alice", "Brown", "9876543210", "Chennai"),
            Rider(1, "Arun", "Kumar", "9876543211", "Bike", "Available")
        ]

        names = [person.get_full_name() for person in people]

        self.assertEqual(names, ["Alice Brown", "Arun Kumar"])

if __name__ == "__main__":
    unittest.main()
