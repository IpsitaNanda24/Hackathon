#!/usr/bin/env python3
"""
Simplified Streamlit startup for Cloud Run - Fallback mode
This bypasses MCP server issues and starts only Streamlit
"""
import os
import sys
import subprocess

def start_streamlit():
    """Start Streamlit with Cloud Run optimized settings"""
    print("🚀 Starting Streamlit in fallback mode...")
    
    # Get the app directory
    app_dir = os.path.dirname(os.path.abspath(__file__))
    app_file = os.path.join(app_dir, 'app.py')
    
    # Streamlit configuration for Cloud Run
    cmd = [
        sys.executable, '-m', 'streamlit', 'run', 
        app_file,
        '--server.port=8080',
        '--server.address=0.0.0.0',
        '--server.headless=true',
        '--browser.gatherUsageStats=false',
        '--server.enableCORS=false',
        '--server.enableXsrfProtection=false',
        '--theme.base=light',
        '--server.runOnSave=false'
    ]
    
    print(f"📍 Running: {' '.join(cmd)}")
    
    try:
        # Start Streamlit
        process = subprocess.run(cmd, cwd=app_dir)
        return process.returncode
    except Exception as e:
        print(f"❌ Error starting Streamlit: {e}")
        return 1

if __name__ == '__main__':
    print("🔧 A2A Weather Agent - Streamlit Fallback Startup")
    exit_code = start_streamlit()
    sys.exit(exit_code)