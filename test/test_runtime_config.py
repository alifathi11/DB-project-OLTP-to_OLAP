import json
import os
import unittest
from unittest.mock import patch

from config import (
    DEFAULT_RUNTIME_CONFIG,
    load_runtime_config,
    save_runtime_config,
)


class TestRuntimeConfig(unittest.TestCase):

    def setUp(self):
        self.test_file = "test_runtime_config.json"

    def tearDown(self):
        if os.path.exists(self.test_file):
            os.remove(self.test_file)

    def test_save_and_load_runtime_config(self):
        config = {
            "batch_size": 100,
            "interval_seconds": 10,
            "paused": True,
        }

        with patch("config.RUNTIME_CONFIG_FILE", self.test_file):
            save_runtime_config(config)
            result = load_runtime_config()

        self.assertEqual(result, config)

    def test_load_default_config_when_file_does_not_exist(self):
        with patch("config.RUNTIME_CONFIG_FILE", self.test_file):
            result = load_runtime_config()

        self.assertEqual(result, DEFAULT_RUNTIME_CONFIG)

        with open(self.test_file, "r", encoding="utf-8") as file:
            saved_config = json.load(file)

        self.assertEqual(saved_config, DEFAULT_RUNTIME_CONFIG)

    def test_load_default_config_when_json_is_invalid(self):
        with open(self.test_file, "w", encoding="utf-8") as file:
            file.write("invalid json")

        with patch("config.RUNTIME_CONFIG_FILE", self.test_file):
            result = load_runtime_config()

        self.assertEqual(result, DEFAULT_RUNTIME_CONFIG)


if __name__ == "__main__":
    unittest.main()