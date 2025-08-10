#!/bin/bash

echo "======================================"
echo "🚀 SEM Campaign Planner - Web UI"
echo "======================================"

# Activate virtual environment if it exists
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
    echo "✅ Virtual environment activated"
fi

# Check if streamlit is installed
if ! command -v streamlit &> /dev/null; then
    echo "❌ Streamlit not found. Installing..."
    pip install streamlit plotly
fi

echo ""
echo "Starting Streamlit app..."
echo "======================================"
echo ""
echo "📱 The app will open in your browser automatically"
echo "If not, navigate to: http://localhost:8501"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Run streamlit
streamlit run app.py --server.port 8501 --server.address localhost