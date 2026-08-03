import unittest

from clickhouse_db import get_clickhouse_connection
from postgres_db import get_postgres_connection


class TestDatabaseConnections(unittest.TestCase):

    def test_postgres_connection(self):
        with get_postgres_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1 AS value")
                result = cursor.fetchone()

        self.assertEqual(result["value"], 1)

    def test_clickhouse_connection(self):
        client = get_clickhouse_connection()

        try:
            result = client.query("SELECT 1")
            value = result.result_rows[0][0]
        finally:
            client.close()

        self.assertEqual(value, 1)


if __name__ == "__main__":
    unittest.main()