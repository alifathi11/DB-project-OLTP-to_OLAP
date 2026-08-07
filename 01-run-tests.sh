#!/bin/bash

set -e

PROJECT_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

source "$PROJECT_ROOT/.venv/bin/activate"
cd "$PROJECT_ROOT/pipeline"
python -m unittest discover -s tests -v
