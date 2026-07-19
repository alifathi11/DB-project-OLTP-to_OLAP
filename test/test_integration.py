import os 
import unittest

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
        if os.path.exists(CHECKPOINT_FILE):
            os.remove(CHECKPOINT_FILE)

        with get_postgres_connection() as connection:
            with connection.cursor() as cursor: 
                cursor.execute(
                    """
                    TRUNCATE TABLE audit, reviews
                    RESTART IDENTITY CASCADE          
                    """
                )
                cursor.execute(
                    """
                    INSERT INTO reviews (
                        product_id,
                        star,
                        description
                    )
                    VALUES (%s, %s, %s)
                    """,
                    (
                        301,
                        5,
                        "تست کامل pipeline",
                    ),
                )

        client = get_clickhouse_connection()

        try:
            client.command("TRUNCATE TABLE reviews")
        finally:
            client.close()

    def test_full_pipeline(self):
        run_pipeline_once(DEFAULT_RUNTIME_CONFIG)

        client = get_clickhouse_connection()

        try: 
            result = client.query(
                """
                SELECT id, product_id, star, description
                FROM reviews
                ORDER BY id 
                """
            )
        finally:
            client.close()

        self.assertEqual(
            result.result_rows,
            [
                (1, 301, 5, "تست کامل pipeline"),
            ],
        )

        with open(CHECKPOINT_FILE, "r") as file: 
            checkpoint = int(file.read().strip())

        self.assertEqual(checkpoint, 1)

    def tearDown(self):
        if os.path.exists(CHECKPOINT_FILE):
            os.remove(CHECKPOINT_FILE)
            
        if os.path.exists(RUNTIME_STATUS_FILE):
            os.remove(RUNTIME_STATUS_FILE)

if __name__ == "__main__":
    unittest.main()