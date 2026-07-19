#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

echo "================================================"
echo "  CashSetu - setting up (first run only)..."
echo "================================================"

PYTHON_BIN=python3
if ! command -v $PYTHON_BIN &> /dev/null; then
    echo "python3 was not found. Install Python 3.10+ and re-run this script."
    exit 1
fi

if [ ! -d "venv" ]; then
    $PYTHON_BIN -m venv venv
fi

source venv/bin/activate
pip install --quiet --upgrade pip
pip install --quiet -r backend/requirements.txt

echo ""
echo "================================================"
echo "  Starting CashSetu... open http://localhost:8000"
echo "  Press CTRL+C to stop the server"
echo "================================================"
python backend/main.py
