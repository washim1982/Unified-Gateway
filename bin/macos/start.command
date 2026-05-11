#!/bin/bash
cd "$(dirname "$0")/../.."

echo "[Unified Local AI Gateway] Initializing for macOS..."

# Check if Python is installed
if ! command -v python3 &> /dev/null
then
    echo "[ERROR] Python 3 not found. Please install Python 3.10+"
    exit 1
fi

# Install dependencies if needed
if [ ! -d "venv" ]; then
    echo "[INFO] Creating virtual environment..."
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
else
    source venv/bin/activate
fi

# Run the launcher
python3 launcher.py
