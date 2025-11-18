#!/usr/bin/env python3
"""
Unified MCP HTTP Server
Complete weather and BigQuery storm events server with all tools in one place
"""

import sys
import os
from pathlib import Path
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
import uvicorn

# Add the script directory to Python path
script_dir = Path(__file__).parent.absolute()
sys.path.insert(0, str(script_dir))

# Import weather tools
try:
    from mcp_client import (
        get_weather_by_city as mcp_weather_city,
        get_weather_by_zip as mcp_weather_zip,
        get_alerts as mcp_alerts,
        get_air_quality as mcp_air_quality,
        get_news as mcp_news
    )
    weather_tools_available = True
    print("✅ Weather tools imported successfully")
except ImportError as e:
    weather_tools_available = False
    print(f"⚠️ Weather tools not available: {e}")

# Import BigQuery tools
try:
    from bigquery_tool import (
        get_past_storm_events,
        get_storm_events_by_coordinates,
        get_storm_events_by_zip,
        get_bigquery_info,
        bigquery_client
    )
    bigquery_tools_available = True
    print("✅ BigQuery tools imported successfully")
    print(f"📊 BigQuery client available: {bigquery_client.is_available()}")
except ImportError as e:
    bigquery_tools_available = False
    print(f"⚠️ BigQuery tools not available: {e}")

# Create FastAPI app
app = FastAPI(
    title="Unified MCP HTTP Server",
    description="Weather and BigQuery storm events server",
    version="2.0.0"
)


class ToolRequest(BaseModel):
    tool: str
    arguments: dict


@app.get("/")
async def root():
    """Server info endpoint"""
    available_tools = []
    tool_categories = {}
    
    # Weather tools
    if weather_tools_available:
        weather_tools = [
            "get_weather_by_city",
            "get_weather_by_zip", 
            "get_alerts",
            "get_air_quality",
            "get_news"
        ]
        available_tools.extend(weather_tools)
        tool_categories["weather"] = weather_tools
    
    # BigQuery tools
    if bigquery_tools_available:
        bigquery_tools = [
            "get_past_storm_events",
            "get_storm_events_by_coordinates",
            "get_storm_events_by_zip", 
            "get_bigquery_info"
        ]
        available_tools.extend(bigquery_tools)
        tool_categories["bigquery"] = bigquery_tools
    
    return {
        "name": "Unified MCP HTTP Server",
        "description": "Weather and BigQuery storm events server",
        "version": "2.0.0",
        "status": "running",
        "port": 8001,
        "available_tools": available_tools,
        "tool_categories": tool_categories,
        "tool_counts": {
            "total": len(available_tools),
            "weather": len(tool_categories.get("weather", [])),
            "bigquery": len(tool_categories.get("bigquery", []))
        },
        "services_available": {
            "weather_tools": weather_tools_available,
            "bigquery_tools": bigquery_tools_available,
            "bigquery_client": bigquery_client.is_available() if bigquery_tools_available else False
        }
    }


@app.post("/call_tool")
async def call_tool(request: ToolRequest):
    """Call a weather or BigQuery tool"""
    tool_name = request.tool
    args = request.arguments
    
    try:
        # Weather Tools
        if tool_name == "get_weather_by_city" and weather_tools_available:
            city = args.get("city")
            state = args.get("state")
            country_code = args.get("country_code", "us")
            result = mcp_weather_city(city, state, country_code)
            return {"success": True, "data": result}
        
        elif tool_name == "get_weather_by_zip" and weather_tools_available:
            zip_code = args.get("zip_code")
            country_code = args.get("country_code", "us")
            result = mcp_weather_zip(zip_code, country_code)
            return {"success": True, "data": result}
        
        elif tool_name == "get_alerts" and weather_tools_available:
            lat = args.get("lat")
            lon = args.get("lon")
            result = mcp_alerts(lat, lon)
            return {"success": True, "data": result}
        
        elif tool_name == "get_air_quality" and weather_tools_available:
            lat = args.get("lat")
            lon = args.get("lon")
            result = mcp_air_quality(lat, lon)
            return {"success": True, "data": result}
        
        elif tool_name == "get_news" and weather_tools_available:
            query = args.get("query")
            max_results = args.get("max_results", 5)
            result = mcp_news(query, max_results)
            return {"success": True, "data": result}
        
        # BigQuery Tools
        elif tool_name == "get_past_storm_events" and bigquery_tools_available:
            city = args.get("city")
            state = args.get("state")
            result = get_past_storm_events(city, state)
            return result  # BigQuery tools already include success/error handling
        
        elif tool_name == "get_storm_events_by_coordinates" and bigquery_tools_available:
            lat = args.get("lat")
            lon = args.get("lon")
            result = get_storm_events_by_coordinates(lat, lon)
            return result  # BigQuery tools already include success/error handling
        
        elif tool_name == "get_storm_events_by_zip" and bigquery_tools_available:
            zip_code = args.get("zip_code")
            country_code = args.get("country_code", "us")
            result = get_storm_events_by_zip(zip_code, country_code)
            return result  # BigQuery tools already include success/error handling
        
        elif tool_name == "get_bigquery_info" and bigquery_tools_available:
            result = get_bigquery_info()
            return {"success": True, "data": result}
        
        # Tool not found or service not available
        else:
            available_services = []
            if weather_tools_available:
                available_services.append("weather")
            if bigquery_tools_available:
                available_services.append("bigquery")
            
            error_msg = f"Tool '{tool_name}' not found or service not available. Available services: {available_services}"
            raise HTTPException(status_code=404, detail=error_msg)
    
    except HTTPException:
        raise
    except Exception as e:
        return {"success": False, "error": str(e), "tool": tool_name}


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {
        "status": "healthy", 
        "server": "Unified MCP HTTP Server",
        "weather_available": weather_tools_available,
        "bigquery_available": bigquery_tools_available
    }


def main():
    """Start the Unified MCP HTTP Server"""
    
    print("🚀 Starting Unified MCP HTTP Server")
    print("=" * 60)
    print(f"📡 Server URL: http://127.0.0.1:8001")
    print(f"🌤️ Weather Tools: {'✅ Available' if weather_tools_available else '❌ Not Available'}")
    print(f"📊 BigQuery Tools: {'✅ Available' if bigquery_tools_available else '❌ Not Available'}")
    if bigquery_tools_available:
        print(f"🗃️ BigQuery Client: {'✅ Connected' if bigquery_client.is_available() else '❌ Not Connected'}")
    print()
    print("📡 Available endpoints:")
    print("   • GET  /         - Server info with all tools")
    print("   • POST /call_tool - Call weather or BigQuery tools") 
    print("   • GET  /health   - Health check")
    print("=" * 60)
    
    # Run the FastAPI server
    uvicorn.run(app, host="127.0.0.1", port=8001)


if __name__ == "__main__":
    main()