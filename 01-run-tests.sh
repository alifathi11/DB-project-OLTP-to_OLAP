#!/bin/bash 

set -e 

source .venv/bin/activate
python -m unittest discover -s test -v
