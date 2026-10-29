#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
export PYTHONPATH=".venv/lib/python3.14/site-packages:."
echo "Starting Sputnik Campus Companion FastAPI service on http://0.0.0.0:8000 ..."
python3 api.py
