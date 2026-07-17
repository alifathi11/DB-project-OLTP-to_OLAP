import psycopg
from psycopg import sql 
from psycopg.rows import dict_row

from config import POSTGRES_CONFIG, PIPELINE_CONFIG, AUDIT_CONFIG

def get_postgres_connection():
    return psycopg.connect(**POSTGRES_CONFIG)

def read_audit_records(last_audit_id):
    query = sql.SQL(
        """
        SELECT *
        FROM {}.{}
        WHERE {} > %s
        ORDER BY {} ASC
        LIMIT %s
        """
    ).format(
        sql.Identifier(AUDIT_CONFIG["schema"]),
        sql.Identifier(AUDIT_CONFIG["table"]),
        sql.Identifier(AUDIT_CONFIG["id_column"]),
        sql.Identifier(AUDIT_CONFIG["id_column"]),
    )

    with get_postgres_connection() as connection: 
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute(
                query,
                (
                    last_audit_id,
                    PIPELINE_CONFIG["batch_size"]
                ),
            )

            return cursor.fetchall()