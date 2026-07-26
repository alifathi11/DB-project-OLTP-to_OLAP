import unittest
from datetime import datetime

from config import AUDIT_CONFIG
from postgres_db import (
    get_postgres_connection,
    read_audit_records,
)


class TestPostgresAudit(unittest.TestCase):

    def setUp(self):
        with get_postgres_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    TRUNCATE TABLE audit_log, reviews
                    RESTART IDENTITY CASCADE
                    """
                )

                cursor.execute(
                    """
                    INSERT INTO reviews (
                        review_id,
                        product_id,
                        user_id,
                        star,
                        description,
                        is_public,
                        like_count,
                        dislike_count,
                        is_liked_by_current_user,
                        attachments,
                        created_at,
                        updated_at
                    )
                    VALUES (
                        %s, %s, %s, %s, %s, %s,
                        %s, %s, %s, %s, %s, %s
                    )
                    """,
                    (
                        1001,
                        2001,
                        3001,
                        5,
                        "تست PostgreSQL",
                        True,
                        2,
                        0,
                        False,
                        "{'photos': [], 'video': None}",
                        datetime(2024, 4, 3, 10, 0),
                        datetime(2024, 4, 3, 11, 0),
                    ),
                )

    def test_read_audit_records(self):
        records = read_audit_records(
            last_audit_id=0,
            batch_size=500,
        )

        self.assertEqual(len(records), 1)

        first_record = records[0]

        self.assertIn(AUDIT_CONFIG["id_column"], first_record)
        self.assertIn(
            AUDIT_CONFIG["source_table_column"],
            first_record,
        )
        self.assertIn(
            AUDIT_CONFIG["operation_column"],
            first_record,
        )
        self.assertIn(
            AUDIT_CONFIG["old_data_column"],
            first_record,
        )
        self.assertIn(
            AUDIT_CONFIG["data_column"],
            first_record,
        )
        self.assertIn(
            AUDIT_CONFIG["changed_at_column"],
            first_record,
        )

        self.assertEqual(first_record["audit_id"], 1)
        self.assertEqual(first_record["table_name"], "reviews")
        self.assertEqual(first_record["operation"], "INSERT")
        self.assertIsNone(first_record["old_data"])
        self.assertEqual(
            first_record["new_data"]["review_id"],
            1001,
        )

    def tearDown(self):
        with get_postgres_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    TRUNCATE TABLE audit_log, reviews
                    RESTART IDENTITY CASCADE
                    """
                )


if __name__ == "__main__":
    unittest.main()