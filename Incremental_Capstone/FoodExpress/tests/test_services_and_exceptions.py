import unittest

from dao.customer_service import CustomerService
from dao.restaurant_service import RestaurantService
from dao.menu_item_service import MenuItemService
from dao.rider_service import RiderService
from dao.order_service import OrderService
from dao.order_item_service import OrderItemService

from exception.custom_exceptions import (
    EmptyOrderException,
    RestaurantAtCapacityException,
    RiderUnavailableException,
    InvalidMenuItemException,
    PaymentDeclinedException,
    DeliveryTimeoutException,
    OrderNotFoundException
)


class TestServiceInterfaces(unittest.TestCase):

    def test_service_classes_are_abstract(self):
        services = [
            CustomerService,
            RestaurantService,
            MenuItemService,
            RiderService,
            OrderService,
            OrderItemService
        ]

        for service in services:
            with self.assertRaises(TypeError):
                service()


class TestCustomExceptions(unittest.TestCase):

    def test_custom_exceptions_inherit_from_base(self):
        exceptions = [
            EmptyOrderException,
            RestaurantAtCapacityException,
            RiderUnavailableException,
            InvalidMenuItemException,
            PaymentDeclinedException,
            DeliveryTimeoutException,
            OrderNotFoundException
        ]

        for exception in exceptions:
            self.assertTrue(issubclass(exception, Exception))


if __name__ == "__main__":
    unittest.main()