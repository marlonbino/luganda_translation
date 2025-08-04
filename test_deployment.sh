#!/bin/bash

# Test script for Luganda Translator deployment
# Usage: ./test_deployment.sh <RENDER_URL>

if [ $# -eq 0 ]; then
    echo "Usage: $0 <RENDER_URL>"
    echo "Example: $0 https://your-app.onrender.com"
    exit 1
fi

RENDER_URL=$1
echo "🧪 Testing Luganda Translator deployment at: $RENDER_URL"
echo "=================================================="

echo ""
echo "📋 1. Testing /docs endpoint..."
curl -s -I "$RENDER_URL/docs" | head -1

echo ""
echo "📋 2. Testing health endpoint..."
curl -s "$RENDER_URL/health" | jq 2>/dev/null || curl -s "$RENDER_URL/health"

echo ""
echo "📋 3. Testing models endpoint..."
curl -s "$RENDER_URL/models" | jq 2>/dev/null || curl -s "$RENDER_URL/models"

echo ""
echo "📋 4. Testing sample translations..."

# Sample Luganda phrases
declare -a phrases=(
    "Webale nnyo"
    "Ssebo buli kimu kiri bulungi" 
    "Tugenda wa"
    "Osuubira otya"
    "Kino kibadde kirungi nnyo"
)

for phrase in "${phrases[@]}"; do
    echo ""
    echo "🔄 Translating: '$phrase'"
    response=$(curl -s -X POST "$RENDER_URL/translate" \
        -H "Content-Type: application/json" \
        -d "{\"text\": \"$phrase\"}")
    
    if command -v jq &> /dev/null; then
        echo "$response" | jq
    else
        echo "$response"
    fi
done

echo ""
echo "✅ Testing complete! Visit $RENDER_URL/docs for interactive API documentation."
