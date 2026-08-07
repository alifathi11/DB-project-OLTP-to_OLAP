import unittest
from datetime import datetime

from pipeline import (
    normalize_audit_record,
    map_record,
    prepare_records,
)


class TestPipeline(unittest.TestCase):

    def test_normalize_audit_record(self):
        changed_at = datetime(2024, 4, 3, 12, 0)

        audit_record = {
            "audit_id": 1,
            "table_name": "reviews",
            "operation": "insert",
            "old_data": None,
            "new_data": {
                "review_id": 10,
                "product_id": 101,
                "user_id": 201,
                "star": 5,
                "description": "محصول عالی بود",
                "is_public": True,
                "like_count": 3,
                "dislike_count": 0,
                "is_liked_by_current_user": False,
                "attachments": "{'photos': [], 'video': None}",
                "created_at": "2024-04-03T10:00:00",
                "updated_at": "2024-04-03T11:00:00",
            },
            "changed_at": changed_at,
        }

        expected = {
            "audit_id": 1,
            "source_table": "reviews",
            "operation": "INSERT",
            "old_data": None,
            "data": audit_record["new_data"],
            "changed_at": changed_at,
        }

        result = normalize_audit_record(audit_record)

        self.assertEqual(result, expected)

    def test_map_record(self):
        normalized_record = {
            "audit_id": 1,
            "source_table": "reviews",
            "operation": "INSERT",
            "old_data": None,
            "data": {
                "review_id": 10,
                "product_id": 101,
                "user_id": 201,
                "star": 5,
                "description": "محصول عالی بود",
                "is_public": True,
                "like_count": 3,
                "dislike_count": 0,
                "is_liked_by_current_user": False,
                "attachments": "{'photos': [], 'video': None}",
                "created_at": "2024-04-03T10:00:00",
                "updated_at": "2024-04-03T11:00:00",
            },
            "changed_at": datetime(2024, 4, 3, 12, 0),
        }

        expected = [{
            "audit_id": 1,
            "destination_table": "fact_reviews",
            "data": {
                "review_id": 10,
                "product_id": 101,
                "user_id": 201,
                "star": 5,
                "description": "محصول عالی بود",
                "is_public": 1,
                "like_count": 3,
                "dislike_count": 0,
                "attachments": "{'photos': [], 'video': None}",
                "created_at": datetime(2024, 4, 3, 10, 0),
                "updated_at": datetime(2024, 4, 3, 11, 0),
                "sign": 1,
                "version": 1,
            },
        }]

        result = map_record(normalized_record)

        self.assertEqual(result, expected)

    def test_prepare_records(self):
        audit_records = [
            {
                "audit_id": 1,
                "table_name": "reviews",
                "operation": "insert",
                "old_data": None,
                "new_data": {
                    "review_id": 10,
                    "product_id": 101,
                    "user_id": 201,
                    "star": 5,
                    "description": "محصول عالی بود",
                    "is_public": True,
                    "like_count": 3,
                    "dislike_count": 0,
                    "attachments": "{'photos': [], 'video': None}",
                    "created_at": "2024-04-03T10:00:00",
                    "updated_at": "2024-04-03T11:00:00",
                },
                "changed_at": datetime(2024, 4, 3, 12, 0),
            },
            {
                "audit_id": 2,
                "table_name": "reviews",
                "operation": "update",
                "old_data": {
                    "star": 3,
                },
                "new_data": {
                    "review_id": 11,
                    "product_id": 102,
                    "user_id": 202,
                    "star": 4,
                    "description": "ارسال کمی دیر انجام شد",
                    "is_public": True,
                    "like_count": 1,
                    "dislike_count": 0,
                    "is_liked_by_current_user": True,
                    "attachments": "{'photos': [], 'video': None}",
                    "created_at": "2024-04-04T10:00:00",
                    "updated_at": "2024-04-04T12:00:00",
                },
                "changed_at": datetime(2024, 4, 4, 12, 30),
            },
        ]

        expected = [
            {
                "audit_id": 1,
                "destination_table": "fact_reviews",
                "data": {
                    "review_id": 10,
                    "product_id": 101,
                    "user_id": 201,
                    "star": 5,
                    "description": "محصول عالی بود",
                    "is_public": 1,
                    "like_count": 3,
                    "dislike_count": 0,
                    "attachments": "{'photos': [], 'video': None}",
                    "created_at": datetime(2024, 4, 3, 10, 0),
                    "updated_at": datetime(2024, 4, 3, 11, 0),
                    "sign": 1,
                    "version": 1,
                },
            },
            {
                "audit_id": 2,
                "destination_table": "fact_reviews",
                "data": {
                    "review_id": 11,
                    "product_id": 102,
                    "user_id": 202,
                    "star": 3,
                    "description": "ارسال کمی دیر انجام شد",
                    "is_public": 1,
                    "like_count": 1,
                    "dislike_count": 0,
                    "attachments": "{'photos': [], 'video': None}",
                    "created_at": datetime(2024, 4, 4, 10, 0),
                    "updated_at": datetime(2024, 4, 4, 12, 0),
                    "sign": -1,
                    "version": 2,
                },
            },          
            {
                "audit_id": 2,
                "destination_table": "fact_reviews",
                "data": {
                    "review_id": 11,
                    "product_id": 102,
                    "user_id": 202,
                    "star": 4,
                    "description": "ارسال کمی دیر انجام شد",
                    "is_public": 1,
                    "like_count": 1,
                    "dislike_count": 0,
                    "attachments": "{'photos': [], 'video': None}",
                    "created_at": datetime(2024, 4, 4, 10, 0),
                    "updated_at": datetime(2024, 4, 4, 12, 0),
                    "sign": 1,
                    "version": 2,
                },
            },
        ]

        result = prepare_records(audit_records)

        self.assertEqual(result, expected)


if __name__ == "__main__":
    unittest.main()