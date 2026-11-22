import pyodbc
from util.property_util import PropertyUtil


class DBConnection:

    connection = None

    @staticmethod
    def get_connection():
        if DBConnection.connection is None:
            try:
                connection_string = PropertyUtil.get_property_string()
                DBConnection.connection = pyodbc.connect(
                    connection_string,
                    timeout=10
                )
            except pyodbc.Error as error:
                raise ConnectionError(
                    f"Unable to connect to SQL Server: {error}"
                ) from error

        return DBConnection.connection

    @staticmethod
    def close_connection():
        if DBConnection.connection is not None:
            DBConnection.connection.close()
            DBConnection.connection = None
