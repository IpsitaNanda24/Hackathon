#!/usr/bin/env python3
"""
Quick server status check
"""
import requests
import time

def check_mcp_server():
    """Check MCP server status"""
    try:
        response = requests.get('http://127.0.0.1:8001/', timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ MCP Server: {data['name']} v{data['version']}")
            print(f"   📊 Tools: {len(data['available_tools'])}")
            print(f"   🌍 Geocoding: {'✅' if 'geocoding' in data.get('tool_categories', {}) else '❌'}")
            return True
    except Exception as e:
        print(f"❌ MCP Server: {e}")
        return False

def check_streamlit_app():
    """Check Streamlit app status"""
    try:
        response = requests.get('http://127.0.0.1:8500/', timeout=5)
        if response.status_code == 200:
            print("✅ Streamlit App: Running on port 8500")
            return True
    except Exception as e:
        print(f"❌ Streamlit App: {e}")
        return False

if __name__ == "__main__":
    print("🔍 Checking server status...")
    print("=" * 40)
    
    mcp_ok = check_mcp_server()
    streamlit_ok = check_streamlit_app()
    
    print("\n" + "=" * 40)
    if mcp_ok and streamlit_ok:
        print("🎉 All servers are running successfully!")
        print("🌐 Ready to use: http://localhost:8500")
    else:
        print("⚠️ Some servers need attention.")