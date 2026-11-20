import unittest

from entity.rider import Rider
from entity.customer import Customer
from entity.restaurant import Restaurant
from entity.menu_item import MenuItem
from entity.order import Order
from entity.order_item import OrderItem

from dao.concurrency_demo import ConcurrencyDemo


class TestConcurrencyDemo(unittest.TestCase):

    def setUp(self):
        self.rider1 = Rider(
            1, "Arun", "Kumar", "9876543211",
            "Bike", "Available"
        )

        self.rider2 = Rider(
            2, "Bala", "Raj", "9876543212",
            "Bike", "Available"
        )

        self.rider3 = Rider(
            3, "Charan", "Das", "9876543213",
            "Bike", "BUSY"
        )

        self.customer = Customer(
            1, "Deena", "TA", "9876543210", "Chennai"
        )

        self.restaurant1 = Restaurant(
            1, "Green Bowl", "Healthy", "Chennai", 20
        )

        self.restaurant2 = Restaurant(
            2, "Spice House", "Indian", "Chennai", 20
        )

        self.item = MenuItem(1, "Paneer Rice", 150)

        self.order1 = Order(
            1, self.customer, self.restaurant1,
            [OrderItem(1, self.item, 1)]
        )

        self.order2 = Order(
            2, self.customer, self.restaurant2,
            [OrderItem(2, self.item, 2)]
        )

    def test_parallel_rider_matching(self):
        riders = [self.rider1, self.rider2, self.rider3]

        distances = {
            1: 5.0,
            2: 2.0,
            3: 1.0
        }

        result = ConcurrencyDemo.match_rider(
            riders, distances, max_distance_km=10
        )

        # Rider 3 is BUSY, so rider 2 is the closest eligible rider.
        self.assertEqual(result, self.rider2)

    def test_no_eligible_rider(self):
        result = ConcurrencyDemo.match_rider(
            [self.rider3],
            {3: 1.0}
        )

        self.assertIsNone(result)

    def test_multi_restaurant_fan_out(self):
        sub_orders = {
            "Green Bowl": self.order1,
            "Spice House": self.order2
        }

        def submit_order(order):
            return f"Order {order.order_id} confirmed"

        result = ConcurrencyDemo.submit_sub_orders(
            sub_orders, submit_order
        )

        self.assertEqual(len(result), 2)
        self.assertTrue(result["Green Bowl"]["confirmed"])
        self.assertTrue(result["Spice House"]["confirmed"])

    def test_fan_out_handles_failed_submission(self):
        sub_orders = {
            "Green Bowl": self.order1,
            "Spice House": self.order2
        }

        def submit_order(order):
            if order.order_id == 2:
                raise ValueError("Restaurant unavailable")

            return "Confirmed"

        result = ConcurrencyDemo.submit_sub_orders(
            sub_orders, submit_order
        )

        self.assertTrue(result["Green Bowl"]["confirmed"])
        self.assertFalse(result["Spice House"]["confirmed"])

    def test_delivery_eta_recalculation(self):
        active_orders = [self.order1, self.order2]

        def estimate_eta(order):
            return order.order_id * 10

        result = ConcurrencyDemo.recalculate_etas(
            active_orders, estimate_eta
        )

        self.assertEqual(result[1], 10)
        self.assertEqual(result[2], 20)

    def test_dashboard_load(self):
        result = ConcurrencyDemo.load_dashboard(
            queue_loader=lambda: 12,
            active_riders_loader=lambda: 5,
            revenue_loader=lambda: 8500.50
        )

        self.assertEqual(result["queue"], 12)
        self.assertEqual(result["active_riders"], 5)
        self.assertEqual(result["todays_revenue"], 8500.50)


if __name__ == "__main__":
    unittest.main()