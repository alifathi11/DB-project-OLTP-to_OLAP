POSTGRES_CONFIG = {
    "host": "postgres",
    "port": 5432,
    "database": "postgres",
    "user": "postgres",
    "password": "postgres",
}

CLICKHOUSE_CONFIG = {
    "host": "clickhouse",
    "port": 8123,
    "database": "default",
    "username": "default",
    "password": "",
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

}

CHECKPOINT_FILE = "last_audit_id.txt"