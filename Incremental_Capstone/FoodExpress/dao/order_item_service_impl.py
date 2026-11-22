
from dao.order_item_service import OrderItemService
from dao.database_context import DatabaseContext
from dao.menu_item_service_impl import MenuItemServiceImpl
from util.db_connection import DBConnection
from entity.order_item import OrderItem
from exception.custom_exceptions import FoodExpressException


class OrderItemServiceImpl(OrderItemService):

    def __init__(self):
        self.connection = DBConnection.get_connection()
        self.db_context = DatabaseContext(self.connection)
        self.menu_item_service = MenuItemServiceImpl()

    @staticmethod
    def _map_order_item(row, menu_item_service):
        if row is None:
            return None

        menu_item = menu_item_service.get_menu_item_by_id(row[2])

        return OrderItem(
            order_item_id=row[0],
            order_id=row[1],
            menu_item=menu_item,
            quantity=row[3]
        )

    def get_order_item_by_id(self, order_item_id):
        query = """
            SELECT OrderItemID, OrderID, ItemID, Quantity
            FROM OrderItem
            WHERE OrderItemID = ?
        """
        try:
            row = self.db_context.fetch_one(query, (order_item_id,))
            return self._map_order_item(row, self.menu_item_service)
        except Exception as exc:
            raise FoodExpressException(
                f"Failed to retrieve order item: {exc}"
            ) from exc

    def get_all_order_items(self):
        query = """
            SELECT OrderItemID, OrderID, ItemID, Quantity
            FROM OrderItem
            ORDER BY OrderItemID
        """
        try:
            rows = self.db_context.fetch_all(query)
            return [
                self._map_order_item(row, self.menu_item_service)
                for row in rows
            ]
        except Exception as exc:
            raise FoodExpressException(
                f"Failed to retrieve order items: {exc}"
            ) from exc

    def add_order_item(self, order_item_data):
        query = """
            INSERT INTO OrderItem (OrderID, ItemID, Quantity)
            OUTPUT INSERTED.OrderItemID
            VALUES (?, ?, ?)
        """
        try:
            if order_item_data.order_id <= 0:
                raise ValueError("A valid order ID is required.")

            if order_item_data.menu_item is None:
                raise ValueError("A menu item is required.")

            parameters = (
                order_item_data.order_id,
                order_item_data.menu_item.item_id,
                order_item_data.quantity
            )

            with self.db_context.transaction() as cursor:
                cursor.execute(query, parameters)
                order_item_data.order_item_id = cursor.fetchone()[0]

            return order_item_data

        except Exception as exc:
            raise FoodExpressException(
                f"Failed to add order item: {exc}"
            ) from exc

    def update_order_item(self, order_item_data):
        query = """
            UPDATE OrderItem
            SET OrderID = ?, ItemID = ?, Quantity = ?
            WHERE OrderItemID = ?
        """
        try:
            if order_item_data.order_id <= 0:
                raise ValueError("A valid order ID is required.")

            if order_item_data.menu_item is None:
                raise ValueError("A menu item is required.")

            parameters = (
                order_item_data.order_id,
                order_item_data.menu_item.item_id,
                order_item_data.quantity,
                order_item_data.order_item_id
            )

            rows_affected = self.db_context.execute(query, parameters)
            return rows_affected > 0

        except Exception as exc:
            raise FoodExpressException(
                f"Failed to update order item: {exc}"
            ) from exc

    def delete_order_item(self, order_item_id):
        query = "DELETE FROM OrderItem WHERE OrderItemID = ?"

        try:
            rows_affected = self.db_context.execute(
                query, (order_item_id,)
            )
            return rows_affected > 0

        except Exception as exc:
            raise FoodExpressException(
                f"Failed to delete order item: {exc}"
            ) from exc

    def get_items_for_order(self, order_id):
        query = """
            SELECT OrderItemID, OrderID, ItemID, Quantity
            FROM OrderItem
            WHERE OrderID = ?
            ORDER BY OrderItemID
        """
        try:
            rows = self.db_context.fetch_all(query, (order_id,))
            return [
                self._map_order_item(row, self.menu_item_service)
                for row in rows
            ]
        except Exception as exc:
            raise FoodExpressException(
                f"Failed to retrieve items for order: {exc}"
            ) from exc
