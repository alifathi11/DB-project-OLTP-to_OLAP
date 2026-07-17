import clickhouse_connect

from config import CLICKHOUSE_CONFIG

def get_clickhouse_connection():
    return clickhouse_connect.get_client(**CLICKHOUSE_CONFIG)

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

    finally:
        client.close()

    return inserted_count