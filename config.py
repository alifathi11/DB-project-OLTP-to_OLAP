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

PIPELINE_CONFIG = {
    "batch_size": 500,
    "interval_seconds": 60,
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