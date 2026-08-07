#!/bin/bash

set -e 

python pipeline/initial_load_postgres.py
python pipeline/initial_load_clickhouse.py
