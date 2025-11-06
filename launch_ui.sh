#!/bin/bash

# Launch script for Streamlit Web Interface

echo "🚀 Launching Retail Churn Prediction Web Interface..."
echo ""

# Check if streamlit is installed
if ! python3 -c "import streamlit" 2>/dev/null; then
    echo "⚠️  Streamlit not installed. Installing now..."
    pip3 install -q streamlit pillow
    echo "✅ Streamlit installed"
    echo ""
fi

# Launch Streamlit
echo "🌐 Opening web interface in your browser..."
echo ""
echo "📍 URL: http://localhost:8501"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

streamlit run streamlit_app.py
