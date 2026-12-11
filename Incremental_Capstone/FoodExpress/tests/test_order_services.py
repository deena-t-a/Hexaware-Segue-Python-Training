
import unittest
from uuid import uuid4

from entity.order import Order
from entity.order_item import OrderItem

from dao.customer_service_impl import CustomerServiceImpl
from dao.restaurant_service_impl import RestaurantServiceImpl
from dao.menu_item_service_impl import MenuItemServiceImpl
from dao.order_service_impl import OrderServiceImpl
from dao.order_item_service_impl import OrderItemServiceImpl
from util.db_connection import DBConnection

from exception.custom_exceptions import OrderNotFoundException


def _find_available_restaurant(restaurants, menu_items):
    """Return the first restaurant that has capacity and at least one menu item."""
    conn = DBConnection.get_connection()
    cursor = conn.cursor()
    for restaurant in restaurants:
        cursor.execute(
            """
            SELECT COUNT(*) FROM Orders
            WHERE RestaurantID = ?
              AND UPPER(Status) NOT IN ('DELIVERED', 'CANCELLED')
            """,
            (restaurant.restaurant_id,)
        )
        active = cursor.fetchone()[0]
        has_items = any(m.restaurant_id == restaurant.restaurant_id for m in menu_items)
        if active < restaurant.capacity_per_hour and has_items:
            return restaurant
    return None


class OrderServiceIntegrationTests(unittest.TestCase):

    def setUp(self):
        self.customer_service = CustomerServiceImpl()
        self.restaurant_service = RestaurantServiceImpl()
        self.menu_item_service = MenuItemServiceImpl()
        self.order_service = OrderServiceImpl()

        customers = self.customer_service.get_all_customers()
        restaurants = self.restaurant_service.get_all_restaurants()
        all_menu_items = self.menu_item_service.get_all_menu_items()

        self.assertTrue(customers, "Seed customers before running tests.")
        self.assertTrue(restaurants, "Seed restaurants before running tests.")

        self.customer = customers[0]
        self.restaurant = _find_available_restaurant(restaurants, all_menu_items)
        self.assertIsNotNone(self.restaurant, "No restaurant with available capacity found.")

        matching_items = [
            item for item in all_menu_items
            if item.restaurant_id == self.restaurant.restaurant_id
        ]

        self.assertTrue(
            matching_items,
            "Seed a menu item for the selected restaurant."
        )

        self.menu_item = matching_items[0]
        self.order = None

    def test_order_crud_operations(self):
        order = Order(
            customer=self.customer,
            restaurant=self.restaurant,
            items=[
                OrderItem(menu_item=self.menu_item, quantity=2)
            ],
            status="Placed"
        )

        try:
            # CREATE
            added = self.order_service.add_order(order)
            self.assertGreater(added.order_id, 0)

            order_id = added.order_id

            # READ BY ID
            retrieved = self.order_service.get_order_by_id(order_id)
            self.assertIsNotNone(retrieved)
            self.assertEqual(retrieved.customer.customer_id,
                             self.customer.customer_id)
            self.assertEqual(len(retrieved.items), 1)
            self.assertEqual(retrieved.items[0].quantity, 2)

            # READ ALL
            all_orders = self.order_service.get_all_orders()
            self.assertTrue(
                any(item.order_id == order_id for item in all_orders)
            )

            # UPDATE
            retrieved.status = "Confirmed"
            retrieved.items[0].quantity = 3

            self.assertTrue(self.order_service.update_order(retrieved))

            updated = self.order_service.get_order_by_id(order_id)
            self.assertEqual(updated.status, "Confirmed")
            self.assertEqual(updated.items[0].quantity, 3)

            # DELETE
            self.assertTrue(self.order_service.delete_order(order_id))
            with self.assertRaisesRegex(
                OrderNotFoundException,
                f"Order with ID {order_id} was not found."
            ):
                self.order_service.get_order_by_id(order_id)

        finally:
            if order.order_id:
                self.order_service.delete_order(order.order_id)


class OrderItemServiceIntegrationTests(unittest.TestCase):

    def setUp(self):
        self.customer_service = CustomerServiceImpl()
        self.restaurant_service = RestaurantServiceImpl()
        self.menu_item_service = MenuItemServiceImpl()
        self.order_service = OrderServiceImpl()
        self.order_item_service = OrderItemServiceImpl()

        customers = self.customer_service.get_all_customers()
        restaurants = self.restaurant_service.get_all_restaurants()
        all_menu_items = self.menu_item_service.get_all_menu_items()

        self.assertTrue(customers, "Seed customers before running tests.")
        self.assertTrue(restaurants, "Seed restaurants before running tests.")

        self.customer = customers[0]
        self.restaurant = _find_available_restaurant(restaurants, all_menu_items)
        self.assertIsNotNone(self.restaurant, "No restaurant with available capacity found.")

        matching_items = [
            item for item in all_menu_items
            if item.restaurant_id == self.restaurant.restaurant_id
        ]

        self.assertTrue(
            matching_items,
            "Seed a menu item for the selected restaurant."
        )

        self.menu_item = matching_items[0]
        self.order = None

    def test_order_item_crud_operations(self):
        # Create a parent order first because OrderItem has an Order FK.
        self.order = Order(
            customer=self.customer,
            restaurant=self.restaurant,
            items=[
                OrderItem(menu_item=self.menu_item, quantity=1)
            ]
        )

        self.order_service.add_order(self.order)

        order_item = OrderItem(
            order_id=self.order.order_id,
            menu_item=self.menu_item,
            quantity=2
        )

        try:
            # CREATE
            added = self.order_item_service.add_order_item(order_item)
            self.assertGreater(added.order_item_id, 0)

            item_id = added.order_item_id

            # READ BY ID
            retrieved = self.order_item_service.get_order_item_by_id(item_id)
            self.assertIsNotNone(retrieved)
            self.assertEqual(retrieved.order_id, self.order.order_id)
            self.assertEqual(retrieved.quantity, 2)

            # READ ALL
            all_items = self.order_item_service.get_all_order_items()
            self.assertTrue(
                any(item.order_item_id == item_id for item in all_items)
            )

            # UPDATE
            retrieved.quantity = 4
            self.assertTrue(
                self.order_item_service.update_order_item(retrieved)
            )

            updated = self.order_item_service.get_order_item_by_id(item_id)
            self.assertEqual(updated.quantity, 4)

            # DELETE
            self.assertTrue(
                self.order_item_service.delete_order_item(item_id)
            )
            self.assertIsNone(
                self.order_item_service.get_order_item_by_id(item_id)
            )

        finally:
            if self.order.order_id:
                self.order_service.delete_order(self.order.order_id)


if __name__ == "__main__":
    unittest.main()
