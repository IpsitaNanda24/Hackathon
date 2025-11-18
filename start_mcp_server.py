#!/usr/bin/env python3
"""
Simple MCP Server Startup Script
"""
import os
import sys
import subprocess
import time

def start_mcp_server():
    """Start the MCP server with proper error handling"""
    print("🚀 Starting MCP Server...")
    
    # Set working directory to mcp_server
    mcp_dir = os.path.join(os.path.dirname(__file__), 'mcp_server')
    
    if not os.path.exists(mcp_dir):
        print("❌ MCP server directory not found!")
        return False
    
    server_file = os.path.join(mcp_dir, 'http_server.py')
    if not os.path.exists(server_file):
        print("❌ http_server.py not found!")
        return False
    
    try:
        # Change to mcp_server directory
        os.chdir(mcp_dir)
        print(f"📁 Changed to directory: {os.getcwd()}")
        
        # Start the server
        print("▶️ Starting MCP server on port 8001...")
        result = subprocess.run([sys.executable, 'http_server.py'], 
                              check=False, 
                              capture_output=False)
        
        print(f"🔧 Server process ended with code: {result.returncode}")
        return True
        
    except Exception as e:
        print(f"❌ Error starting MCP server: {e}")
        return False

if __name__ == "__main__":
    start_mcp_server()