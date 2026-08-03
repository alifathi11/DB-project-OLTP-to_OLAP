import json 
import time 
from datetime import datetime 

from config import (
    AUDIT_CONFIG, 
    TABLE_MAPPING,
    save_runtime_status
)

from clickhouse_db import insert_records
from postgres_db import read_audit_records

from checkpoint import read_checkpoint, write_checkpoint

DATETIME_COLUMNS = {
    "created_at",
    "updated_at",
}

BOOLEAN_COLUMNS = {
    "is_public",
    "is_liked_by_current_user",
    "is_available",
    "is_saleable",
    "is_free_shipping",
    "has_delivery",
    "has_variation",
    "published",
    "vendor_has_delivery",
}

STRING_COLUMNS = {
    "attachments",
    "user_photo",
}

def convert_value(column_name, value):
    if value is None:
        return None

    if column_name in DATETIME_COLUMNS:
        if isinstance(value, datetime):
            return value

        return datetime.fromisoformat(
            value.replace("Z", "+00:00")
        )

    if column_name in BOOLEAN_COLUMNS:
        if isinstance(value, str):
            return 1 if value.lower() == "true" else 0

        return int(value)

    if column_name in STRING_COLUMNS:
        if isinstance(value, str):
            return value

        return json.dumps(
            value,
            ensure_ascii=False,
        )

    return value

def normalize_audit_record(raw_record):
    data = raw_record[AUDIT_CONFIG["data_column"]]
    old_data = raw_record.get(AUDIT_CONFIG["old_data_column"])

    if isinstance(data, str):
        data = json.loads(data)

    if isinstance(old_data, str):
        old_data = json.loads(old_data)

    return {
        "audit_id": raw_record[AUDIT_CONFIG["id_column"]],
        "source_table": raw_record[AUDIT_CONFIG["source_table_column"]],
        "operation": raw_record[AUDIT_CONFIG["operation_column"]].upper(),
        "old_data": old_data,
        "data": data,
        "changed_at": raw_record.get(AUDIT_CONFIG["changed_at_column"])
    }

def map_record(record):
    # source_table = record["source_table"]
    
    # if source_table not in TABLE_MAPPING:
    #     raise ValueError(
    #         f"No table mapping found for: {source_table}"
    #     )

    # if record["operation"] not in {"INSERT", "UPDATE"}:
    #     raise ValueError(
    #         f"Unsupported operation: {record['operation']}"
    #     )  
    
    # mapping = TABLE_MAPPING[source_table]
    # engine_type = mapping["engine"]
    # mapped_rows = []

    # if (engine_type == "replacing"):
    #     new_data = record["data"]
    #     new_data["version"] = record["audit_id"]
    #     mapped_rows.append([mapping["clickhouse_table"], new_data])

    # elif (engine_type == "versionedcollapsing"):
    #     new_data = record["data"]
    #     new_data["version"] = record["audit_id"]
    #     new_data["sign"] = 1

    #     if (record["operation"] == "UPDATE"):
    #         old_data = record["old_data"]
    #         old_data["version"] = 0 # horrible design, but idk what else to do
    #         old_data["sign"] = -1
    #         mapped_rows.append([record["audit_id"], mapping["clickhouse_table"], old_data])

    #     mapped_rows.append([record["audit_id"], mapping["clickhouse_table"], new_data])

    # return mapped_rows


    source_table = record["source_table"]
    
    if source_table not in TABLE_MAPPING:
        raise ValueError(f"No table mapping found for: {source_table}")

    if record["operation"] not in {"INSERT", "UPDATE"}:
        raise ValueError(f"Unsupported operation: {record['operation']}")  
    
    mapping = TABLE_MAPPING[source_table]
    engine_type = mapping["engine"]
    mapped_rows = []
    audit_id = record["audit_id"]
    source_data = record["data"]
    new_data = {}
    # --- 1. ReplacingMergeTree (SCD Type 2 / Upsert) ---
    if engine_type == "replacing":
        for source_column, destination_column in mapping["columns"].items():
                if source_column not in source_data:
                    raise KeyError(
                        f"Column '{source_column}' not found "
                        f"in audit data for table '{source_table}'"
                    )
        
                new_data[destination_column] = convert_value(
                    destination_column,
                    source_data[source_column]
                )

        new_data["version"] = audit_id
        # # For ReplacingMergeTree, we just need the latest state.
        # new_data = record["data"].copy()  # Avoid mutating the original dict
        # new_data["version"] = audit_id    # The highest version wins during merge
        mapped_rows.append({
            "audit_id": audit_id,
            "destination_table": mapping["clickhouse_table"],
            "data": new_data
        })

    # --- 2. VersionedCollapsingMergeTree (Sign-based updates) ---
    elif engine_type == "versionedcollapsing":
        
        # 2a. If it's an UPDATE, we need to cancel the OLD state first.
        #     CRITICAL: The old (-1) and new (+1) MUST share the SAME version!
        if record["operation"] == "UPDATE":
            source_old_data = record["old_data"]
            old_data = {}
            for source_column, destination_column in mapping["columns"].items():
                if source_column not in source_data:
                    raise KeyError(
                        f"Column '{source_column}' not found "
                        f"in audit data for table '{source_table}'"
                    )
                if source_column in source_old_data:
                    old_data[destination_column] = convert_value(
                        destination_column, source_old_data[source_column]
                    )
                else:
                    old_data[destination_column] = convert_value(
                        destination_column,
                        source_data[source_column]
                    )            

            # old_data = record["old_data"].copy()
            old_data["sign"] = -1            # Cancel the old row
            old_data["version"] = audit_id   # <-- FIXED: Use audit_id, NOT 0!
            
            
            mapped_rows.append({
                "audit_id": audit_id,
                "destination_table": mapping["clickhouse_table"],
                "data": old_data
            })
        # 2b. Always insert the NEW state (for both INSERT and UPDATE).
        for source_column, destination_column in mapping["columns"].items():
                if source_column not in source_data:
                    raise KeyError(
                        f"Column '{source_column}' not found "
                        f"in audit data for table '{source_table}'"
                    )
        
                new_data[destination_column] = convert_value(
                    destination_column,
                    source_data[source_column]
                )

        new_data["sign"] = 1
        new_data["version"] = audit_id
        # # For ReplacingMergeTree, we just need the latest state.
        # new_data = record["data"].copy()  # Avoid mutating the original dict
        # new_data["version"] = audit_id    # The highest version wins during merge
        mapped_rows.append({
            "audit_id": audit_id,
            "destination_table": mapping["clickhouse_table"],
            "data": new_data
        })

    # --- 3. Catch-all for other engines ---
    else:
        raise ValueError(f"Unknown engine_type: {engine_type}")

    return mapped_rows


    # for source_column, destination_column in mapping["columns"].items():
    #     if source_column not in source_data:
    #         raise KeyError(
    #             f"Column '{source_column}' not found "
    #             f"in audit data for table '{source_table}'"
    #         )

    #     mapped_data[destination_column] = convert_value(
    #         destination_column,
    #         source_data[source_column]
    #     )

    # mapped_data["version"] = record["audit_id"]

    # return {
    #     "audit_id": record["audit_id"],
    #     "destination_table": mapping["clickhouse_table"],
    #     "data": mapped_data
    # }

def prepare_records(raw_records):
    prepared_records = []

    for raw_record in raw_records: 
        normalized_record = normalize_audit_record(raw_record)
        mapped_records = map_record(normalized_record)
        for mapped_record in mapped_records:
            prepared_records.append(mapped_record)

    return prepared_records

def run_pipeline_once(runtime_config):
    start_time = time.time()

    last_audit_id = read_checkpoint()

    status = {
        "state": "running",
        "last_run": datetime.now().isoformat(timespec="seconds"),
        "last_audit_id": last_audit_id,
        "extracted_records": 0,
        "loaded_records": 0,
        "duration_seconds": 0,
        "last_error": None,
    }

    save_runtime_status(status)

    try:
        if runtime_config["paused"]:
            status["state"] = "paused"
            print("Pipeline is paused.")
            return

        audit_records = read_audit_records(
            last_audit_id=last_audit_id,
            batch_size=runtime_config["batch_size"]
        )

        status["extracted_records"] = len(audit_records)

        if not audit_records:
            status["state"] = "idle"
            print("No new audit records found.")
            return

        prepared_records = prepare_records(audit_records)

        inserted_count = insert_records(prepared_records)

        new_last_audit_id = prepared_records[-1]["audit_id"]

        write_checkpoint(new_last_audit_id)

        status["loaded_records"] = inserted_count
        status["last_audit_id"] = new_last_audit_id
        status["state"] = "success"

        print(f"{inserted_count} records inserted into ClickHouse.")
        print(f"Checkpoint updated to {new_last_audit_id}.")

    except Exception as error:
        status["state"] = "failed"
        status["last_error"] = str(error)

    finally:
        status["duration_seconds"] = round(time.time() - start_time, 3)


    save_runtime_status(status)