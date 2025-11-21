#!/bin/bash
# Run script for AI Agricultural Drone System

echo "========================================"
echo "AI-Powered Drone for Precision Agriculture"
echo "========================================"
echo ""

# Check Python version
python3 --version 2>/dev/null || python --version

# Check if virtual environment exists
if [ -d "venv" ]; then
    echo "Activating virtual environment..."
    source venv/bin/activate
fi

# Parse arguments
case "$1" in
    "demo")
        echo "Running full demo..."
        python main.py
        ;;
    "quick")
        echo "Running quick demo..."
        python main.py --quick
        ;;
    "web")
        echo "Starting web dashboard..."
        echo "Open http://127.0.0.1:5000 in your browser"
        python app.py
        ;;
    "test")
        echo "Running tests..."
        python tests/test_system.py
        ;;
    "install")
        echo "Installing dependencies..."
        pip install -r requirements.txt
        ;;
    *)
        echo "Usage: ./run.sh [command]"
        echo ""
        echo "Commands:"
        echo "  demo    - Run full demonstration"
        echo "  quick   - Run quick 1-minute demo"
        echo "  web     - Start web dashboard"
        echo "  test    - Run unit tests"
        echo "  install - Install dependencies"
        echo ""
        echo "Example: ./run.sh demo"
        ;;
esac
