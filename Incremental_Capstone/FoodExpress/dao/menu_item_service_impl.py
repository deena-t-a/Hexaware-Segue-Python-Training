from dao.menu_item_service import MenuItemService
from dao.database_context import DatabaseContext
from util.db_connection import DBConnection
from entity.menu_item import MenuItem
from exception.custom_exceptions import FoodExpressException


class MenuItemServiceImpl(MenuItemService):

    def __init__(self):
        self.connection = DBConnection.get_connection()
        self.db_context = DatabaseContext(self.connection)

    @staticmethod
    def _get_value(data, key):
        if isinstance(data, dict):
            return data[key]
        return getattr(data, key)

    @staticmethod
    def _map_menu_item(row):
        if row is None:
            return None

        return MenuItem(
            item_id=row[0],
            item_name=row[2],
            price=float(row[3]),
            restaurant_id=row[1]
        )

    def get_menu_item_by_id(self, menu_item_id):
        query = """
            SELECT ItemID, RestaurantID, ItemName, Price
            FROM MenuItem
            WHERE ItemID = ?
        """

        try:
            row = self.db_context.fetch_one(query, (menu_item_id,))
            return self._map_menu_item(row)

        except Exception as exc:
            raise FoodExpressException(
                f"Failed to retrieve menu item: {exc}"
            ) from exc

    def get_all_menu_items(self):
        query = """
            SELECT ItemID, RestaurantID, ItemName, Price
            FROM MenuItem
            ORDER BY ItemID
        """

        try:
            rows = self.db_context.fetch_all(query)
            return [self._map_menu_item(row) for row in rows]

        except Exception as exc:
            raise FoodExpressException(
                f"Failed to retrieve menu items: {exc}"
            ) from exc

    def add_menu_item(self, menu_item_data):
        query = """
            INSERT INTO MenuItem (RestaurantID, ItemName, Price)
            OUTPUT INSERTED.ItemID
            VALUES (?, ?, ?)
        """

        try:
            parameters = (
                self._get_value(menu_item_data, "restaurant_id"),
                self._get_value(menu_item_data, "item_name"),
                self._get_value(menu_item_data, "price")
            )

            if parameters[0] <= 0:
                raise ValueError("A valid restaurant ID is required.")

            if parameters[2] < 0:
                raise ValueError("Price cannot be negative.")

            with self.db_context.transaction() as cursor:
                cursor.execute(query, parameters)
                new_item_id = cursor.fetchone()[0]

            menu_item_data.item_id = new_item_id
            return menu_item_data

        except Exception as exc:
            raise FoodExpressException(
                f"Failed to add menu item: {exc}"
            ) from exc

    def update_menu_item(self, menu_item_data):
        query = """
            UPDATE MenuItem
            SET RestaurantID = ?,
                ItemName = ?,
                Price = ?
            WHERE ItemID = ?
        """

        try:
            parameters = (
                self._get_value(menu_item_data, "restaurant_id"),
                self._get_value(menu_item_data, "item_name"),
                self._get_value(menu_item_data, "price"),
                self._get_value(menu_item_data, "item_id")
            )

            if parameters[0] <= 0:
                raise ValueError("A valid restaurant ID is required.")

            if parameters[2] < 0:
                raise ValueError("Price cannot be negative.")

            rows_affected = self.db_context.execute(query, parameters)
            return rows_affected > 0

        except Exception as exc:
            raise FoodExpressException(
                f"Failed to update menu item: {exc}"
            ) from exc

    def delete_menu_item(self, menu_item_id):
        query = """
            DELETE FROM MenuItem
            WHERE ItemID = ?
        """

        try:
            rows_affected = self.db_context.execute(
                query, (menu_item_id,)
            )
            return rows_affected > 0

        except Exception as exc:
            raise FoodExpressException(
                f"Failed to delete menu item: {exc}"
            ) from exc