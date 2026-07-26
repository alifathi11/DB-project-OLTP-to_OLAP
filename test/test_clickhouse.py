import unittest
from datetime import datetime

from clickhouse_db import (
    get_clickhouse_connection,
    insert_records,
)


class TestClickHouseInsert(unittest.TestCase):

    def test_insert_records(self):
        created_at = datetime(2024, 4, 3, 10, 30, 0)
        updated_at = datetime(2024, 4, 3, 11, 0, 0)

        records = [
            {
                "destination_table": "fact_reviews",
                "data": {
                    "review_id": 1001,
                    "product_id": 201,
                    "user_id": 301,
                    "star": 5,
                    "description": "تست اول",
                    "is_public": 1,
                    "like_count": 10,
                    "dislike_count": 0,
                    "is_liked_by_current_user": 1,
                    "attachments": "{'photos': [], 'video': None}",
                    "created_at": created_at,
                    "updated_at": updated_at,
                    "version": 1,
                },
            },
            {
                "destination_table": "fact_reviews",
                "data": {
                    "review_id": 1002,
                    "product_id": 202,
                    "user_id": 302,
                    "star": 4,
                    "description": "تست دوم",
                    "is_public": 1,
                    "like_count": 5,
                    "dislike_count": 1,
                    "is_liked_by_current_user": 0,
                    "attachments": "{'photos': [], 'video': None}",
                    "created_at": created_at,
                    "updated_at": updated_at,
                    "version": 2,
                },
            },
        ]

        client = get_clickhouse_connection()

        try:
            client.command("TRUNCATE TABLE fact_reviews")

            inserted_count = insert_records(records)

            result = client.query(
                """
                SELECT
                    review_id,
                    product_id,
                    user_id,
                    star,
                    description,
                    version
                FROM fact_reviews
                ORDER BY review_id
                """
            )

            self.assertEqual(inserted_count, 2)

            self.assertEqual(
                result.result_rows,
                [
                    (1001, 201, 301, 5, "تست اول", 1),
                    (1002, 202, 302, 4, "تست دوم", 2),
                ],
            )

        finally:
            client.command("TRUNCATE TABLE fact_reviews")
            client.close()


if __name__ == "__main__":
    unittest.main()