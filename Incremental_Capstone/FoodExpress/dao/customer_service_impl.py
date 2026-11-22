from dao.customer_service import CustomerService
from dao.database_context import DatabaseContext
from util.db_connection import DBConnection
from entity.customer import Customer
from exception.custom_exceptions import FoodExpressException


class CustomerServiceImpl(CustomerService):

    def __init__(self):
        self.connection = DBConnection.get_connection()
        self.db_context = DatabaseContext(self.connection)

    @staticmethod
    def _get_value(data, key):
        if isinstance(data, dict):
            return data[key]
        return getattr(data, key)

    @staticmethod
    def _map_customer(row):
        if row is None:
            return None

        return Customer(
            customer_id=row[0],
            first_name=row[1],
            last_name=row[2],
            phone=row[3],
            address=row[4]
        )

    def get_customer_by_id(self, customer_id):
        query = """
            SELECT CustomerID, FirstName, LastName, Phone, Address
            FROM Customer
            WHERE CustomerID = ?
        """

        try:
            row = self.db_context.fetch_one(query, (customer_id,))
            return self._map_customer(row)
        except Exception as exc:
            raise FoodExpressException(
                f"Failed to retrieve customer: {exc}"
            ) from exc

    def get_all_customers(self):
        query = """
            SELECT CustomerID, FirstName, LastName, Phone, Address
            FROM Customer
            ORDER BY CustomerID
        """

        try:
            rows = self.db_context.fetch_all(query)
            return [self._map_customer(row) for row in rows]
        except Exception as exc:
            raise FoodExpressException(
                f"Failed to retrieve customers: {exc}"
            ) from exc

    def add_customer(self, customer_data):
        query = """
            INSERT INTO Customer (FirstName, LastName, Phone, Address)
            OUTPUT INSERTED.CustomerID
            VALUES (?, ?, ?, ?)
        """

        try:
            parameters = (
                self._get_value(customer_data, "first_name"),
                self._get_value(customer_data, "last_name"),
                self._get_value(customer_data, "phone"),
                self._get_value(customer_data, "address")
            )

            with self.db_context.transaction() as cursor:
                cursor.execute(query, parameters)
                new_customer_id = cursor.fetchone()[0]

            customer_data.customer_id = new_customer_id
            return customer_data

        except Exception as exc:
            raise FoodExpressException(
                f"Failed to add customer: {exc}"
            ) from exc

    def update_customer(self, customer_data):
        query = """
            UPDATE Customer
            SET FirstName = ?,
                LastName = ?,
                Phone = ?,
                Address = ?
            WHERE CustomerID = ?
        """

        try:
            parameters = (
                self._get_value(customer_data, "first_name"),
                self._get_value(customer_data, "last_name"),
                self._get_value(customer_data, "phone"),
                self._get_value(customer_data, "address"),
                self._get_value(customer_data, "customer_id")
            )

            rows_affected = self.db_context.execute(query, parameters)
            return rows_affected > 0

        except Exception as exc:
            raise FoodExpressException(
                f"Failed to update customer: {exc}"
            ) from exc

    def delete_customer(self, customer_id):
        query = """
            DELETE FROM Customer
            WHERE CustomerID = ?
        """

        try:
            rows_affected = self.db_context.execute(
                query, (customer_id,)
            )
            return rows_affected > 0

        except Exception as exc:
            raise FoodExpressException(
                f"Failed to delete customer: {exc}"
            ) from exc