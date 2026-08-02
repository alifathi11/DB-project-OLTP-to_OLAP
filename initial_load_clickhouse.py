from pathlib import Path
import re

from clickhouse_db import get_clickhouse_connection
from config import CHECKPOINT_FILE, TABLE_MAPPING
from pipeline import convert_value
from postgres_db import get_postgres_connection
from psycopg import sql

PROJECT_ROOT = Path(__file__).resolve().parent
TRUNCATE_QUERY = PROJECT_ROOT / "clickhouse" / "ddl" / "truncate_database.sql"
REFRESH_QUERY = PROJECT_ROOT / "clickhouse" / "ddl" / "refresh_marts.sql"
BATCH_SIZE = 50_000

LOAD_ORDER = [
    "users",
    "vendors",
    "categories",
    "products",
    "reviews",
]




def get_postgres_count(connection, table_name):
    query = sql.SQL(
        "SELECT COUNT(*) AS count FROM {}"
    ).format(
        sql.Identifier(table_name)
    )

    with connection.cursor() as cursor:
        cursor.execute(query)
        return cursor.fetchone()["count"]


def get_clickhouse_count(client, table_name):
    result = client.query(
        f"SELECT count() FROM {table_name}"
    )

    return result.result_rows[0][0]


def truncate_clickhouse_tables(client):
    # print("Truncating ClickHouse tables...")

    # for source_table in LOAD_ORDER:
    #     destination_table = TABLE_MAPPING[source_table][
    #         "clickhouse_table"
    #     ]
        
    #     client.command(
    #         f"TRUNCATE TABLE {destination_table}"
    #     )

    #     print(f"  {destination_table}: truncated")
    # 1. Remove single-line comments (-- ...) and multi-line comments (/* ... */)
    #    This prevents issues if a comment contains a semicolon.

    with open(TRUNCATE_QUERY, 'r', encoding='utf-8') as f:
        sql_content = f.read()

    sql_content = re.sub(r'/\*.*?\*/', '', sql_content, flags=re.DOTALL)
    sql_content = re.sub(r'--.*?$', '', sql_content, flags=re.MULTILINE)

    # 2. Split by semicolon, strip whitespace, and filter out empty statements
    statements = [stmt.strip() for stmt in sql_content.split(';') if stmt.strip()]

    if not statements:
        print("No statements found in file.")
        return

    for i, stmt in enumerate(statements, 1):
        try:
            # Use 'command' for DDL, TRUNCATE, INSERT, etc.
            client.command(stmt)
            print(f"✅ Statement {i}/{len(statements)} executed successfully.")
        except Exception as e:
            print(f"❌ Failed on statement {i}:")
            print(f"   SQL: {stmt[:100]}...")  # Print first 100 chars for debugging
            print(f"   Error: {e}")
            raise  # Stop execution on first failure
    
def refresh_clickhouse_marts(client):
    with open(REFRESH_QUERY, 'r', encoding='utf-8') as f:
        sql_content = f.read()

    sql_content = re.sub(r'/\*.*?\*/', '', sql_content, flags=re.DOTALL)
    sql_content = re.sub(r'--.*?$', '', sql_content, flags=re.MULTILINE)

    # 2. Split by semicolon, strip whitespace, and filter out empty statements
    statements = [stmt.strip() for stmt in sql_content.split(';') if stmt.strip()]

    if not statements:
        print("No statements found in file.")
        return

    for i, stmt in enumerate(statements, 1):
        try:
            # Use 'command' for DDL, TRUNCATE, INSERT, etc.
            client.command(stmt)
            print(f"✅ Statement {i}/{len(statements)} executed successfully.")
        except Exception as e:
            print(f"❌ Failed on statement {i}:")
            print(f"   SQL: {stmt[:100]}...")  # Print first 100 chars for debugging
            print(f"   Error: {e}")
            raise  # Stop execution on first failure

def prepare_clickhouse_row(source_row, column_mapping, is_signed):
    row = []

    for source_column, destination_column in column_mapping.items():
        value = source_row[source_column]

        row.append(
            convert_value(
                destination_column,
                value,
            )
        )

    # for signed engines
    if (is_signed): 
        row.append(1)
    
    # Initial snapshot version
    row.append(0)

    return row


def load_table(
    postgres_connection,
    clickhouse_client,
    source_table,
):
    mapping = TABLE_MAPPING[source_table]

    destination_table = mapping["clickhouse_table"]
    engine = mapping["engine"]
    is_signed = (engine == "versionedcollapsing")
    column_mapping = mapping["columns"]

    source_columns = list(column_mapping.keys())
    destination_columns = list(column_mapping.values())
    if (is_signed):
        destination_columns.append("sign")

    clickhouse_columns = [
        *destination_columns,
        "version",
    ]

    total_rows = get_postgres_count(
        postgres_connection,
        source_table,
    )

    print(
        f"\nLoading {source_table} -> "
        f"{destination_table}"
    )
    print(f"PostgreSQL rows: {total_rows:,}")

    select_query = sql.SQL(
        "SELECT {} FROM {}"
    ).format(
        sql.SQL(", ").join(
            sql.Identifier(column)
            for column in source_columns
        ),
        sql.Identifier(source_table),
    )

    loaded_rows = 0

    cursor_name = f"initial_load_{source_table}"

    with postgres_connection.cursor(name=cursor_name) as cursor:
        cursor.execute(select_query)

        while True:
            source_rows = cursor.fetchmany(BATCH_SIZE)

            if not source_rows:
                break

            clickhouse_rows = [
                prepare_clickhouse_row(
                    source_row,
                    column_mapping, 
                    is_signed
                )
                for source_row in source_rows
            ]

            clickhouse_client.insert(
                destination_table,
                clickhouse_rows,
                column_names=clickhouse_columns,
            )

            loaded_rows += len(clickhouse_rows)

            print(
                f"  {loaded_rows:,} / "
                f"{total_rows:,} loaded"
            )

    clickhouse_count = get_clickhouse_count(
        clickhouse_client,
        destination_table,
    )

    if clickhouse_count != total_rows:
        raise RuntimeError(
            f"Count mismatch for {source_table}: "
            f"PostgreSQL={total_rows}, "
            f"ClickHouse={clickhouse_count}"
        )

    print(
        f"  verified: {clickhouse_count:,} rows"
    )


def show_final_counts(
    postgres_connection,
    clickhouse_client,
):
    print("\nFinal counts:")

    for source_table in LOAD_ORDER:
        destination_table = TABLE_MAPPING[source_table][
            "clickhouse_table"
        ]

        postgres_count = get_postgres_count(
            postgres_connection,
            source_table,
        )

        clickhouse_count = get_clickhouse_count(
            clickhouse_client,
            destination_table,
        )

        print(
            f"{source_table}: {postgres_count:,} | "
            f"{destination_table}: "
            f"{clickhouse_count:,}"
        )


def reset_checkpoint():
    checkpoint_path = Path(CHECKPOINT_FILE)
    checkpoint_path.parent.mkdir(parents=True, exist_ok=True)
    checkpoint_path.write_text("0", encoding="utf-8")


def run():
    print("Initial PostgreSQL -> ClickHouse load")
    print(
        "Stop the incremental pipeline and "
        "data generator before running this script."
    )

    postgres_connection = get_postgres_connection()
    clickhouse_client = get_clickhouse_connection()

    try:
        truncate_clickhouse_tables(clickhouse_client)

        for source_table in LOAD_ORDER:
            load_table(
                postgres_connection,
                clickhouse_client,
                source_table,
            )

        show_final_counts(
            postgres_connection,
            clickhouse_client,
        )

        refresh_clickhouse_marts(clickhouse_client)

        reset_checkpoint()

        print("\nInitial ClickHouse load completed.")
        print("All snapshot rows use version=0.")

    finally:
        postgres_connection.close()
        clickhouse_client.close()


if __name__ == "__main__":
    run()