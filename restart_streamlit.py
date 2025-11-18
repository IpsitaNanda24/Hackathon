#!/usr/bin/env python3
"""
Quick fix to restart Streamlit with clean session
"""
import subprocess
import time
import sys
import os

def restart_streamlit():
    print("🔄 Restarting Streamlit app to clear session state...")
    
    # Kill existing Streamlit processes
    try:
        subprocess.run("taskkill /F /IM streamlit.exe 2>nul", shell=True, timeout=10)
        print("✅ Stopped existing Streamlit processes")
    except:
        print("ℹ️  No existing Streamlit processes to stop")
    
    time.sleep(2)
    
    # Start fresh Streamlit
    try:
        print("🚀 Starting fresh Streamlit app...")
        subprocess.Popen(
            ["streamlit", "run", "app.py", "--server.port", "8500"],
            creationflags=subprocess.CREATE_NEW_CONSOLE
        )
        
        time.sleep(3)
        print("✅ Streamlit restarted successfully!")
        print("🌐 Access your app at: http://localhost:8500")
        print("💡 Try your query again - the HTML should render properly now")
        
    except Exception as e:
        print(f"❌ Failed to restart Streamlit: {e}")

if __name__ == "__main__":
    restart_streamlit()