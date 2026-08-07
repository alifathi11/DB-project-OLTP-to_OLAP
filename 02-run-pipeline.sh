#!/bin/bash

set -e

PROJECT_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

source "$PROJECT_ROOT/.venv/bin/activate"
python3 "$PROJECT_ROOT/pipeline/main.py"
