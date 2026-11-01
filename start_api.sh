#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

if [ -f ".venv/bin/python" ]; then
    PYTHON_BIN=".venv/bin/python"
elif command -v python3 >/dev/null 2>&1; then
    if python3 -c "import fastapi, pandas, sklearn" 2>/dev/null; then
        PYTHON_BIN="python3"
    else
        echo "[ERROR] Virtual environment (.venv) not found and system python3 is missing required packages (fastapi, pandas, scikit-learn)."
        echo "Please activate your virtual environment or run: python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt"
        exit 1
    fi
else
    echo "[ERROR] No Python interpreter found. Please install Python 3.10+."
    exit 1
fi

echo "Starting Sputnik Campus Companion FastAPI service on http://0.0.0.0:8000 ..."
exec "$PYTHON_BIN" api.py

