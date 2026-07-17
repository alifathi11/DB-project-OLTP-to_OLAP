import unittest 

from clickhouse_db import get_clickhouse_connection, insert_records

class TestClickHouseInsert(unittest.TestCase):

    def test_insert_records(self):
        records = [
            {
                "destination_table": "reviews",
                "data": {
                    "id": 1001,
                    "product_id": 201,
                    "star": 5,
                    "description": "تست اول",
                },
            },
            {
                "destination_table": "reviews",
                "data": {
                    "id": 1002,
                    "product_id": 202,
                    "star": 4,
                    "description": "تست دوم",
                },
            },
        ]

        client = get_clickhouse_connection()

        try: 
            client.command("TRUNCATE TABLE reviews")

            inserted_count = insert_records(records)

            result = client.query(
                """
                SELECT id, product_id, star, description
                FROM reviews
                ORDER BY id
                """
            )

            self.assertEqual(inserted_count, 2)

            self.assertEqual(
                result.result_rows,
                [
                    (1001, 201, 5, "تست اول"),
                    (1002, 202, 4, "تست دوم"),
                ],
            )

        finally:
            client.command("TRUNCATE TABLE reviews")
            client.close()

if __name__ == "__main__":
    unittest.main()