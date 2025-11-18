#!/usr/bin/env python3
"""
Startup script for the A2A Weather Agent Application
Starts both the MCP server and Streamlit app in the correct order
"""

import subprocess
import time
import sys
import os
import requests
import threading
from pathlib import Path

def start_mcp_server():
    """Start the MCP server in a separate process"""
    print("🚀 Starting MCP server...")
    
    mcp_dir = Path(__file__).parent / "mcp_server"
    if not mcp_dir.exists():
        print(f"❌ MCP server directory not found: {mcp_dir}")
        return None
    
    try:
        # Start MCP server as a subprocess
        mcp_process = subprocess.Popen([
            sys.executable, "http_server.py", "--host", "127.0.0.1", "--port", "8001"
        ], cwd=mcp_dir, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        
        # Give it time to start
        time.sleep(3)
        
        # Check if it's running
        try:
            response = requests.get("http://localhost:8001/health", timeout=2)
            if response.status_code == 200:
                print("✅ MCP server started successfully on port 8001")
                return mcp_process
            else:
                print(f"⚠️ MCP server responded with status {response.status_code}")
        except requests.exceptions.RequestException:
            print("⚠️ MCP server is starting but health check failed")
            print("   App will run in fallback mode")
            
        return mcp_process
        
    except Exception as e:
        print(f"❌ Failed to start MCP server: {e}")
        print("   App will run in fallback mode without enhanced features")
        return None

def start_streamlit_app():
    """Start the Streamlit application"""
    print("🚀 Starting Streamlit app...")
    
    try:
        # Start Streamlit app
        streamlit_process = subprocess.Popen([
            sys.executable, "-m", "streamlit", "run", "app.py", 
            "--server.port", "8501",
            "--server.headless", "true"
        ], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        
        # Give it time to start
        time.sleep(5)
        
        # Check if it's running
        try:
            response = requests.get("http://localhost:8501", timeout=5)
            if response.status_code == 200:
                print("✅ Streamlit app started successfully!")
                print("🌐 Access your app at: http://localhost:8501")
                return streamlit_process
            else:
                print(f"⚠️ Streamlit app responded with status {response.status_code}")
        except requests.exceptions.RequestException as e:
            print(f"⚠️ Streamlit app health check failed: {e}")
            
        return streamlit_process
        
    except Exception as e:
        print(f"❌ Failed to start Streamlit app: {e}")
        return None

def monitor_process(process, name):
    """Monitor a process and print its output"""
    if process is None:
        return
        
    def read_output():
        for line in iter(process.stdout.readline, ''):
            print(f"[{name}] {line.strip()}")
    
    thread = threading.Thread(target=read_output, daemon=True)
    thread.start()

def main():
    print("=" * 60)
    print("🌤️  A2A Weather Agent Application Startup")
    print("=" * 60)
    
    # Change to the application directory
    app_dir = Path(__file__).parent
    os.chdir(app_dir)
    print(f"📁 Working directory: {app_dir}")
    
    # Start MCP server first
    mcp_process = start_mcp_server()
    if mcp_process:
        monitor_process(mcp_process, "MCP")
    
    # Start Streamlit app
    streamlit_process = start_streamlit_app()
    if streamlit_process:
        monitor_process(streamlit_process, "Streamlit")
    else:
        print("❌ Failed to start Streamlit app. Exiting.")
        if mcp_process:
            mcp_process.terminate()
        sys.exit(1)
    
    print("\n" + "=" * 60)
    print("🎉 Application started successfully!")
    print("🌐 Streamlit App: http://localhost:8501")
    if mcp_process:
        print("🔧 MCP Server: http://localhost:8001")
    print("=" * 60)
    print("Press Ctrl+C to stop all services")
    
    try:
        # Keep the main process alive
        while True:
            time.sleep(1)
            
            # Check if processes are still running
            if streamlit_process.poll() is not None:
                print("⚠️ Streamlit process stopped")
                break
                
            if mcp_process and mcp_process.poll() is not None:
                print("⚠️ MCP server process stopped")
                # Don't break - app can run without MCP server
                
    except KeyboardInterrupt:
        print("\n🛑 Shutting down services...")
        
        # Terminate processes gracefully
        if streamlit_process:
            streamlit_process.terminate()
            try:
                streamlit_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                streamlit_process.kill()
        
        if mcp_process:
            mcp_process.terminate()
            try:
                mcp_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                mcp_process.kill()
        
        print("✅ All services stopped")

if __name__ == "__main__":
    main()