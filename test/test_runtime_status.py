import json
import os
import unittest
from unittest.mock import patch

from config import (
    DEFAULT_RUNTIME_STATUS,
    load_runtime_status,
    save_runtime_status,
)


class TestRuntimeStatus(unittest.TestCase):

    def setUp(self):
        self.test_file = "test_runtime_status.json"

    def tearDown(self):
        if os.path.exists(self.test_file):
            os.remove(self.test_file)

    def test_save_and_load_runtime_status(self):
        status = {
            "state": "success",
            "last_run": "2026-07-19T17:20:10",
            "last_audit_id": 15,
            "extracted_records": 5,
            "loaded_records": 5,
            "duration_seconds": 0.184,
            "last_error": None,
        }

        with patch("config.RUNTIME_STATUS_FILE", self.test_file):
            save_runtime_status(status)
            result = load_runtime_status()

        self.assertEqual(result, status)

    def test_load_default_status_when_file_does_not_exist(self):
        with patch("config.RUNTIME_STATUS_FILE", self.test_file):
            result = load_runtime_status()

        self.assertEqual(result, DEFAULT_RUNTIME_STATUS)

        with open(self.test_file, "r", encoding="utf-8") as file:
            saved_status = json.load(file)

        self.assertEqual(saved_status, DEFAULT_RUNTIME_STATUS)

    def test_load_default_status_when_json_is_invalid(self):
        with open(self.test_file, "w", encoding="utf-8") as file:
            file.write("invalid json")

        with patch("config.RUNTIME_STATUS_FILE", self.test_file):
            result = load_runtime_status()

        self.assertEqual(result, DEFAULT_RUNTIME_STATUS)


if __name__ == "__main__":
    unittest.main()