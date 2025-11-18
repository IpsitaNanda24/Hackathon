"""MCP Client for Weather Server"""
import asyncio
import json
import httpx
from typing import Dict, Any


# Configuration
MCP_HTTP_SERVER_URL = "http://127.0.0.1:8001"


async def _call_mcp_tool_http(tool_name: str, arguments: dict) -> dict:
    """Call a tool on the MCP HTTP server"""
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.post(
                f"{MCP_HTTP_SERVER_URL}/call_tool",
                json={
                    "tool_name": tool_name,
                    "tool_params": arguments
                }
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return {
                    "error": f"HTTP {response.status_code}: {response.text}",
                    "mock": True
                }
                
        except Exception as e:
            print(f"MCP HTTP connection error: {e}")
            return {
                "error": f"Connection failed: {str(e)}",
                "mock": True
            }


async def _call_mcp_tool(tool_name: str, arguments: dict) -> dict:
    """Call a tool on the MCP server - Try HTTP first, fallback to direct API calls"""
    
    # Try HTTP server first
    try:
        result = await _call_mcp_tool_http(tool_name, arguments)
        if not result.get('error'):
            return result
        print(f"HTTP MCP failed: {result.get('error')}, trying direct API...")
    except Exception as e:
        print(f"HTTP MCP error: {e}, trying direct API...")
    
    # Try direct API calls as fallback
    try:
        from direct_weather_client import get_weather_client
        client = get_weather_client()
        
        if tool_name == "get_weather_by_city":
            result = await client.get_weather_by_city(
                arguments.get("city"),
                arguments.get("state"), 
                arguments.get("country_code", "us")
            )
            return result
        elif tool_name == "get_weather_by_zip":
            result = await client.get_weather_by_zip(
                arguments.get("zip_code"),
                arguments.get("country_code", "us")
            )
            return result
        elif tool_name == "get_air_quality":
            result = await client.get_air_quality(
                arguments.get("lat"),
                arguments.get("lon")
            )
            return result
        elif tool_name == "get_weather_alerts":
            result = await client.get_weather_alerts(
                arguments.get("lat"),
                arguments.get("lon")
            )
            return result
        else:
            return {"error": f"Unknown tool: {tool_name}", "mock": True}
            
    except Exception as e:
        print(f"Direct API error: {e}, trying stdio...")
    
    # Fallback to stdio client
    try:
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client
        
        server_params = StdioServerParameters(
            command="python",
            args=["-m", "mcp_server.server"]
        )
        
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                result = await session.call_tool(tool_name, arguments)
                
                # Parse result
                if result.content:
                    for content in result.content:
                        if hasattr(content, 'text'):
                            try:
                                return json.loads(content.text)
                            except json.JSONDecodeError:
                                return {"error": "Invalid JSON response"}
                
                return {"error": "No content in response"}
                
    except Exception as e:
        print(f"Stdio MCP error: {e}")
        return {
            "error": f"MCP server unavailable: {str(e)}",
            "mock": True
        }


def get_weather_by_zip(zip_code: str, country_code: str = "us") -> dict:
    """Get weather by ZIP code"""
    return asyncio.run(_call_mcp_tool("get_weather_by_zip", {
        "zip_code": zip_code,
        "country_code": country_code
    }))


def get_weather_by_city(city: str, state: str = None, country_code: str = "us") -> dict:
    """Get weather by city and state"""
    args = {"city": city, "country_code": country_code}
    if state:
        args["state"] = state
    return asyncio.run(_call_mcp_tool("get_weather_by_city", args))


def get_alerts(lat: float, lon: float) -> dict:
    """Get weather alerts for coordinates"""
    return asyncio.run(_call_mcp_tool("get_alerts", {
        "lat": lat,
        "lon": lon
    }))


def get_air_quality(lat: float, lon: float) -> dict:
    """Get air quality for coordinates"""
    return asyncio.run(_call_mcp_tool("get_air_quality", {
        "lat": lat,
        "lon": lon
    }))


def get_news(query: str, max_results: int = 5) -> dict:
    """Get news headlines"""
    return asyncio.run(_call_mcp_tool("get_news", {
        "query": query,
        "max_results": max_results
    }))


def get_server_info() -> dict:
    """Get server information"""
    return asyncio.run(_call_mcp_tool("get_server_info", {}))
