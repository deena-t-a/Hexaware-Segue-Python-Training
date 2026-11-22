import unittest
from unittest.mock import MagicMock

from dao.database_context import DatabaseContext


class TestDatabaseContext(unittest.TestCase):

    def setUp(self):
        self.connection = MagicMock()
        self.cursor = MagicMock()
        self.connection.cursor.return_value = self.cursor

        self.db = DatabaseContext(self.connection)

    def test_fetch_one(self):
        self.cursor.fetchone.return_value = (1, "Deena")

        result = self.db.fetch_one(
            "SELECT * FROM Customer WHERE CustomerID = ?",
            (1,)
        )

        self.assertEqual(result, (1, "Deena"))
        self.cursor.execute.assert_called_once()
        self.cursor.close.assert_called_once()

    def test_fetch_all(self):
        self.cursor.fetchall.return_value = [(1,), (2,)]

        result = self.db.fetch_all("SELECT * FROM Customer")

        self.assertEqual(result, [(1,), (2,)])

    def test_execute_commits_transaction(self):
        self.db.execute(
            "DELETE FROM Customer WHERE CustomerID = ?",
            (1,)
        )

        self.connection.commit.assert_called_once()

    def test_transaction_rolls_back_on_error(self):
        with self.assertRaises(ValueError):
            with self.db.transaction():
                raise ValueError("Test error")

        self.connection.rollback.assert_called_once()


if __name__ == "__main__":
    unittest.main()
