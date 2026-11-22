
from contextlib import contextmanager


class DatabaseContext:

    def __init__(self, connection):
        self.connection = connection

    @contextmanager
    def transaction(self):
        cursor = self.connection.cursor()

        try:
            yield cursor
            self.connection.commit()

        except Exception:
            self.connection.rollback()
            raise

        finally:
            cursor.close()

    def fetch_one(self, query, parameters=()):
        cursor = self.connection.cursor()

        try:
            cursor.execute(query, parameters)
            return cursor.fetchone()

        finally:
            cursor.close()

    def fetch_all(self, query, parameters=()):
        cursor = self.connection.cursor()

        try:
            cursor.execute(query, parameters)
            return cursor.fetchall()

        finally:
            cursor.close()

    def execute(self, query, parameters=()):
        with self.transaction() as cursor:
            cursor.execute(query, parameters)
            return cursor.rowcount
