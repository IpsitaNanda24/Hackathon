#!/usr/bin/env python3
"""
Server restart script for A2A Weather Agent system
"""
import subprocess
import time
import os
import signal
import requests
from pathlib import Path

def kill_processes_on_ports(ports):
    """Kill processes running on specified ports"""
    for port in ports:
        try:
            # Find process using the port
            result = subprocess.run(
                f'netstat -ano | findstr ":{port}"',
                shell=True, 
                capture_output=True, 
                text=True
            )
            
            if result.stdout:
                lines = result.stdout.strip().split('\n')
                for line in lines:
                    if 'LISTENING' in line:
                        parts = line.split()
                        if len(parts) >= 5:
                            pid = parts[-1]
                            try:
                                subprocess.run(f'taskkill /PID {pid} /F', shell=True, timeout=5)
                                print(f"✅ Killed process {pid} on port {port}")
                            except subprocess.TimeoutExpired:
                                print(f"⚠️ Timeout killing process {pid} on port {port}")
                            except Exception as e:
                                print(f"❌ Error killing process {pid}: {e}")
        except Exception as e:
            print(f"❌ Error checking port {port}: {e}")

def start_mcp_server():
    """Start the MCP server"""
    print("🚀 Starting MCP Server...")
    
    mcp_dir = Path("mcp_server")
    if not mcp_dir.exists():
        print("❌ MCP server directory not found!")
        return False
    
    try:
        # Start MCP server in background
        subprocess.Popen(
            ["python", "http_server.py"],
            cwd=str(mcp_dir),
            creationflags=subprocess.CREATE_NEW_CONSOLE
        )
        
        # Wait a bit and test connection
        time.sleep(3)
        
        try:
            response = requests.get('http://127.0.0.1:8001/', timeout=5)
            if response.status_code == 200:
                data = response.json()
                print(f"✅ MCP Server running: {data['name']} v{data['version']}")
                return True
        except:
            pass
            
        print("⚠️ MCP Server started but not responding yet")
        return True
        
    except Exception as e:
        print(f"❌ Failed to start MCP server: {e}")
        return False

def start_streamlit_app():
    """Start the Streamlit app"""
    print("🚀 Starting Streamlit App...")
    
    try:
        # Start Streamlit app in background
        subprocess.Popen(
            ["streamlit", "run", "app.py", "--server.port", "8501"],
            creationflags=subprocess.CREATE_NEW_CONSOLE
        )
        
        time.sleep(2)
        print("✅ Streamlit app started on http://localhost:8501")
        return True
        
    except Exception as e:
        print(f"❌ Failed to start Streamlit app: {e}")
        return False

def main():
    print("🔄 Restarting A2A Weather Agent System...")
    print("=" * 50)
    
    # Stop existing servers
    print("🛑 Stopping existing servers...")
    ports_to_kill = [8001, 8500, 8501, 8502, 8503, 8504, 8505, 8506]
    kill_processes_on_ports(ports_to_kill)
    
    time.sleep(2)
    
    # Start MCP server
    mcp_started = start_mcp_server()
    
    time.sleep(3)
    
    # Start Streamlit app
    streamlit_started = start_streamlit_app()
    
    print("\n" + "=" * 50)
    print("🎯 Server Restart Summary:")
    print(f"📡 MCP Server (port 8001): {'✅ Started' if mcp_started else '❌ Failed'}")
    print(f"🌐 Streamlit App (port 8501): {'✅ Started' if streamlit_started else '❌ Failed'}")
    
    if mcp_started and streamlit_started:
        print("\n🎉 All servers restarted successfully!")
        print("🌐 Access your app at: http://localhost:8501")
    else:
        print("\n⚠️ Some servers failed to start. Check the console output.")

if __name__ == "__main__":
    main()