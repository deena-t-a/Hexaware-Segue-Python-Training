import unittest
from uuid import uuid4

from entity.menu_item import MenuItem
from entity.rider import Rider

from dao.menu_item_service_impl import MenuItemServiceImpl
from dao.rider_service_impl import RiderServiceImpl
from dao.restaurant_service_impl import RestaurantServiceImpl


class TestMenuItemServiceDB(unittest.TestCase):

    def setUp(self):
        self.service = MenuItemServiceImpl()
        self.restaurant_service = RestaurantServiceImpl()
        self.unique_id = uuid4().hex[:8]

        restaurants = self.restaurant_service.get_all_restaurants()
        self.assertTrue(restaurants, "Seed at least one restaurant first.")
        self.restaurant_id = restaurants[0].restaurant_id

    def test_menu_item_crud_operations(self):
        item = MenuItem(
            item_name=f"FE Test {self.unique_id}",
            price=125.50,
            restaurant_id=self.restaurant_id
        )

        try:
            # ADD
            added = self.service.add_menu_item(item)
            self.assertGreater(added.item_id, 0)

            item_id = added.item_id

            # GET BY ID
            retrieved = self.service.get_menu_item_by_id(item_id)
            self.assertIsNotNone(retrieved)
            self.assertEqual(retrieved.item_name, item.item_name)
            self.assertEqual(retrieved.restaurant_id, self.restaurant_id)

            # GET ALL
            items = self.service.get_all_menu_items()
            self.assertTrue(any(x.item_id == item_id for x in items))

            # UPDATE
            item.item_name = f"Updated FE {self.unique_id}"
            item.price = 150.00

            self.assertTrue(self.service.update_menu_item(item))

            updated = self.service.get_menu_item_by_id(item_id)
            self.assertEqual(updated.item_name, item.item_name)
            self.assertEqual(updated.price, 150.00)

            # DELETE
            self.assertTrue(self.service.delete_menu_item(item_id))
            self.assertIsNone(self.service.get_menu_item_by_id(item_id))

        finally:
            if item.item_id:
                self.service.delete_menu_item(item.item_id)


class TestRiderServiceDB(unittest.TestCase):

    def setUp(self):
        self.service = RiderServiceImpl()
        self.unique_id = uuid4().hex[:8]

    def test_rider_crud_operations(self):
        rider = Rider(
            first_name="FoodExpress",
            last_name=f"Test{self.unique_id}",
            vehicle_type="Bike",
            status="Available"
        )

        try:
            # ADD
            added = self.service.add_rider(rider)
            self.assertGreater(added.rider_id, 0)

            rider_id = added.rider_id

            # GET BY ID
            retrieved = self.service.get_rider_by_id(rider_id)
            self.assertIsNotNone(retrieved)
            self.assertEqual(retrieved.first_name, "FoodExpress")
            self.assertEqual(retrieved.status, "Available")

            # GET ALL
            riders = self.service.get_all_riders()
            self.assertTrue(any(x.rider_id == rider_id for x in riders))

            # UPDATE
            rider.vehicle_type = "Scooter"
            rider.status = "Busy"

            self.assertTrue(self.service.update_rider(rider))

            updated = self.service.get_rider_by_id(rider_id)
            self.assertEqual(updated.vehicle_type, "Scooter")
            self.assertEqual(updated.status, "Busy")

            # DELETE
            self.assertTrue(self.service.delete_rider(rider_id))
            self.assertIsNone(self.service.get_rider_by_id(rider_id))

        finally:
            if rider.rider_id:
                self.service.delete_rider(rider.rider_id)


if __name__ == "__main__":
    unittest.main()