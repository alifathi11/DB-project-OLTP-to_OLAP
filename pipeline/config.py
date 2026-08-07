import json
from pathlib import Path

import os

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RUNTIME_DIR = PROJECT_ROOT / "runtime"
RUNTIME_DIR.mkdir(parents=True, exist_ok=True)

POSTGRES_CONFIG = {
    "host": os.getenv("PG_HOST", "localhost"),
    "port": int(os.getenv("PG_PORT", "5432")),
    "dbname": os.getenv("PG_DB", "sales_db"),
    "user": os.getenv("PG_USER", "admin"),
    "password": os.getenv("PG_PASSWORD", "secret123"),
}

CLICKHOUSE_CONFIG = {
    "host": os.getenv("CH_HOST", "localhost"),
    "port": int(os.getenv("CH_PORT", "8123")),
    "database": os.getenv("CH_DB", "sales_dw"),
}

AUDIT_CONFIG = {
    "schema": "public",
    "table": "audit_log",

    "id_column": "audit_id",
    "source_table_column": "table_name",
    "operation_column": "operation",
    "old_data_column": "old_data",
    "data_column": "new_data",
    "changed_at_column": "changed_at"
}

TABLE_MAPPING = {
    "reviews": {
        "clickhouse_table": "fact_reviews",
        "engine": "versionedcollapsing",
        "columns": {
            "review_id": "review_id",
            "product_id": "product_id",
            "user_id": "user_id",
            "star": "star",
            "description": "description",
            "is_public": "is_public",
            "like_count": "like_count",
            "dislike_count": "dislike_count",
            "attachments": "attachments",
            "created_at": "created_at",
            "updated_at": "updated_at",
        },
    },

    "users": {
        "clickhouse_table": "dim_users",
        "engine": "replacing",
        "columns": {
            "user_id": "user_id",
            "user_name": "user_name",
            "user_hash_id": "user_hash_id",
            "user_photo": "user_photo",
        },
    },

    "products": {
        "clickhouse_table": "fact_products",
        "engine": "versionedcollapsing",
        "columns": {
            "product_id": "product_id",
            "vendor_id": "vendor_id",
            "category_id": "category_id",
            "product_name": "product_name",
            "price": "price",
            "primary_price": "primary_price",
            "stock": "stock",
            "status_id": "status_id",
            "status_title": "status_title",
            "search_score": "search_score",
            "sales_count_week": "sales_count_week",
            "rating_count": "rating_count",
            "rating_signals": "rating_signals",
            "preparation_days": "preparation_days",
            "weight_grams": "weight_grams",
            "is_available": "is_available",
            "is_saleable": "is_saleable",
            "is_free_shipping": "is_free_shipping",
            "has_delivery": "has_delivery",
            "has_variation": "has_variation",
            "published": "published",
        },
    },

    "vendors": {
        "clickhouse_table": "dim_vendors",
        "engine": "replacing",
        "columns": {
            "vendor_id": "vendor_id",
            "vendor_name": "vendor_name",
            "vendor_identifier": "vendor_identifier",
            "vendor_owner_id": "vendor_owner_id",
            "vendor_owner_city": "vendor_owner_city",
            "vendor_city_id": "vendor_city_id",
            "vendor_province_id": "vendor_province_id",
            "vendor_status_id": "vendor_status_id",
            "vendor_status_title": "vendor_status_title",
            "vendor_score": "vendor_score",
            "vendor_has_delivery": "vendor_has_delivery",
            "free_shipping_to_iran_threshold": "free_shipping_to_iran_threshold",
            "free_shipping_same_city_threshold": "free_shipping_same_city_threshold",
        },
    },

    "categories": {
        "clickhouse_table": "dim_categories",
        "engine": "replacing",
        "columns": {
            "category_id": "category_id",
            "category_title": "category_title",
            "navigation_id": "navigation_id",
        },
    },
}

CHECKPOINT_FILE = RUNTIME_DIR / "last_audit_id.txt"

RUNTIME_CONFIG_FILE = RUNTIME_DIR / "runtime_config.json"
RUNTIME_STATUS_FILE = RUNTIME_DIR / "runtime_status.json"

DEFAULT_RUNTIME_CONFIG = {
    "batch_size": 500,
    "interval_seconds": 60,
    "paused": False,
}

DEFAULT_RUNTIME_STATUS = {
    "state": "idle",
    "last_run": None,
    "last_audit_id": 0,
    "extracted_records": 0,
    "loaded_records": 0,
    "duration_seconds": 0,
    "last_error": None,
}

def load_runtime_config(): 
    try: 
        with open(RUNTIME_CONFIG_FILE, "r", encoding="utf-8") as file:
            config = json.load(file)

    except (FileNotFoundError, json.JSONDecodeError):
        config = DEFAULT_RUNTIME_CONFIG.copy()
        save_runtime_config(config)

    return config

def save_runtime_config(config): 
    with open(RUNTIME_CONFIG_FILE, "w", encoding="utf-8") as file:
        json.dump(config, file, indent=2, ensure_ascii=False) 

def load_runtime_status(): 
    try: 
        with open(RUNTIME_STATUS_FILE, "r", encoding="utf-8") as file:
            status = json.load(file)

    except (FileNotFoundError, json.JSONDecodeError):
        status = DEFAULT_RUNTIME_STATUS.copy()
        save_runtime_status(status)

    return status 

def save_runtime_status(status): 
    with open(RUNTIME_STATUS_FILE, "w", encoding="utf-8") as file:
        json.dump(status, file, indent=2, ensure_ascii=False)
