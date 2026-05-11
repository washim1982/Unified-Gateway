@echo off
SETLOCAL EnableDelayedExpansion
cd /d "%~dp0..\.."

echo [Unified Local AI Gateway] Initializing...

:: Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python not found. Please install Python 3.10+
    pause
    exit /b 1
)

:: Install/Update dependencies
if not exist "venv" (
    echo [INFO] Creating virtual environment...
    python -m venv venv
)
call venv\Scripts\activate
echo [INFO] Syncing dependencies...
pip install -q -r requirements.txt

:: Run the launcher
python launcher.py

pause
