import unittest
from datetime import datetime, timedelta

from entity.customer import Customer
from entity.restaurant import Restaurant
from entity.menu_item import MenuItem
from entity.rider import Rider
from entity.order import Order
from entity.order_item import OrderItem

from dao.in_memory_services import (
    InMemoryCustomerService,
    InMemoryRestaurantService,
    InMemoryMenuItemService,
    InMemoryRiderService,
    InMemoryOrderService,
    InMemoryOrderItemService,
    InMemoryPaymentService
)

from exception.custom_exceptions import (
    EmptyOrderException,
    RestaurantAtCapacityException,
    RiderUnavailableException,
    InvalidMenuItemException,
    PaymentDeclinedException,
    DeliveryTimeoutException,
    OrderNotFoundException
)


class TestInMemoryServices(unittest.TestCase):

    def setUp(self):
        self.customer = Customer(
            1, "Deena", "TA", "9876543210", "Chennai"
        )

        self.restaurant = Restaurant(
            1, "Green Bowl", "Healthy", "Chennai", 5
        )

        self.item = MenuItem(1, "Paneer Rice", 150)
        self.restaurant.menu.append(self.item)

        self.rider = Rider(
            1, "Arun", "Kumar", "9876543211",
            "Bike", "Available"
        )

        self.customer_service = InMemoryCustomerService()
        self.restaurant_service = InMemoryRestaurantService()
        self.menu_service = InMemoryMenuItemService()
        self.rider_service = InMemoryRiderService()
        self.order_service = InMemoryOrderService()
        self.order_item_service = InMemoryOrderItemService()
        self.payment_service = InMemoryPaymentService()

    def create_order(self, order_id=1):
        order_item = OrderItem(1, self.item, 2)

        return Order(
            order_id,
            self.customer,
            self.restaurant,
            [order_item]
        )

    # Customer service

    def test_customer_crud(self):
        self.customer_service.add_customer(self.customer)

        self.assertEqual(
            self.customer_service.get_customer_by_id(1),
            self.customer
        )

        updated = Customer(
            1, "Deena", "Thomas", "9876543210", "Nagercoil"
        )

        self.assertTrue(
            self.customer_service.update_customer(updated)
        )

        self.assertEqual(
            self.customer_service.get_customer_by_id(1).last_name,
            "Thomas"
        )

        self.assertTrue(self.customer_service.delete_customer(1))
        self.assertEqual(self.customer_service.get_all_customers(), [])

    # Restaurant service

    def test_restaurant_crud(self):
        self.restaurant_service.add_restaurant(self.restaurant)

        self.assertEqual(
            self.restaurant_service.get_restaurant_by_id(1),
            self.restaurant
        )

        self.assertEqual(
            len(self.restaurant_service.get_all_restaurants()), 1
        )

        self.assertTrue(
            self.restaurant_service.delete_restaurant(1)
        )

    # Menu item service

    def test_menu_item_crud(self):
        self.menu_service.add_menu_item(self.item)

        self.assertEqual(
            self.menu_service.get_menu_item_by_id(1),
            self.item
        )

        updated = MenuItem(1, "Paneer Fried Rice", 180)

        self.assertTrue(self.menu_service.update_menu_item(updated))
        self.assertEqual(
            self.menu_service.get_menu_item_by_id(1).price,
            180
        )

        self.assertTrue(self.menu_service.delete_menu_item(1))

    # Rider service

    def test_rider_crud(self):
        self.rider_service.add_rider(self.rider)

        self.assertEqual(
            self.rider_service.get_rider_by_id(1),
            self.rider
        )

        self.assertTrue(self.rider_service.delete_rider(1))

    def test_busy_rider_assignment_rejected(self):
        self.rider.status = "BUSY"
        order = self.create_order()

        with self.assertRaises(RiderUnavailableException):
            self.rider_service.assign_rider(order, self.rider)

    def test_available_rider_assignment_succeeds(self):
        order = self.create_order()

        self.rider_service.assign_rider(order, self.rider)

        self.assertEqual(order.rider, self.rider)
        self.assertEqual(self.rider.status, "BUSY")

    # Order service

    def test_order_add_and_retrieve(self):
        order = self.create_order()

        self.order_service.add_order(order)

        self.assertEqual(
            self.order_service.get_order_by_id(1),
            order
        )
        self.assertEqual(self.restaurant.current_queue_size, 1)
        self.assertEqual(order.total_amount, 300)

    def test_empty_order_rejected(self):
        order = Order(
            1, self.customer, self.restaurant, []
        )

        with self.assertRaises(EmptyOrderException):
            self.order_service.add_order(order)

    def test_restaurant_capacity_rejected(self):
        self.restaurant.current_queue_size = 5
        order = self.create_order()

        with self.assertRaises(RestaurantAtCapacityException):
            self.order_service.add_order(order)

    def test_invalid_menu_item_rejected(self):
        another_restaurant = Restaurant(
            2, "Spice House", "Indian", "Chennai", 10
        )

        another_item = MenuItem(2, "Biryani", 200)

        order = Order(
            1,
            self.customer,
            self.restaurant,
            [OrderItem(1, another_item, 1)]
        )

        with self.assertRaises(InvalidMenuItemException):
            self.order_service.add_order(order)

        self.assertEqual(self.restaurant.current_queue_size, 0)

    def test_missing_order_raises_exception(self):
        with self.assertRaises(OrderNotFoundException) as context:
            self.order_service.get_order_by_id(999)

        self.assertEqual(
            str(context.exception),
            "Order with ID 999 was not found."
        )

    def test_order_delete(self):
        order = self.create_order()
        self.order_service.add_order(order)

        self.assertTrue(self.order_service.delete_order(1))
        self.assertEqual(self.restaurant.current_queue_size, 0)

    # Order item service

    def test_order_item_crud(self):
        order_item = OrderItem(1, self.item, 2)

        self.order_item_service.add_order_item(order_item)

        self.assertEqual(
            self.order_item_service.get_order_item_by_id(1),
            order_item
        )

        self.assertTrue(
            self.order_item_service.delete_order_item(1)
        )

    # Payment service

    def test_payment_success(self):
        order = self.create_order()

        result = self.payment_service.process_payment(
            order, True
        )

        self.assertTrue(result)
        self.assertEqual(order.status, "Confirmed")

    def test_payment_failure(self):
        order = self.create_order()

        with self.assertRaises(PaymentDeclinedException):
            self.payment_service.process_payment(order, False)

        self.assertEqual(order.status, "Placed")

    # Delivery timeout

    def test_delivery_timeout(self):
        order = self.create_order()
        order.order_date = datetime.now() - timedelta(hours=3)

        with self.assertRaises(DeliveryTimeoutException):
            self.order_service.check_delivery_timeouts(
                [order], 60
            )

    def test_delivery_completion_releases_restaurant_capacity(self):
        order = self.create_order()

        self.order_service.add_order(order)
        self.rider_service.add_rider(self.rider)
        self.rider_service.assign_rider(order, self.rider)

        self.assertEqual(self.restaurant.current_queue_size, 1)

        self.order_service.complete_delivery(order.order_id)

        self.assertEqual(order.status, "Delivered")
        self.assertEqual(self.restaurant.current_queue_size, 0)
        self.assertEqual(self.rider.status, "Available")
        self.assertIsNotNone(order.delivered_at)


if __name__ == "__main__":
    unittest.main()