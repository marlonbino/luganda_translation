#!/bin/bash

# Production start script for EC2 deployment

echo "🚀 Starting Luganda-English Translator Server (Production Mode)..."

# Change to the script's directory (luganda-translator)
cd "$(dirname "$0")"

# Activate virtual environment if it exists in parent directory
if [ -d "../translation_env" ]; then
    source ../translation_env/bin/activate
    echo "✅ Virtual environment activated"
fi

# Start the FastAPI server with Uvicorn on port 8000
# (Changed from port 80 to avoid conflicts)
echo "🎯 Starting FastAPI server with Uvicorn on 0.0.0.0:8000..."
sudo ../translation_env/bin/uvicorn app:app --host 0.0.0.0 --port 8000