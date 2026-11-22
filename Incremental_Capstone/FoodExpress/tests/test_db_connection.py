
import unittest

from util.db_connection import DBConnection


class TestDBConnection(unittest.TestCase):

    def test_database_connection(self):
        connection = DBConnection.get_connection()

        cursor = connection.cursor()
        cursor.execute("SELECT DB_NAME(), @@SERVERNAME")

        result = cursor.fetchone()

        self.assertEqual(result[0], "FoodExpressDB")

        print("\nConnected database:", result[0])
        print("SQL Server instance:", result[1])

        cursor.close()

    @classmethod
    def tearDownClass(cls):
        DBConnection.close_connection()


if __name__ == "__main__":
    unittest.main()
