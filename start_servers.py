"""
Multi-Server Startup Script
Starts MCP HTTP Server and Streamlit UI in separate processes
"""

import subprocess
import sys
import time
import os
from pathlib import Path

def start_servers():
    """Start all required servers for the application"""
    
    # Get the directory where this script is located
    script_dir = Path(__file__).parent.absolute()
    
    print("=" * 60)
    print("🚀 Starting Multi-Agent Weather System Servers")
    print("=" * 60)
    
    # Start MCP HTTP Server
    print("\n📡 Starting MCP HTTP Server on port 8000...")
    mcp_server_path = script_dir / "mcp_http_server.py"
    
    if not mcp_server_path.exists():
        print(f"❌ Error: {mcp_server_path} not found!")
        sys.exit(1)
    
    mcp_process = subprocess.Popen(
        [sys.executable, str(mcp_server_path)],
        cwd=str(script_dir),
        creationflags=subprocess.CREATE_NEW_CONSOLE if sys.platform == 'win32' else 0
    )
    
    # Wait a bit for MCP server to start
    print("⏳ Waiting for MCP server to initialize...")
    time.sleep(3)
    
    # Start Streamlit UI
    print("\n🌐 Starting Streamlit UI on port 8502...")
    app_path = script_dir / "app.py"
    
    if not app_path.exists():
        print(f"❌ Error: {app_path} not found!")
        mcp_process.terminate()
        sys.exit(1)
    
    streamlit_process = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", str(app_path), "--server.port", "8502"],
        cwd=str(script_dir),
        creationflags=subprocess.CREATE_NEW_CONSOLE if sys.platform == 'win32' else 0
    )
    
    print("\n" + "=" * 60)
    print("✅ All servers started successfully!")
    print("=" * 60)
    print("\n📍 Access Points:")
    print("   • MCP HTTP Server: http://localhost:8001")
    print("   • Streamlit UI:    http://localhost:8502")
    print("\n💡 Tip: Both servers are running in separate windows")
    print("   Close those windows or press Ctrl+C to stop servers\n")
    
    try:
        # Keep the main process alive
        print("⌛ Monitoring servers (Press Ctrl+C to stop all)...")
        while True:
            time.sleep(1)
            
            # Check if processes are still running
            if mcp_process.poll() is not None:
                print("\n❌ MCP Server stopped unexpectedly!")
                streamlit_process.terminate()
                break
            
            if streamlit_process.poll() is not None:
                print("\n❌ Streamlit UI stopped unexpectedly!")
                mcp_process.terminate()
                break
                
    except KeyboardInterrupt:
        print("\n\n🛑 Shutting down servers...")
        mcp_process.terminate()
        streamlit_process.terminate()
        print("✅ All servers stopped.")
        sys.exit(0)

if __name__ == "__main__":
    start_servers()
