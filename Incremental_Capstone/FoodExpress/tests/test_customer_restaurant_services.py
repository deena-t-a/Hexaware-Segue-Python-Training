import unittest
from uuid import uuid4

from entity.customer import Customer
from entity.restaurant import Restaurant

from dao.customer_service_impl import CustomerServiceImpl
from dao.restaurant_service_impl import RestaurantServiceImpl


class TestCustomerServiceDB(unittest.TestCase):

    def setUp(self):
        self.service = CustomerServiceImpl()
        self.unique_id = uuid4().hex[:10]

    def test_customer_crud_operations(self):
        customer = Customer(
            first_name="FoodExpress",
            last_name="TestUser",
            phone=f"FE{self.unique_id}",
            address="Test Address, Chennai"
        )

        try:
            # ADD
            added_customer = self.service.add_customer(customer)
            self.assertGreater(added_customer.customer_id, 0)

            customer_id = added_customer.customer_id

            # GET BY ID
            retrieved = self.service.get_customer_by_id(customer_id)
            self.assertIsNotNone(retrieved)
            self.assertEqual(retrieved.first_name, "FoodExpress")
            self.assertEqual(retrieved.phone, customer.phone)

            # GET ALL
            customers = self.service.get_all_customers()
            self.assertTrue(
                any(c.customer_id == customer_id for c in customers)
            )

            # UPDATE
            customer.first_name = "UpdatedName"
            self.assertTrue(self.service.update_customer(customer))

            updated = self.service.get_customer_by_id(customer_id)
            self.assertEqual(updated.first_name, "UpdatedName")

            # DELETE
            self.assertTrue(self.service.delete_customer(customer_id))
            self.assertIsNone(
                self.service.get_customer_by_id(customer_id)
            )

        finally:
            if customer.customer_id:
                self.service.delete_customer(customer.customer_id)


class TestRestaurantServiceDB(unittest.TestCase):

    def setUp(self):
        self.service = RestaurantServiceImpl()
        self.unique_id = uuid4().hex[:10]

    def test_restaurant_crud_operations(self):
        restaurant = Restaurant(
            name=f"FE Test {self.unique_id}",
            cuisine="Test Cuisine",
            city="Chennai",
            capacity_per_hour=5
        )

        try:
            # ADD
            added_restaurant = self.service.add_restaurant(restaurant)
            self.assertGreater(added_restaurant.restaurant_id, 0)

            restaurant_id = added_restaurant.restaurant_id

            # GET BY ID
            retrieved = self.service.get_restaurant_by_id(restaurant_id)
            self.assertIsNotNone(retrieved)
            self.assertEqual(retrieved.name, restaurant.name)
            self.assertEqual(retrieved.cuisine, "Test Cuisine")

            # GET ALL
            restaurants = self.service.get_all_restaurants()
            self.assertTrue(
                any(r.restaurant_id == restaurant_id for r in restaurants)
            )

            # UPDATE
            restaurant.name = f"Updated FE {self.unique_id}"
            restaurant.capacity_per_hour = 10

            self.assertTrue(self.service.update_restaurant(restaurant))

            updated = self.service.get_restaurant_by_id(restaurant_id)
            self.assertEqual(updated.name, restaurant.name)
            self.assertEqual(updated.capacity_per_hour, 10)

            # DELETE
            self.assertTrue(self.service.delete_restaurant(restaurant_id))
            self.assertIsNone(
                self.service.get_restaurant_by_id(restaurant_id)
            )

        finally:
            if restaurant.restaurant_id:
                self.service.delete_restaurant(restaurant.restaurant_id)


if __name__ == "__main__":
    unittest.main()