from dao.restaurant_service import RestaurantService
from dao.database_context import DatabaseContext
from util.db_connection import DBConnection
from entity.restaurant import Restaurant
from exception.custom_exceptions import FoodExpressException


class RestaurantServiceImpl(RestaurantService):

    def __init__(self):
        self.connection = DBConnection.get_connection()
        self.db_context = DatabaseContext(self.connection)

    @staticmethod
    def _get_value(data, key):
        if isinstance(data, dict):
            return data[key]
        return getattr(data, key)

    @staticmethod
    def _map_restaurant(row):
        if row is None:
            return None

        return Restaurant(
            restaurant_id=row[0],
            name=row[1],
            cuisine=row[2],
            city=row[3],
            capacity_per_hour=row[4]
        )

    def get_restaurant_by_id(self, restaurant_id):
        query = """
            SELECT RestaurantID, Name, Cuisine, City, CapacityPerHour
            FROM Restaurant
            WHERE RestaurantID = ?
        """

        try:
            row = self.db_context.fetch_one(
                query, (restaurant_id,)
            )
            return self._map_restaurant(row)

        except Exception as exc:
            raise FoodExpressException(
                f"Failed to retrieve restaurant: {exc}"
            ) from exc

    def get_all_restaurants(self):
        query = """
            SELECT RestaurantID, Name, Cuisine, City, CapacityPerHour
            FROM Restaurant
            ORDER BY RestaurantID
        """

        try:
            rows = self.db_context.fetch_all(query)
            return [self._map_restaurant(row) for row in rows]

        except Exception as exc:
            raise FoodExpressException(
                f"Failed to retrieve restaurants: {exc}"
            ) from exc

    def add_restaurant(self, restaurant_data):
        query = """
            INSERT INTO Restaurant (Name, Cuisine, City, CapacityPerHour)
            OUTPUT INSERTED.RestaurantID
            VALUES (?, ?, ?, ?)
        """

        try:
            parameters = (
                self._get_value(restaurant_data, "name"),
                self._get_value(restaurant_data, "cuisine"),
                self._get_value(restaurant_data, "city"),
                self._get_value(restaurant_data, "capacity_per_hour")
            )

            if parameters[3] <= 0:
                raise ValueError("Capacity must be greater than zero.")

            with self.db_context.transaction() as cursor:
                cursor.execute(query, parameters)
                new_restaurant_id = cursor.fetchone()[0]

            restaurant_data.restaurant_id = new_restaurant_id
            return restaurant_data

        except Exception as exc:
            raise FoodExpressException(
                f"Failed to add restaurant: {exc}"
            ) from exc

    def update_restaurant(self, restaurant_data):
        query = """
            UPDATE Restaurant
            SET Name = ?,
                Cuisine = ?,
                City = ?,
                CapacityPerHour = ?
            WHERE RestaurantID = ?
        """

        try:
            parameters = (
                self._get_value(restaurant_data, "name"),
                self._get_value(restaurant_data, "cuisine"),
                self._get_value(restaurant_data, "city"),
                self._get_value(restaurant_data, "capacity_per_hour"),
                self._get_value(restaurant_data, "restaurant_id")
            )

            if parameters[3] <= 0:
                raise ValueError("Capacity must be greater than zero.")

            rows_affected = self.db_context.execute(query, parameters)
            return rows_affected > 0

        except Exception as exc:
            raise FoodExpressException(
                f"Failed to update restaurant: {exc}"
            ) from exc

    def delete_restaurant(self, restaurant_id):
        query = """
            DELETE FROM Restaurant
            WHERE RestaurantID = ?
        """

        try:
            rows_affected = self.db_context.execute(
                query, (restaurant_id,)
            )
            return rows_affected > 0

        except Exception as exc:
            raise FoodExpressException(
                f"Failed to delete restaurant: {exc}"
            ) from exc