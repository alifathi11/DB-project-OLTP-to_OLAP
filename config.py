import json

POSTGRES_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "dbname": "sales_db",
    "user": "admin",
    "password": "admin",
}

CLICKHOUSE_CONFIG = {
    "host": "localhost",
    "port": 8123,
    "database": "sales_dw",
    "username": "admin",
    "password": "admin",
}

AUDIT_CONFIG = {
    "schema": "public",
    "table": "audit",

    "id_column": "id",
    "source_table_column": "table_name",
    "operation_column": "operation",
    "data_column": "new_data",
}

TABLE_MAPPING = {
    "reviews": {
        "clickhouse_table": "reviews",
        "columns": {
            "id": "id",
            "product_id": "product_id",
            "star": "star",
            "description": "description",
        },
    },
}

CHECKPOINT_FILE = "last_audit_id.txt"

RUNTIME_CONFIG_FILE = "runtime_config.json"
RUNTIME_STATUS_FILE = "runtime_status.json"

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