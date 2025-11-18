#!/usr/bin/env python3
"""
Simple Streamlit starter - for debugging
"""
import os
import sys
import subprocess
import time

def start_streamlit():
    """Start only Streamlit"""
    print("🌐 Starting Streamlit App...")
    
    # Change to project root
    project_root = os.path.dirname(os.path.abspath(__file__))
    os.chdir(project_root)
    print(f"📁 Working directory: {project_root}")
    
    # Set environment variables
    os.environ['MCP_SERVER_URL'] = 'http://localhost:8001'
    os.environ['STREAMLIT_SERVER_HEADLESS'] = 'true'
    os.environ['STREAMLIT_BROWSER_GATHER_USAGE_STATS'] = 'false'
    
    # Start streamlit process
    try:
        print("🚀 Starting Streamlit process...")
        process = subprocess.Popen([
            sys.executable, '-m', 'streamlit', 'run', 'app.py',
            '--server.port', '8080',
            '--server.address', '0.0.0.0',
            '--server.headless', 'true',
            '--server.fileWatcherType', 'none',
            '--browser.gatherUsageStats', 'false'
        ], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        
        print("⏳ Waiting for Streamlit to start...")
        time.sleep(3)
        
        # Check if process is still running
        if process.poll() is None:
            print("✅ Streamlit is running")
            print("🌐 Access at: http://localhost:8080")
            
            # Wait for process to finish
            try:
                process.wait()
            except KeyboardInterrupt:
                print("🛑 Stopping Streamlit...")
                process.terminate()
                
        else:
            stdout, _ = process.communicate()
            print(f"❌ Streamlit failed to start:")
            print(f"OUTPUT: {stdout}")
            
    except Exception as e:
        print(f"❌ Error starting Streamlit: {e}")

if __name__ == "__main__":
    start_streamlit()