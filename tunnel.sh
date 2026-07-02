#!/bin/bash

# Quick tunnel setup for Streamlit
# Usage: bash tunnel.sh

echo "🚀 Starting PDF Converter with Live Tunnel..."
echo ""

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found"
    exit 1
fi

# Activate venv
source venv/bin/activate

# Start API in background
echo "📌 Starting API server..."
python api/main.py &
API_PID=$!
sleep 3

# Start Streamlit in background
echo "📌 Starting Streamlit..."
streamlit run app.py --server.port 8501 &
STREAMLIT_PID=$!
sleep 3

echo ""
echo "✅ Both services are running!"
echo ""
echo "📍 Local URL: http://localhost:8501"
echo ""
echo "Now, for live tunnel, choose one:"
echo ""
echo "Option A: Use ngrok (if you have auth token)"
echo "   $ ngrok http 8501"
echo ""
echo "Option B: Use Streamlit Community Cloud"
echo "   1. Go to https://share.streamlit.io"
echo "   2. Push this repo to GitHub"
echo "   3. Deploy from there"
echo "   4. Share the generated URL"
echo ""
echo "Press Ctrl+C to stop"
echo ""

# Keep running
wait
