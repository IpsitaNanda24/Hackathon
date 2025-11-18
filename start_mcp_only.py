#!/usr/bin/env python3
"""
Simple MCP server starter - for debugging
"""
import os
import sys
import subprocess

def start_mcp_server():
    """Start only the MCP server"""
    print("🚀 Starting A2A Weather Intelligence MCP Server...")
    
    # Change to project root
    project_root = os.path.dirname(os.path.abspath(__file__))
    os.chdir(project_root)
    print(f"📁 Working directory: {project_root}")
    
    # Add mcp_server to Python path and start server directly
    mcp_dir = os.path.join(project_root, 'mcp_server')
    if not os.path.exists(mcp_dir):
        print(f"❌ MCP directory not found: {mcp_dir}")
        return False
    
    sys.path.insert(0, mcp_dir)
    print(f"📁 Added to Python path: {mcp_dir}")
    
    try:
        print("📡 Loading MCP server components...")
        
        # Import and start the server
        from mcp_server.http_server import app
        import uvicorn
        
        print("✅ MCP server components loaded successfully")
        print("📡 Server starting on http://127.0.0.1:8001")
        print("   Health Check: http://127.0.0.1:8001/health")
        print("   Documentation: http://127.0.0.1:8001/docs")
        print("⏹️ Press Ctrl+C to stop")
        print("=" * 50)
        
        # Start the server with uvicorn
        uvicorn.run(
            app, 
            host='127.0.0.1', 
            port=8001, 
            log_level='warning',
            access_log=False
        )
        
        return True
        
    except KeyboardInterrupt:
        print("\n🛑 MCP Server stopped by user")
        return True
        
    except Exception as e:
        print(f"❌ Error starting MCP server: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    start_mcp_server()