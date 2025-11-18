#!/usr/bin/env python3
"""
Start the enhanced MCP server with geocoding tools on port 8001
"""
import uvicorn
import sys
import os

# Add the mcp_server directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'mcp_server'))

from http_server import app

if __name__ == "__main__":
    print("🚀 Starting enhanced MCP server with geocoding tools on port 8001...")
    print("📍 Available tools:")
    print("   Weather: get_weather_by_city, get_weather_by_zip, get_alerts, get_air_quality, get_news")
    print("   Geocoding: geocode_city, geocode_zip, geocode_address, reverse_geocode, geocode_location")
    print("   BigQuery: get_past_storm_events, get_storm_events_by_coordinates, get_storm_events_by_zip")
    print()
    
    try:
        uvicorn.run(app, host="127.0.0.1", port=8001)
    except Exception as e:
        print(f"Failed to start server: {e}")
        print("Trying alternative port 8003...")
        uvicorn.run(app, host="127.0.0.1", port=8003)