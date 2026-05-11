#!/bin/bash
cd "$(dirname "$0")/../.."

echo "[Unified Local AI Gateway] Initializing..."

# Check if Python is installed
if ! command -v python3 &> /dev/null
then
    echo "[ERROR] Python 3 not found. Please install Python 3.10+"
    exit 1
fi

# Install/Update dependencies
if [ ! -d "venv" ]; then
    echo "[INFO] Creating virtual environment..."
    python3 -m venv venv
fi
source venv/bin/activate
echo "[INFO] Syncing dependencies..."
pip install -q -r requirements.txt

# Run the launcher
python3 launcher.py
