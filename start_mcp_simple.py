"""
Simple MCP Server Starter
"""
import sys
import os
from pathlib import Path

# Add mcp_server to Python path
current_dir = Path(__file__).parent
mcp_server_dir = current_dir / "mcp_server"
sys.path.insert(0, str(mcp_server_dir))

try:
    from http_server import app
    import uvicorn
    
    print("🚀 Starting A2A MCP Server...")
    print("   📡 Host: 127.0.0.1:8001")
    print("   💚 Health: http://127.0.0.1:8001/health")
    print("   🛠️  Tools: http://127.0.0.1:8001/tools")
    print("   Press Ctrl+C to stop")
    print()
    
    uvicorn.run(app, host="127.0.0.1", port=8001, log_level="info")
    
except Exception as e:
    print(f"❌ Error starting MCP server: {e}")
    import traceback
    traceback.print_exc()