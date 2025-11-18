#!/bin/bash

# Startup script for A2A Weather Agent Cloud Run deployment
# Starts both MCP server and Streamlit app

echo "🚀 Starting A2A Weather Agent services..."

# Start MCP server in background
echo "📡 Starting MCP server on port 8001..."
cd /app/mcp_server
python http_server.py &
MCP_PID=$!

# Wait a moment for MCP server to start
sleep 5

# Check if MCP server started successfully
if kill -0 $MCP_PID 2>/dev/null; then
    echo "✅ MCP server started successfully (PID: $MCP_PID)"
else
    echo "❌ MCP server failed to start"
    exit 1
fi

# Start Streamlit app
echo "🌐 Starting Streamlit app on port ${PORT:-8080}..."
cd /app

# Export environment variables for the app
export MCP_SERVER_URL="http://localhost:8001"
export STREAMLIT_SERVER_HEADLESS=true
export STREAMLIT_BROWSER_GATHER_USAGE_STATS=false

# Start Streamlit
exec streamlit run app.py \
    --server.port=${PORT:-8080} \
    --server.address=0.0.0.0 \
    --server.headless=true \
    --server.fileWatcherType=none \
    --browser.gatherUsageStats=false