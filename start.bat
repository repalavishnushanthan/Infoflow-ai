@echo off
REM InfoFlow AI Startup Script for Windows
REM This script sets up and runs the InfoFlow AI application

echo.
echo ============================================================
echo    InfoFlow AI - Enterprise Knowledge Assistant
echo ============================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.11+ from https://www.python.org
    pause
    exit /b 1
)

echo [✓] Python found

REM Check if virtual environment exists
if not exist ".venv" (
    echo [*] Creating virtual environment...
    python -m venv .venv
    echo [✓] Virtual environment created
)

REM Activate virtual environment
call .venv\Scripts\activate.bat
echo [✓] Virtual environment activated

REM Check if requirements are installed
pip show flask >nul 2>&1
if errorlevel 1 (
    echo [*] Installing dependencies...
    echo.
    echo Note: First-time installation may take 5-10 minutes
    echo Downloading PyTorch and other large packages...
    echo.
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ERROR: Failed to install dependencies
        pause
        exit /b 1
    )
    echo [✓] Dependencies installed
)

echo.
echo ============================================================
echo    Starting InfoFlow AI Server
echo ============================================================
echo.
echo 🔐 Demo Credentials:
echo    Admin:      admin / admin123
echo    HR Manager: hr / hr123
echo    IT Support: it / it123
echo.
echo 🌐 Open in browser: http://localhost:5000
echo.
echo Press Ctrl+C to stop the server
echo.
echo ============================================================
echo.

REM Run the app
python app.py

pause
