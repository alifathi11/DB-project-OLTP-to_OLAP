import json 

from config import AUDIT_CONFIG, TABLE_MAPPING

from clickhouse_db import insert_records
from postgres_db import read_audit_records

from checkpoint import read_checkpoint, write_checkpoint

def normalize_audit_record(record):
    data = record[AUDIT_CONFIG["data_column"]]

    if isinstance(data, str):
        data = json.loads(data)

    return {
        "audit_id": record[AUDIT_CONFIG["id_column"]],
        "source_table": record[AUDIT_CONFIG["source_table_column"]],
        "operation": record[AUDIT_CONFIG["operation_column"]],
        "data": data,
    }

def map_record(record):
    source_table = record["source_table"]

    if source_table not in TABLE_MAPPING:
        raise ValueError(
            f"No table mapping found for: {source_table}"
        )

    mapping = TABLE_MAPPING[source_table]
    column_mapping = mapping.get("columns", {})

    if column_mapping:
        mapped_data = {
            destination_column: record["data"][source_column]
            for source_column, destination_column in column_mapping.items()
            if source_column in record["data"]
        }
    else: 
        mapped_data = record["data"].copy()

    return {
        "audit_id": record["audit_id"],
        "operation": record["operation"],
        "destination_table": mapping["clickhouse_table"],
        "data": mapped_data,
    }

def prepare_records(audit_records):
    prepared_records = []

    for audit_record in audit_records: 
        normalized_record = normalize_audit_record(audit_record)
        mapped_record = map_record(normalized_record)
        prepared_records.append(mapped_record)

    return prepared_records

def run_pipeline_once():
    last_audit_id = read_checkpoint()

    audit_records = read_audit_records(last_audit_id)

    if not audit_records:
        print("No new audit records found.")
        return

    prepared_records = prepare_records(audit_records)

    inserted_count = insert_records(prepared_records)

    new_last_audit_id = prepared_records[-1]["audit_id"]

    write_checkpoint(new_last_audit_id)

    print(f"{inserted_count} records inserted into ClickHouse.")
    print(f"Checkpoint updated to {new_last_audit_id}.")