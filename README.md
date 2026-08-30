# PostgreSQL to ClickHouse OLTP-to-OLAP Pipeline

An **incremental data pipeline** that transfers operational data from **PostgreSQL** to an analytical **ClickHouse** data warehouse.

The project demonstrates how an OLTP database can be transformed into an OLAP system for faster analytical queries.

## Overview

The system consists of:

* **PostgreSQL** as the OLTP source database
* **ClickHouse** as the OLAP data warehouse
* A Python-based incremental ETL pipeline
* Audit-log based change tracking
* Checkpoint-based incremental processing
* A Streamlit monitoring dashboard
* Docker Compose for running the full environment

## Architecture

```text
PostgreSQL
    |
    | INSERT / UPDATE
    v
Audit Log
    |
    v
Python ETL Pipeline
    |
    | Transform + Batch Load
    v
ClickHouse
    |
    v
Analytical Queries
```

## PostgreSQL OLTP

The source database contains:

* Users
* Vendors
* Categories
* Products
* Reviews

Database triggers automatically record `INSERT` and `UPDATE` operations in an `audit_log` table.

Each audit record stores:

* Source table
* Operation type
* Previous data
* New data
* Change timestamp

## Incremental ETL Pipeline

The Python pipeline continuously reads new changes from the PostgreSQL audit log.

The process is:

1. Read the last processed audit ID
2. Fetch the next batch of changes
3. Normalize and transform records
4. Map PostgreSQL tables to ClickHouse tables
5. Insert transformed rows into ClickHouse
6. Update the checkpoint

The checkpoint prevents already processed changes from being loaded again.

## ClickHouse OLAP

The ClickHouse warehouse contains fact and dimension tables such as:

* `fact_products`
* `fact_reviews`
* `dim_users`
* `dim_vendors`
* `dim_categories`

The project uses ClickHouse engines including:

* `ReplacingMergeTree`
* `VersionedCollapsingMergeTree`
* `SummingMergeTree`

It also includes dictionaries, materialized views, and analytical data marts.

## Monitoring Dashboard

A **Streamlit dashboard** is included for monitoring and controlling the ETL pipeline.

It displays:

* Pipeline state
* Last processed audit ID
* Extracted records
* Loaded records
* Execution duration
* Last execution time
* Pipeline errors

Runtime settings can also be changed from the dashboard:

* Batch size
* Execution interval
* Pause / resume pipeline

## Repository Structure

```text id="2en77l"
.
├── postgresql/
│   └── postgres_init.sql
├── clickhouse/
│   ├── ddl/
│   └── config.d/
├── pipeline/
│   ├── pipeline.py
│   ├── postgres_db.py
│   ├── clickhouse_db.py
│   ├── checkpoint.py
│   ├── config.py
│   ├── dashboard.py
│   ├── initial_load_postgres.py
│   ├── initial_load_clickhouse.py
│   ├── generate_postgres_activity.py
│   └── tests/
├── report/
├── docker-compose.yml
├── requirements.txt
├── 01-run-tests.sh
├── 02-run-pipeline.sh
├── 03-run-dashboard.sh
└── 04-initial-load.sh
```

## Main Tools

* Python
* PostgreSQL
* ClickHouse
* psycopg
* clickhouse-connect
* Streamlit
* Docker
* Docker Compose
* SQL

## Setup

Clone the repository:

```bash id="o2d8zb"
git clone https://github.com/alifathi11/SUT-DB-project-OLTP-to_OLAP.git
cd SUT-DB-project-OLTP-to_OLAP
```

Create a virtual environment and install dependencies:

```bash id="pbn8gx"
python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
```

Start PostgreSQL, ClickHouse, and the ETL container:

```bash id="tpyf5h"
docker compose up -d
```

Run the tests:

```bash id="fvdpdp"
./01-run-tests.sh
```

Run the pipeline:

```bash id="ub4fpy"
./02-run-pipeline.sh
```

Run the monitoring dashboard:

```bash id="hskg4x"
./03-run-dashboard.sh
```

## Goal

The goal of this project is to demonstrate a complete **OLTP-to-OLAP data engineering pipeline**, including change capture, incremental ETL, analytical data modeling, and real-time pipeline monitoring.
