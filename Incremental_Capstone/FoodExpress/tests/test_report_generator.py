import unittest
from datetime import datetime, timedelta

from entity.customer import Customer
from entity.restaurant import Restaurant
from entity.menu_item import MenuItem
from entity.order import Order
from entity.order_item import OrderItem
from entity.rider import Rider
from dao.report_generator import ReportGenerator


class TestReportGenerator(unittest.TestCase):

    def setUp(self):
        self.customer = Customer(
            1, "Alice", "Brown", "9876543210", "Chennai"
        )

        self.restaurant = Restaurant(
            1, "Green Bowl", "Healthy", "Chennai", 20
        )

        self.item1 = MenuItem(1, "Paneer Rice", 150)
        self.item2 = MenuItem(2, "Veg Wrap", 100)

        self.order1 = Order(
            1, self.customer, self.restaurant,
            [OrderItem(1, self.item1, 2)]
        )

        self.order2 = Order(
            2, self.customer, self.restaurant,
            [
                OrderItem(2, self.item1, 1),
                OrderItem(3, self.item2, 2)
            ]
        )

    def test_top_selling_items(self):
        result = ReportGenerator.get_top_selling_items(
            [self.order1, self.order2], 2
        )

        self.assertEqual(result[0], (self.item1, 3))
        self.assertEqual(result[1], (self.item2, 2))

    def test_busiest_restaurants(self):
        result = ReportGenerator.get_busiest_restaurants(
            [self.order1, self.order2], 1
        )

        self.assertEqual(result[0], (self.restaurant, 2))

    def test_average_delivery_time(self):
        start = datetime(2026, 11, 20, 10, 0)
        end = start + timedelta(minutes=40)

        self.order1.order_date = start
        self.order1.delivered_at = end
        self.order1.status = "Delivered"

        result = ReportGenerator.get_average_delivery_time_by_restaurant(
            [self.order1]
        )

        self.assertEqual(result[0][0], self.restaurant)
        self.assertEqual(result[0][1], 40)

    def test_idle_riders(self):
        rider = Rider(
            1, "Arun", "Kumar", "9876543211",
            "Bike", "Available"
        )

        now = datetime.now()
        rider.available_since = now - timedelta(minutes=60)

        result = ReportGenerator.get_idle_riders(
            [rider], 30, now
        )

        self.assertIn(rider, result)

    def test_revenue_by_restaurant(self):
        result = ReportGenerator.get_revenue_by_restaurant(
            [self.order1, self.order2]
        )

        self.assertEqual(result[0][0], self.restaurant)
        self.assertEqual(result[0][1], 650.0)

    def test_frequent_customers(self):
        result = ReportGenerator.get_frequent_customers(
            [self.order1, self.order2], 1
        )

        self.assertEqual(result[0], (self.customer, 2))

    def test_empty_input(self):
        self.assertEqual(
            ReportGenerator.get_top_selling_items([], 5), []
        )
        self.assertEqual(
            ReportGenerator.get_busiest_restaurants([], 5), []
        )
        self.assertEqual(
            ReportGenerator.get_average_delivery_time_by_restaurant([]), []
        )
        self.assertEqual(
            ReportGenerator.get_idle_riders([]), []
        )
        self.assertEqual(
            ReportGenerator.get_revenue_by_restaurant([]), []
        )
        self.assertEqual(
            ReportGenerator.get_frequent_customers([], 1), []
        )


if __name__ == "__main__":
    unittest.main()