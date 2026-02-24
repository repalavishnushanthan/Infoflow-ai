#!/bin/bash
# InfoFlow AI Startup Script for macOS/Linux

echo ""
echo "============================================================"
echo "   InfoFlow AI - Enterprise Knowledge Assistant"
echo "============================================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.11+ from https://www.python.org"
    exit 1
fi

echo "[✓] Python found"

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "[*] Creating virtual environment..."
    python3 -m venv .venv
    echo "[✓] Virtual environment created"
fi

# Activate virtual environment
source .venv/bin/activate
echo "[✓] Virtual environment activated"

# Check if requirements are installed
if ! pip show flask > /dev/null 2>&1; then
    echo "[*] Installing dependencies..."
    echo ""
    echo "Note: First-time installation may take 5-10 minutes"
    echo "Downloading PyTorch and other large packages..."
    echo ""
    pip install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "ERROR: Failed to install dependencies"
        exit 1
    fi
    echo "[✓] Dependencies installed"
fi

echo ""
echo "============================================================"
echo "   Starting InfoFlow AI Server"
echo "============================================================"
echo ""
echo "🔐 Demo Credentials:"
echo "   Admin:      admin / admin123"
echo "   HR Manager: hr / hr123"
echo "   IT Support: it / it123"
echo ""
echo "🌐 Open in browser: http://localhost:5000"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""
echo "============================================================"
echo ""

# Run the app
python app.py
