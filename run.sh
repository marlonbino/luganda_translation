#!/bin/bash
echo "🚀 Starting Luganda-English Translator Server..."
echo "📡 MLflow Server: http://192.168.8.18:5000"
echo "🌐 Web Interface will be at: http://localhost:8000"
echo ""

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
    echo "✅ Virtual environment activated"
fi

# Install dependencies
echo "📦 Installing dependencies..."
pip install -r requirements.txt

# Start the server
echo "🎯 Starting FastAPI server..."
python app.py