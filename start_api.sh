#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
if [ -f ".venv/bin/python" ]; then
    PYTHON_BIN=".venv/bin/python"
else
    PYTHON_BIN="python3"
fi
echo "Starting Sputnik Campus Companion FastAPI service on http://0.0.0.0:8000 ..."
$PYTHON_BIN api.py
