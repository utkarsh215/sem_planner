#!/bin/bash

echo "=================================="
echo "SEM Campaign Planner - Setup"
echo "=================================="

# Check Python version
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    echo "Please install Python 3.8 or higher"
    exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
echo "Python version: $PYTHON_VERSION"

# Create virtual environment (optional but recommended)
echo ""
echo "Creating virtual environment..."
python3 -m venv venv 2>/dev/null || true

# Activate virtual environment if it exists
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
    echo "Virtual environment activated"
fi

# Install dependencies
echo ""
echo "Installing dependencies..."
pip3 install --upgrade pip
pip3 install -r requirements.txt

# Download NLTK data
echo ""
echo "Downloading NLTK data..."
python3 -c "import nltk; nltk.download('stopwords', quiet=True)"

# Check if Playwright needs browser installation
echo ""
echo "Checking Playwright browsers..."
python3 -c "from playwright.sync_api import sync_playwright" 2>/dev/null || playwright install chromium

# Create output directory
mkdir -p output

echo ""
echo "=================================="
echo "Setup complete!"
echo "=================================="
echo ""
echo "To run the planner:"
echo "  python3 run.py"
echo ""
echo "To use your own data:"
echo "  1. Edit config/config.yaml"
echo "  2. Add your brand and competitor URLs"
echo "  3. Set your budgets"
echo "  4. Run: python3 run.py"