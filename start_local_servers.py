#!/usr/bin/env python3
"""
A2A Weather Intelligence System - Local Server Startup
Starts both MCP server and Streamlit app for local development
"""

import sys
import os
import subprocess
import time
import signal
import atexit
from pathlib import Path

# Add mcp_server to path
current_dir = Path(__file__).parent
mcp_server_dir = current_dir / "mcp_server"
sys.path.insert(0, str(mcp_server_dir))

def cleanup_processes():
    """Clean up any existing processes"""
    try:
        subprocess.run(["taskkill", "/f", "/im", "python.exe"], 
                      capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)
        subprocess.run(["taskkill", "/f", "/im", "streamlit.exe"], 
                      capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)
    except:
        pass

def start_mcp_server():
    """Start the MCP server"""
    print("🚀 Starting A2A MCP Server...")
    print("   📡 Host: 127.0.0.1:8001")
    print("   💚 Health: http://127.0.0.1:8001/health")
    print("   🛠️  Tools: http://127.0.0.1:8001/tools")
    
    # Start MCP server in subprocess
    mcp_cmd = [
        sys.executable, "-c",
        f"""
import sys
sys.path.insert(0, r'{mcp_server_dir}')
from mcp_server.http_server import app
import uvicorn
uvicorn.run(app, host='127.0.0.1', port=8001, log_level='warning')
"""
    ]
    
    return subprocess.Popen(mcp_cmd, cwd=current_dir)

def start_streamlit():
    """Start the Streamlit app"""
    print("🌟 Starting Streamlit App...")
    print("   🌐 URL: http://localhost:8501")
    print("   📊 A2A Weather Intelligence Dashboard")
    
    streamlit_cmd = [
        sys.executable, "-m", "streamlit", "run", "app.py",
        "--server.port", "8501",
        "--server.headless", "true"
    ]
    
    return subprocess.Popen(streamlit_cmd, cwd=current_dir)

def main():
    """Main startup function"""
    print("=" * 60)
    print("🌤️  A2A WEATHER INTELLIGENCE SYSTEM")
    print("=" * 60)
    print("🔧 Starting Local Development Servers...")
    print()
    
    # Clean up existing processes
    cleanup_processes()
    time.sleep(2)
    
    try:
        # Start MCP server
        mcp_process = start_mcp_server()
        time.sleep(5)  # Give MCP server time to start
        
        # Verify MCP server is running
        try:
            import requests
            response = requests.get('http://127.0.0.1:8001/health', timeout=3)
            if response.status_code == 200:
                print("✅ MCP Server: ONLINE")
            else:
                print(f"⚠️ MCP Server: Responded with {response.status_code}")
        except Exception as e:
            print(f"❌ MCP Server: Connection failed - {e}")
        
        # Start Streamlit
        streamlit_process = start_streamlit()
        time.sleep(3)  # Give Streamlit time to start
        
        print()
        print("🎉 SERVERS READY!")
        print("=" * 60)
        print("🌐 Streamlit App: http://localhost:8501")
        print("📡 MCP Server: http://127.0.0.1:8001")
        print("💚 Health Check: http://127.0.0.1:8001/health")
        print("🛠️  Tools API: http://127.0.0.1:8001/tools")
        print("=" * 60)
        print("🔴 Press Ctrl+C to stop all servers")
        print()
        
        # Keep running until interrupted
        try:
            while True:
                if mcp_process.poll() is not None:
                    print("❌ MCP Server stopped unexpectedly")
                    break
                if streamlit_process.poll() is not None:
                    print("❌ Streamlit stopped unexpectedly")
                    break
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n🛑 Shutting down servers...")
            
        # Cleanup
        try:
            mcp_process.terminate()
            streamlit_process.terminate()
            time.sleep(2)
            mcp_process.kill()
            streamlit_process.kill()
        except:
            pass
            
        cleanup_processes()
        print("✅ All servers stopped")
        
    except Exception as e:
        print(f"❌ Startup error: {e}")
        cleanup_processes()
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())