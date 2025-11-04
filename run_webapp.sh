#!/bin/bash
# AI Agent Web Application Startup Script (Shell version)

echo "🤖 AI Agent Web Application Launcher"
echo "=================================================="

# Check if Python exists
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 not found, please install Python3 first"
    exit 1
fi

# Check if files exist
if [ ! -f "agent.py" ]; then
    echo "❌ Cannot find agent.py file"
    exit 1
fi

if [ ! -f "main.py" ]; then
    echo "❌ Cannot find main.py file"
    exit 1
fi

# Check and install Streamlit
echo "📦 Checking Streamlit installation status..."
if ! python3 -c "import streamlit" 2>/dev/null; then
    echo "⚠️ Streamlit not installed, installing..."
    python3 -m pip install streamlit
    if [ $? -ne 0 ]; then
        echo "❌ Streamlit installation failed"
        exit 1
    fi
    echo "✅ Streamlit installed successfully"
else
    echo "✅ Streamlit already installed"
fi

echo "🚀 Starting web application..."
echo "💡 Application will start at http://localhost:8501"
echo "💡 Press Ctrl+C to stop the application"
echo ""

# Start Streamlit application
python3 -m streamlit run agent.py \
    --server.port 8501 \
    --server.address localhost \
    --browser.gatherUsageStats false
