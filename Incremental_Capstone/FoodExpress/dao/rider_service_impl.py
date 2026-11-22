from dao.rider_service import RiderService
from dao.database_context import DatabaseContext
from util.db_connection import DBConnection
from entity.rider import Rider
from exception.custom_exceptions import FoodExpressException


class RiderServiceImpl(RiderService):

    def __init__(self):
        self.connection = DBConnection.get_connection()
        self.db_context = DatabaseContext(self.connection)

    @staticmethod
    def _get_value(data, key):
        if isinstance(data, dict):
            return data[key]
        return getattr(data, key)

    @staticmethod
    def _map_rider(row):
        if row is None:
            return None

        return Rider(
            rider_id=row[0],
            first_name=row[1],
            last_name=row[2],
            vehicle_type=row[3],
            status=row[4]
        )

    def get_rider_by_id(self, rider_id):
        query = """
            SELECT RiderID, FirstName, LastName, VehicleType, Status
            FROM Rider
            WHERE RiderID = ?
        """

        try:
            row = self.db_context.fetch_one(query, (rider_id,))
            return self._map_rider(row)

        except Exception as exc:
            raise FoodExpressException(
                f"Failed to retrieve rider: {exc}"
            ) from exc

    def get_all_riders(self):
        query = """
            SELECT RiderID, FirstName, LastName, VehicleType, Status
            FROM Rider
            ORDER BY RiderID
        """

        try:
            rows = self.db_context.fetch_all(query)
            return [self._map_rider(row) for row in rows]

        except Exception as exc:
            raise FoodExpressException(
                f"Failed to retrieve riders: {exc}"
            ) from exc

    def add_rider(self, rider_data):
        query = """
            INSERT INTO Rider (FirstName, LastName, VehicleType, Status)
            OUTPUT INSERTED.RiderID
            VALUES (?, ?, ?, ?)
        """

        try:
            parameters = (
                self._get_value(rider_data, "first_name"),
                self._get_value(rider_data, "last_name"),
                self._get_value(rider_data, "vehicle_type"),
                self._get_value(rider_data, "status")
            )

            with self.db_context.transaction() as cursor:
                cursor.execute(query, parameters)
                new_rider_id = cursor.fetchone()[0]

            rider_data.rider_id = new_rider_id
            return rider_data

        except Exception as exc:
            raise FoodExpressException(
                f"Failed to add rider: {exc}"
            ) from exc

    def update_rider(self, rider_data):
        query = """
            UPDATE Rider
            SET FirstName = ?,
                LastName = ?,
                VehicleType = ?,
                Status = ?
            WHERE RiderID = ?
        """

        try:
            parameters = (
                self._get_value(rider_data, "first_name"),
                self._get_value(rider_data, "last_name"),
                self._get_value(rider_data, "vehicle_type"),
                self._get_value(rider_data, "status"),
                self._get_value(rider_data, "rider_id")
            )

            rows_affected = self.db_context.execute(query, parameters)
            return rows_affected > 0

        except Exception as exc:
            raise FoodExpressException(
                f"Failed to update rider: {exc}"
            ) from exc

    def delete_rider(self, rider_id):
        query = """
            DELETE FROM Rider
            WHERE RiderID = ?
        """

        try:
            rows_affected = self.db_context.execute(
                query, (rider_id,)
            )
            return rows_affected > 0

        except Exception as exc:
            raise FoodExpressException(
                f"Failed to delete rider: {exc}"
            ) from exc