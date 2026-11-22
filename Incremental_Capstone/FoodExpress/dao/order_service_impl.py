
from decimal import Decimal

from dao.order_service import OrderService
from dao.database_context import DatabaseContext
from dao.customer_service_impl import CustomerServiceImpl
from dao.restaurant_service_impl import RestaurantServiceImpl
from dao.rider_service_impl import RiderServiceImpl
from dao.order_item_service_impl import OrderItemServiceImpl
from util.db_connection import DBConnection
from entity.order import Order
from exception.custom_exceptions import FoodExpressException


class OrderServiceImpl(OrderService):

    def __init__(self):
        self.connection = DBConnection.get_connection()
        self.db_context = DatabaseContext(self.connection)

        self.customer_service = CustomerServiceImpl()
        self.restaurant_service = RestaurantServiceImpl()
        self.rider_service = RiderServiceImpl()
        self.order_item_service = OrderItemServiceImpl()

    def _map_order(self, row):
        if row is None:
            return None

        customer = self.customer_service.get_customer_by_id(row[1])
        restaurant = self.restaurant_service.get_restaurant_by_id(row[2])

        rider = None
        if row[3] is not None:
            rider = self.rider_service.get_rider_by_id(row[3])

        items = self.order_item_service.get_items_for_order(row[0])

        order = Order(
            order_id=row[0],
            customer=customer,
            restaurant=restaurant,
            items=items,
            rider=rider,
            status=row[5],
            order_date=row[4]
        )

        order.total_amount = Decimal(str(row[6]))
        return order

    def get_order_by_id(self, order_id):
        query = """
            SELECT OrderID, CustomerID, RestaurantID, RiderID,
                   OrderDate, Status, TotalAmount
            FROM Orders
            WHERE OrderID = ?
        """
        try:
            row = self.db_context.fetch_one(query, (order_id,))
            return self._map_order(row)

        except Exception as exc:
            raise FoodExpressException(
                f"Failed to retrieve order: {exc}"
            ) from exc

    def get_all_orders(self):
        query = """
            SELECT OrderID, CustomerID, RestaurantID, RiderID,
                   OrderDate, Status, TotalAmount
            FROM Orders
            ORDER BY OrderID
        """
        try:
            rows = self.db_context.fetch_all(query)
            return [self._map_order(row) for row in rows]

        except Exception as exc:
            raise FoodExpressException(
                f"Failed to retrieve orders: {exc}"
            ) from exc

    def add_order(self, order_data):
        order_query = """
            INSERT INTO Orders
                (CustomerID, RestaurantID, RiderID,
                 OrderDate, Status, TotalAmount)
            OUTPUT INSERTED.OrderID
            VALUES (?, ?, ?, ?, ?, ?)
        """

        item_query = """
            INSERT INTO OrderItem (OrderID, ItemID, Quantity)
            VALUES (?, ?, ?)
        """

        try:
            if order_data.customer is None:
                raise ValueError("An order must have a customer.")

            if order_data.restaurant is None:
                raise ValueError("An order must have a restaurant.")

            if not order_data.items:
                raise ValueError("An order must contain at least one item.")

            total = Decimal(str(order_data.calculate_total()))

            if total < 0:
                raise ValueError("Order total cannot be negative.")

            customer_id = order_data.customer.customer_id
            restaurant_id = order_data.restaurant.restaurant_id
            rider_id = (
                order_data.rider.rider_id
                if order_data.rider is not None else None
            )

            with self.db_context.transaction() as cursor:
                cursor.execute(
                    order_query,
                    (
                        customer_id,
                        restaurant_id,
                        rider_id,
                        order_data.order_date,
                        order_data.status,
                        total
                    )
                )

                new_order_id = cursor.fetchone()[0]

                for item in order_data.items:
                    if item.menu_item is None:
                        raise ValueError(
                            "Every order item must have a menu item."
                        )

                    if item.quantity <= 0:
                        raise ValueError(
                            "Order item quantity must be positive."
                        )

                    cursor.execute(
                        item_query,
                        (
                            new_order_id,
                            item.menu_item.item_id,
                            item.quantity
                        )
                    )

            order_data.order_id = new_order_id
            order_data.total_amount = total

            return order_data

        except Exception as exc:
            raise FoodExpressException(
                f"Failed to add order: {exc}"
            ) from exc

    def update_order(self, order_data):
        order_query = """
            UPDATE Orders
            SET CustomerID = ?, RestaurantID = ?, RiderID = ?,
                OrderDate = ?, Status = ?, TotalAmount = ?
            WHERE OrderID = ?
        """

        delete_items_query = """
            DELETE FROM OrderItem WHERE OrderID = ?
        """

        insert_item_query = """
            INSERT INTO OrderItem (OrderID, ItemID, Quantity)
            VALUES (?, ?, ?)
        """

        try:
            if order_data.customer is None or order_data.restaurant is None:
                raise ValueError(
                    "An order must have a customer and restaurant."
                )

            if not order_data.items:
                raise ValueError("An order must contain at least one item.")

            total = Decimal(str(order_data.calculate_total()))

            rider_id = (
                order_data.rider.rider_id
                if order_data.rider is not None else None
            )

            with self.db_context.transaction() as cursor:
                cursor.execute(
                    order_query,
                    (
                        order_data.customer.customer_id,
                        order_data.restaurant.restaurant_id,
                        rider_id,
                        order_data.order_date,
                        order_data.status,
                        total,
                        order_data.order_id
                    )
                )

                if cursor.rowcount == 0:
                    return False

                cursor.execute(delete_items_query, (order_data.order_id,))

                for item in order_data.items:
                    if item.menu_item is None or item.quantity <= 0:
                        raise ValueError("Invalid order item.")

                    cursor.execute(
                        insert_item_query,
                        (
                            order_data.order_id,
                            item.menu_item.item_id,
                            item.quantity
                        )
                    )

            order_data.total_amount = total
            return True

        except Exception as exc:
            raise FoodExpressException(
                f"Failed to update order: {exc}"
            ) from exc

    def delete_order(self, order_id):
        try:
            with self.db_context.transaction() as cursor:
                cursor.execute(
                    "DELETE FROM OrderItem WHERE OrderID = ?",
                    (order_id,)
                )

                cursor.execute(
                    "DELETE FROM Orders WHERE OrderID = ?",
                    (order_id,)
                )

                return cursor.rowcount > 0

        except Exception as exc:
            raise FoodExpressException(
                f"Failed to delete order: {exc}"
            ) from exc
