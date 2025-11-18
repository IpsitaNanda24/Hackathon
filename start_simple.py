#!/usr/bin/env python3
"""
Simple Streamlit startup for Cloud Run deployment
"""

import os
import sys
import subprocess

def main():
    """Start Streamlit application directly"""
    try:
        # Set environment variables
        os.environ['STREAMLIT_SERVER_PORT'] = str(os.environ.get('PORT', 8080))
        os.environ['STREAMLIT_SERVER_ADDRESS'] = '0.0.0.0'
        os.environ['STREAMLIT_SERVER_HEADLESS'] = 'true'
        os.environ['STREAMLIT_BROWSER_GATHER_USAGE_STATS'] = 'false'
        
        print("🚀 Starting A2A Weather Intelligence System...")
        print(f"Port: {os.environ.get('PORT', 8080)}")
        
        # Start Streamlit
        cmd = [
            sys.executable, '-m', 'streamlit', 'run', 'app.py',
            '--server.port', str(os.environ.get('PORT', 8080)),
            '--server.address', '0.0.0.0',
            '--server.headless', 'true',
            '--server.enableCORS', 'false',
            '--server.enableXsrfProtection', 'false'
        ]
        
        subprocess.run(cmd, check=True)
        
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()