#!/usr/bin/env python3
"""
Start the enhanced MCP server with geocoding tools
"""
import uvicorn
import sys
import os

# Add the mcp_server directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'mcp_server'))

from http_server import app

if __name__ == "__main__":
    print("🚀 Starting enhanced MCP server with geocoding tools on port 8002...")
    print("📍 Available geocoding tools:")
    print("   - geocode_city: Convert city names to coordinates") 
    print("   - geocode_zip: Convert ZIP codes to coordinates")
    print("   - geocode_address: Convert addresses to coordinates")
    print("   - reverse_geocode: Convert coordinates to location names")
    print("   - geocode_location: Legacy flexible geocoding endpoint")
    print()
    
    uvicorn.run(app, host="127.0.0.1", port=8002)