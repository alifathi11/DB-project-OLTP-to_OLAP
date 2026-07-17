import unittest

from pipeline import normalize_audit_record, map_record, prepare_records

class TestPipeline(unittest.TestCase):

    def test_normalize_audit_record(self):
        audit_record = {
            "id": 1,
            "table_name": "reviews",
            "operation": "insert",
            "new_data": {
                "id": 10,
                "product_id": 101,
                "star": 5,
                "description": "محصول عالی بود",
            },
        }

        expected = {
            "audit_id": 1,
            "source_table": "reviews",
            "operation": "insert",
            "data": {
                "id": 10,
                "product_id": 101,
                "star": 5,
                "description": "محصول عالی بود",
            },
        }

        result = normalize_audit_record(audit_record)

        self.assertEqual(result, expected)

    def test_map_record(self):
        normalized_record = {
            "audit_id": 1,
            "source_table": "reviews",
            "operation": "insert",
            "data": {
                "id": 10,
                "product_id": 101,
                "star": 5,
                "description": "محصول عالی بود",
            },
        }

        expected = {
            "audit_id": 1,
            "operation": "insert",
            "destination_table": "reviews",
            "data": {
                "id": 10,
                "product_id": 101,
                "star": 5,
                "description": "محصول عالی بود",
            },
        }

        result = map_record(normalized_record)

        self.assertEqual(result, expected)

    def test_prepare_records(self): 
        audit_records = [
            {
                "id": 1,
                "table_name": "reviews",
                "operation": "insert",
                "new_data": {
                    "id": 10,
                    "product_id": 101,
                    "star": 5,
                    "description": "محصول عالی بود",
                },
            },
            {
                "id": 2,
                "table_name": "reviews",
                "operation": "update",
                "new_data": {
                    "id": 11,
                    "product_id": 102,
                    "star": 3,
                    "description": "ارسال کمی دیر انجام شد",
                },
            },
        ]

        expected = [
            {
                "audit_id": 1,
                "operation": "insert",
                "destination_table": "reviews",
                "data": {
                    "id": 10,
                    "product_id": 101,
                    "star": 5,
                    "description": "محصول عالی بود",
                },
            },
            {
                "audit_id": 2,
                "operation": "update",
                "destination_table": "reviews",
                "data": {
                    "id": 11,
                    "product_id": 102,
                    "star": 3,
                    "description": "ارسال کمی دیر انجام شد",
                },
            },
        ]

        result = prepare_records(audit_records)

        self.assertEqual(result, expected)

if __name__ == "__main__":
    unittest.main()
