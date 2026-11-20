from datetime import datetime, timedelta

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


class CollectionService:
    """Common CRUD operations for services using in-memory lists."""

    def __init__(self, id_attribute):
        self._records = []
        self._id_attribute = id_attribute

    def _get_id(self, record):
        return getattr(record, self._id_attribute)

    def _find(self, record_id):
        for record in self._records:
            if self._get_id(record) == record_id:
                return record
        return None

    def _add(self, record):
        record_id = self._get_id(record)

        if self._find(record_id) is not None:
            raise ValueError(f"Record with ID {record_id} already exists.")

        self._records.append(record)
        return record

    def _get_all(self):
        return self._records.copy()

    def _update(self, record):
        record_id = self._get_id(record)

        for index, existing in enumerate(self._records):
            if self._get_id(existing) == record_id:
                self._records[index] = record
                return True

        return False

    def _delete(self, record_id):
        record = self._find(record_id)

        if record is None:
            return False

        self._records.remove(record)
        return True


class InMemoryCustomerService(CollectionService, CustomerService):

    def __init__(self):
        CollectionService.__init__(self, "customer_id")

    def get_customer_by_id(self, customer_id):
        return self._find(customer_id)

    def get_all_customers(self):
        return self._get_all()

    def add_customer(self, customer_data):
        return self._add(customer_data)

    def update_customer(self, customer_data):
        return self._update(customer_data)

    def delete_customer(self, customer_id):
        return self._delete(customer_id)


class InMemoryRestaurantService(CollectionService, RestaurantService):

    def __init__(self):
        CollectionService.__init__(self, "restaurant_id")

    def get_restaurant_by_id(self, restaurant_id):
        return self._find(restaurant_id)

    def get_all_restaurants(self):
        return self._get_all()

    def add_restaurant(self, restaurant_data):
        return self._add(restaurant_data)

    def update_restaurant(self, restaurant_data):
        return self._update(restaurant_data)

    def delete_restaurant(self, restaurant_id):
        return self._delete(restaurant_id)


class InMemoryMenuItemService(CollectionService, MenuItemService):

    def __init__(self):
        CollectionService.__init__(self, "item_id")

    def get_menu_item_by_id(self, menu_item_id):
        return self._find(menu_item_id)

    def get_all_menu_items(self):
        return self._get_all()

    def add_menu_item(self, menu_item_data):
        return self._add(menu_item_data)

    def update_menu_item(self, menu_item_data):
        return self._update(menu_item_data)

    def delete_menu_item(self, menu_item_id):
        return self._delete(menu_item_id)


class InMemoryRiderService(CollectionService, RiderService):

    def __init__(self):
        CollectionService.__init__(self, "rider_id")

    def get_rider_by_id(self, rider_id):
        return self._find(rider_id)

    def get_all_riders(self):
        return self._get_all()

    def add_rider(self, rider_data):
        return self._add(rider_data)

    def update_rider(self, rider_data):
        return self._update(rider_data)

    def delete_rider(self, rider_id):
        return self._delete(rider_id)

    def assign_rider(self, order, rider):
        if rider.status.upper() != "AVAILABLE":
            raise RiderUnavailableException(
                f"Rider {rider.rider_id} is not available."
            )

        order.assign_rider(rider)
        return order


class InMemoryOrderService(CollectionService, OrderService):

    def __init__(self):
        CollectionService.__init__(self, "order_id")

    def get_order_by_id(self, order_id):
        order = self._find(order_id)

        if order is None:
            raise OrderNotFoundException(
                f"Order with ID {order_id} was not found."
            )

        return order

    def get_all_orders(self):
        return self._get_all()

    def add_order(self, order_data):
        if not order_data.items:
            raise EmptyOrderException(
                "An order must contain at least one item."
            )

        restaurant = order_data.restaurant

        if restaurant is None:
            raise ValueError("Order must have a restaurant.")

        if restaurant.is_at_capacity():
            raise RestaurantAtCapacityException(
                f"Restaurant {restaurant.name} has reached its order capacity."
            )

        for order_item in order_data.items:
            if order_item.menu_item not in restaurant.menu:
                raise InvalidMenuItemException(
                    f"Menu item {order_item.menu_item.item_name} "
                    f"does not belong to {restaurant.name}."
                )

        total = order_data.calculate_total()
        order_data.total_amount = total

        self._add(order_data)
        restaurant.current_queue_size += 1

        return order_data

    def update_order(self, order_data):
        return self._update(order_data)

    def delete_order(self, order_id):
        order = self._find(order_id)

        if order is None:
            return False

        if (
            order.restaurant is not None
            and order.status.lower() != "delivered"
            and order.restaurant.current_queue_size > 0
        ):
            order.restaurant.current_queue_size -= 1

        return self._delete(order_id)

    def place_order(self, order_data):
        return self.add_order(order_data)

    def check_delivery_timeouts(self, orders, max_delivery_minutes):
        current_time = datetime.now()
        timed_out_orders = []

        for order in orders:
            if (
                order.status.lower() != "delivered"
                and current_time - order.order_date
                > timedelta(minutes=max_delivery_minutes)
            ):
                timed_out_orders.append(order)

        if timed_out_orders:
            raise DeliveryTimeoutException(
                f"{len(timed_out_orders)} order(s) exceeded "
                f"the {max_delivery_minutes}-minute delivery limit."
            )

        return timed_out_orders

    def complete_delivery(self, order_id):
        order = self.get_order_by_id(order_id)

        if order.rider is None:
            raise RiderUnavailableException(
                "Cannot complete an order without an assigned rider."
            )

        order.rider.complete_delivery()

        if (
            order.restaurant is not None
            and order.restaurant.current_queue_size > 0
        ):
            order.restaurant.current_queue_size -= 1

        return order

class InMemoryOrderItemService(CollectionService, OrderItemService):

    def __init__(self):
        CollectionService.__init__(self, "order_item_id")

    def get_order_item_by_id(self, order_item_id):
        return self._find(order_item_id)

    def get_all_order_items(self):
        return self._get_all()

    def add_order_item(self, order_item_data):
        if order_item_data.menu_item is None:
            raise InvalidMenuItemException(
                "Order item must reference a valid menu item."
            )

        return self._add(order_item_data)

    def update_order_item(self, order_item_data):
        return self._update(order_item_data)

    def delete_order_item(self, order_item_id):
        return self._delete(order_item_id)


class InMemoryPaymentService:

    def process_payment(self, order, payment_successful):
        if not payment_successful:
            raise PaymentDeclinedException(
                f"Payment failed for order {order.order_id}."
            )

        order.status = "Confirmed"
        return True