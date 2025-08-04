#!/bin/bash

# Script to update README with actual Render deployment URL
# Usage: ./update_readme_url.sh <RENDER_URL>

if [ $# -eq 0 ]; then
    echo "Usage: $0 <RENDER_URL>"
    echo "Example: $0 https://your-app.onrender.com"
    exit 1
fi

RENDER_URL=$1

echo "📝 Updating README.md with deployment URL: $RENDER_URL"

# Update README.md with actual URL
sed -i "s|YOUR_RENDER_URL|$RENDER_URL|g" README.md

echo "✅ README.md updated successfully!"
echo ""
echo "📋 Updated URLs:"
echo "  - Production: $RENDER_URL"
echo "  - API Docs: $RENDER_URL/docs" 
echo "  - Health Check: $RENDER_URL/health"

# Show the badge line
echo ""
echo "🏅 Status badge:"
grep "Deployment Status" README.md
