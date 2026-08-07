from pathlib import Path
import re

import clickhouse_connect

from config import CLICKHOUSE_CONFIG

PROJECT_ROOT = Path(__file__).resolve().parent.parent
REFRESH_QUERY = PROJECT_ROOT / "clickhouse" / "dml" / "refresh_marts.sql"


def get_clickhouse_connection():
    return clickhouse_connect.get_client(**CLICKHOUSE_CONFIG)

def refresh_marts(client):
    with open(REFRESH_QUERY, 'r', encoding='utf-8') as f:
        sql_content = f.read()

    sql_content = re.sub(r'/\*.*?\*/', '', sql_content, flags=re.DOTALL)
    sql_content = re.sub(r'--.*?$', '', sql_content, flags=re.MULTILINE)

    # 2. Split by semicolon, strip whitespace, and filter out empty statements
    statements = [stmt.strip() for stmt in sql_content.split(';') if stmt.strip()]

    if not statements:
        print("No statements found in REFRESH_QUERY.")
        return

    for i, stmt in enumerate(statements, 1):
        try:
            # Use 'command' for DDL, TRUNCATE, INSERT, etc.
            client.command(stmt)
            #print(f"✅ Statement {i}/{len(statements)} executed successfully.")
        except Exception as e:
            print(f"❌ Failed on refresh statement {i}:")
            print(f"   SQL: {stmt[:100]}...")  # Print first 100 chars for debugging
            print(f"   Error: {e}")
            raise  # Stop execution on first failure
    print("refreshed data marts")
    

def insert_records(records): 
    if not records:
        return 0 

    grouped_records = {}

    for record in records: 
        table_name = record["destination_table"]
        data = record["data"]

        if table_name not in grouped_records:
            grouped_records[table_name] = []

        grouped_records[table_name].append(data)

    client = get_clickhouse_connection()
    inserted_count = 0

    try: 
        for table_name, table_records in grouped_records.items():
            column_names = list(table_records[0].keys())

            rows = [
                [record[column] for column in column_names]
                for record in table_records
            ]

            client.insert(
                table_name,
                rows, 
                column_names=column_names
            )

            inserted_count += len(rows)
        refresh_marts(client)

    finally:
        client.close()

    return inserted_count