import os
import unittest
from datetime import datetime

from clickhouse_db import get_clickhouse_connection
from config import (
    CHECKPOINT_FILE,
    RUNTIME_STATUS_FILE,
    DEFAULT_RUNTIME_CONFIG,
)
from pipeline import run_pipeline_once
from postgres_db import get_postgres_connection


class TestPipelineIntegration(unittest.TestCase):

    def setUp(self):
        os.makedirs(
            os.path.dirname(CHECKPOINT_FILE),
            exist_ok=True,
        )

        if os.path.exists(CHECKPOINT_FILE):
            os.remove(CHECKPOINT_FILE)

        if os.path.exists(RUNTIME_STATUS_FILE):
            os.remove(RUNTIME_STATUS_FILE)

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
                        301,
                        401,
                        5,
                        "تست کامل pipeline",
                        True,
                        10,
                        0,
                        False,
                        "{'photos': [], 'video': None}",
                        datetime(2024, 4, 3, 10, 30),
                        datetime(2024, 4, 3, 11, 0),
                    ),
                )

        client = get_clickhouse_connection()

        try:
            client.command(
                "TRUNCATE TABLE fact_reviews"
            )
        finally:
            client.close()

    def test_full_pipeline(self):
        run_pipeline_once(DEFAULT_RUNTIME_CONFIG)

        client = get_clickhouse_connection()

        try:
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
        finally:
            client.close()

        self.assertEqual(
            result.result_rows,
            [
                (
                    1001,
                    301,
                    401,
                    5,
                    "تست کامل pipeline",
                    1,
                ),
            ],
        )

        with open(
            CHECKPOINT_FILE,
            "r",
            encoding="utf-8",
        ) as file:
            checkpoint = int(file.read().strip())

        self.assertEqual(checkpoint, 1)

    def tearDown(self):
        if os.path.exists(CHECKPOINT_FILE):
            os.remove(CHECKPOINT_FILE)

        if os.path.exists(RUNTIME_STATUS_FILE):
            os.remove(RUNTIME_STATUS_FILE)

        client = get_clickhouse_connection()

        try:
            client.command(
                "TRUNCATE TABLE fact_reviews"
            )
        finally:
            client.close()


if __name__ == "__main__":
    unittest.main()