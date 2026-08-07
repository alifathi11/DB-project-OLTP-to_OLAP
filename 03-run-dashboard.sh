#!/bin/bash

set -e

PROJECT_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

source "$PROJECT_ROOT/.venv/bin/activate"
streamlit run "$PROJECT_ROOT/pipeline/dashboard.py"
