import psycopg
from psycopg import sql 
from psycopg.rows import dict_row

from config import POSTGRES_CONFIG, AUDIT_CONFIG

def get_postgres_connection():
    return psycopg.connect(
        **POSTGRES_CONFIG,
        row_factory=dict_row
    )

def read_audit_records(last_audit_id, batch_size):
    schema = AUDIT_CONFIG["schema"]
    table = AUDIT_CONFIG["table"]

    id_column = AUDIT_CONFIG["id_column"]
    source_table_column = AUDIT_CONFIG["source_table_column"]
    operation_column = AUDIT_CONFIG["operation_column"]
    old_data_column = AUDIT_CONFIG["old_data_column"]
    data_column = AUDIT_CONFIG["data_column"]
    changed_at_column = AUDIT_CONFIG["changed_at_column"]

    query = sql.SQL("""
        SELECT
            {id_column},
            {source_table_column},
            {operation_column},
            {old_data_column},
            {data_column},
            {changed_at_column}
        FROM {schema}.{table}
        WHERE {id_column} > %s
        ORDER BY {id_column}
        LIMIT %s
    """).format(
        schema=sql.Identifier(schema),
        table=sql.Identifier(table),
        id_column=sql.Identifier(id_column),
        source_table_column=sql.Identifier(source_table_column),
        operation_column=sql.Identifier(operation_column),
        old_data_column=sql.Identifier(old_data_column),
        data_column=sql.Identifier(data_column),
        changed_at_column=sql.Identifier(changed_at_column),
    )

    with get_postgres_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                query,
                (last_audit_id, batch_size),
            )

            return cursor.fetchall()