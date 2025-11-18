"""
A2A Weather Intelligence System - Local Development Setup
Simple and reliable server startup script
"""

import subprocess
import sys
import time
import signal
import os
from pathlib import Path

def cleanup():
    """Clean up any existing processes"""
    try:
        subprocess.run(["taskkill", "/f", "/im", "python.exe"], 
                      capture_output=True, shell=True)
        subprocess.run(["taskkill", "/f", "/im", "streamlit.exe"], 
                      capture_output=True, shell=True)
        time.sleep(2)
        print("✅ Cleaned up existing processes")
    except:
        pass

def start_streamlit():
    """Start Streamlit app"""
    print("\n🌟 Starting A2A Weather Intelligence Dashboard...")
    print("   📊 Streamlit App on http://localhost:8501")
    print("   🌤️  Weather Intelligence with 6 Autonomous Agents")
    print("   🔴 Press Ctrl+C to stop")
    print("\n" + "="*50)
    
    try:
        # Run streamlit directly
        os.system("streamlit run app.py --server.port 8501")
    except KeyboardInterrupt:
        print("\n🛑 Stopping Streamlit...")
        cleanup()

def main():
    print("🌤️  A2A WEATHER INTELLIGENCE SYSTEM")
    print("="*50)
    print("🚀 Local Development Server")
    print("="*50)
    
    # Check if we're in the right directory
    if not Path("app.py").exists():
        print("❌ Error: app.py not found!")
        print("   Please run this script from the A2A_agent_for_hackathon directory")
        return 1
    
    # Clean up and start
    cleanup()
    start_streamlit()
    
    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n🛑 Shutting down...")
        cleanup()
        sys.exit(0)