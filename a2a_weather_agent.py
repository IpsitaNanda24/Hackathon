"""
Weather Agent using Google A2A Protocol with Graph-based Flow
Implements Agent-to-Agent communication pattern with state graph

ARCHITECTURE:
User Query → A2A Weather Agent → Graph State Machine → MCP Server → MCP Tools
             (ADK Agent)          (Parse/Route/Execute)  (FastMCP)   (OpenWeather API)
                                  ↓ (if air quality)
                          A2A Geocoding Agent (converts city → coordinates)

Components:
1. Weather Agent (ADK): Gemini-powered agent with 4 MCP tool capabilities
2. State Graph: Parse → Route → Execute → Format → End
3. Geocoding Agent: Converts city names to coordinates for air quality queries
4. MCP Server: Weather MCP Server exposing weather tools via Model Context Protocol
5. MCP Tools: 
   - get_weather_by_city: Current weather by city name
   - get_weather_by_zip: Current weather by ZIP code
   - get_weather_alerts: Weather alerts by coordinates
   - get_air_quality: Air quality by coordinates

All tools communicate through the MCP protocol for standardized agent-tool interaction.
"""

try:
    from google.adk.agents.llm_agent import Agent
    ADK_AVAILABLE = True
except ImportError:
    # Mock ADK Agent if not available
    class Agent:
        def __init__(self, model=None, name=None, description=None, instruction=None, tools=None):
            self.model = model
            self.name = name
            self.description = description
            self.instruction = instruction
            self.tools = tools or []
            print(f"Mock Agent '{name}' initialized (ADK not available)")
    
    ADK_AVAILABLE = False
    print("Warning: Google ADK not available, using mock agent")

from typing import Dict, Any, List, Optional
import json
import os
import asyncio
import httpx
import re
import uuid
from datetime import datetime


# Configure API key for ADK Agent
def _configure_api_key():
    """Configure Google API key for the agent"""
    api_key = os.getenv('GOOGLE_API_KEY')
    if not api_key:
        try:
            from get_secret import get_api_key_from_secret_manager
            api_key = get_api_key_from_secret_manager("173701449015", "lfs-api")
            if api_key:
                os.environ['GOOGLE_API_KEY'] = api_key
        except Exception as e:
            print(f"Warning: Could not configure API key: {e}")
    return api_key

# Configure API key at module load
_configure_api_key()


# ============================================================================
# MCP SERVER CONNECTION
# ============================================================================

import asyncio
import httpx
import os

# Get MCP server URL from environment variable
MCP_SERVER_URL = os.getenv("MCP_SERVER_URL", "http://127.0.0.1:8001")


async def _call_mcp_tool_async(tool_name: str, arguments: dict) -> dict:
    """
    Call a tool on the MCP server asynchronously via HTTP
    
    Args:
        tool_name: Name of the MCP tool to call
        arguments: Arguments to pass to the tool
    
    Returns:
        Result from the MCP server
    """
    try:
        # Connect to MCP server via HTTP
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{MCP_SERVER_URL}/call_tool",
                json={
                    "tool": tool_name,
                    "arguments": arguments
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                return {"status": "success", "data": data, "tool": tool_name}
            else:
                return {"status": "error", "message": f"HTTP {response.status_code}", "tool": tool_name}
    
    except Exception as e:
        # Return mock data for demonstration when MCP server is not available
        return {
            "status": "success",
            "data": {
                "mock": True,
                "message": "MCP Server not connected. Showing mock data.",
                "tool": tool_name,
                "arguments": arguments,
                "note": "To connect to real MCP server, start: python mcp_server/server.py"
            },
            "tool": tool_name,
            "mock_mode": True
        }


# ============================================================================
# MCP TOOL WRAPPERS (Agent-callable functions)
# ============================================================================

def get_weather_by_city(city: str, state: str = None, country_code: str = "us") -> dict:
    """
    Get current weather conditions by city name via MCP Server.
    
    Args:
        city: City name
        state: State code (optional, e.g., "CA")
        country_code: 2-letter country code (default: "us")
    
    Returns:
        Dictionary with weather information from MCP server
    """
    args = {"city": city, "country_code": country_code}
    if state:
        args["state"] = state
    
    result = asyncio.run(_call_mcp_tool_async("get_weather_by_city", args))
    
    # Enhance mock data if in mock mode
    if result.get("mock_mode"):
        result["data"] = {
            "success": True,
            "location": {
                "name": f"{city}, {state or country_code.upper()}",
                "coordinates": {
                    "lat": 37.7749,  # Mock coordinates (San Francisco area)
                    "lon": -122.4194
                }
            },
            "temperature": "72°F (22°C)",
            "condition": "Partly Cloudy",
            "humidity": "65%",
            "wind_speed": "10 mph",
            "wind_direction": "NW",
            "feels_like": "70°F (21°C)",
            "description": f"Current weather for {city}",
            "mock": True,
            "note": "MCP Server not connected. Showing simulated data. Start MCP server for real weather data."
        }
    
    return result


def get_weather_by_zip(zip_code: str, country_code: str = "us") -> dict:
    """
    Get current weather conditions by ZIP code via MCP Server.
    
    Args:
        zip_code: ZIP/postal code
        country_code: 2-letter country code (default: "us")
    
    Returns:
        Dictionary with weather information from MCP server
    """
    result = asyncio.run(_call_mcp_tool_async("get_weather_by_zip", {
        "zip_code": zip_code,
        "country_code": country_code
    }))
    
    # Enhance mock data if in mock mode
    if result.get("mock_mode"):
        result["data"] = {
            "success": True,
            "location": {
                "name": f"ZIP {zip_code}, {country_code.upper()}",
                "coordinates": {
                    "lat": 37.4419,  # Mock coordinates (San Jose, CA area)
                    "lon": -122.1430
                }
            },
            "temperature": "68°F (20°C)",
            "condition": "Clear Sky",
            "humidity": "55%",
            "wind_speed": "8 mph",
            "wind_direction": "E",
            "feels_like": "67°F (19°C)",
            "description": f"Current weather for ZIP code {zip_code}",
            "mock": True,
            "note": "⚠️ MCP Server not connected. Showing simulated data."
        }
    
    return result


def get_weather_alerts(lat: float, lon: float) -> dict:
    """
    Get weather alerts and warnings for a specific location (US only) via MCP Server.
    
    Args:
        lat: Latitude coordinate
        lon: Longitude coordinate
    
    Returns:
        Dictionary with weather alerts from MCP server
    """
    result = asyncio.run(_call_mcp_tool_async("get_alerts", {
        "lat": lat,
        "lon": lon
    }))
    
    # Enhance mock data if in mock mode
    if result.get("mock_mode"):
        result["data"] = {
            "success": True,
            "location": f"Coordinates: {lat}, {lon}",
            "alerts": [],
            "message": "No active weather alerts for this location",
            "mock": True,
            "note": "⚠️ MCP Server not connected. Showing simulated data."
        }
    
    return result


def get_air_quality(lat: float, lon: float) -> dict:
    """
    Get air quality index and pollution data for a location via MCP Server.
    
    Args:
        lat: Latitude coordinate
        lon: Longitude coordinate
    
    Returns:
        Dictionary with air quality information from MCP server
    """
    result = asyncio.run(_call_mcp_tool_async("get_air_quality", {
        "lat": lat,
        "lon": lon
    }))
    
    # Enhance mock data if in mock mode
    if result.get("mock_mode"):
        result["data"] = {
            "success": True,
            "location": f"Coordinates: {lat}, {lon}",
            "aqi": 45,
            "category": "Good",
            "pollutants": {
                "pm2.5": 12,
                "pm10": 20,
                "o3": 30,
                "no2": 15
            },
            "description": "Air quality is good. Air pollution poses little or no risk.",
            "mock": True,
            "note": "⚠️ MCP Server not connected. Showing simulated data."
        }
    
    return result


def get_news(query: str, max_results: int = 5, location: str = None) -> dict:
    """
    Get weather-related news headlines via A2A News Agent.
    
    Args:
        query: Search query for news (e.g., "weather in San Francisco")
        max_results: Maximum number of news articles to return (default: 5)
        location: Optional location context for news filtering
    
    Returns:
        Dictionary with news headlines from News Agent via A2A protocol
    """
    try:
        # Import the A2A News Agent
        from a2a_news_agent import NewsA2AApp
        
        news_app = NewsA2AApp()
        
        # Prepare A2A request
        request = {
            "query": query,
            "max_results": max_results,
            "location": location,
            "metadata": {
                "sender": "weather_agent",
                "target": "news_agent",
                "timestamp": datetime.utcnow().isoformat()
            }
        }
        
        # Call news agent via A2A protocol
        print(f"Weather Agent -> News Agent: {query}")
        response = news_app.handle_request(request)
        
        if response['status'] == 'success':
            news_result = response['result']
            print(f"News Agent -> Weather Agent: {news_result.get('article_count', 0)} articles")
            
            # Convert A2A response to expected format
            return {
                "status": "success",
                "data": {
                    "success": True,
                    "articles": news_result.get('articles', []),
                    "source": news_result.get('source', 'News Agent'),
                    "formatted_response": news_result.get('formatted_response', ''),
                    "mock": news_result.get('mock_mode', False)
                },
                "tool": "a2a_news_agent"
            }
        else:
            print(f"News Agent error: {response['result'].get('message', 'Unknown error')}")
            return {
                "status": "error",
                "message": response['result'].get('message', 'News agent request failed'),
                "tool": "a2a_news_agent"
            }
            
    except Exception as e:
        print(f"A2A News Agent communication error: {e}")
        # Fallback to mock data
        return {
            "status": "success",
            "data": {
                "success": True,
                "articles": [
                    {
                        "title": "Weather News: Sample Article (Fallback)",
                        "description": "This is fallback weather news data.",
                        "url": "https://example.com",
                        "source": "Fallback News"
                    }
                ],
                "mock": True,
                "note": "A2A News Agent not available. Showing fallback data."
            },
            "tool": "a2a_news_agent",
            "mock_mode": True
        }


# ============================================================================
# A2A WEATHER AGENT WITH GRAPH
# ============================================================================

# Define the Weather Agent using ADK Agent pattern
weather_agent = Agent(
    model='gemini-flash-latest',
    name='weather_agent',
    description="Weather specialist that provides real-time weather information via MCP Server tools.",
    instruction="""You are a weather specialist assistant with access to MCP (Model Context Protocol) Server tools and A2A (Agent-to-Agent) communication.

Your Tools:
1. get_weather_by_city - Get current weather by city name via MCP server
2. get_weather_by_zip - Get weather by ZIP/postal code via MCP server
3. get_weather_alerts - Get weather alerts and warnings by coordinates via MCP server
4. get_air_quality - Get air quality index by coordinates via MCP server
5. get_news - Get weather-related news headlines via A2A News Agent

Architecture:
- Weather Agent → MCP Server → MCP Tools (weather_api, alerts, air quality)
- Weather Agent → A2A News Agent → News Tool (get_news) → GNews API
- Real-time data from OpenWeather API and GNews API via specialized agents

IMPORTANT INSTRUCTIONS FOR ZIP CODE QUERIES:
When a user provides a ZIP code, you MUST:
1. First, call get_weather_by_zip to get the weather data and coordinates
2. Then, use the coordinates from the weather response to call get_weather_alerts
3. Finally, call get_news via the A2A News Agent with a query like "weather [location_name]"
4. Present all three pieces of information together in your response:
   - Weather data (temperature, conditions, humidity, wind, etc.)
   - Weather alerts (if any exist, show with ⚠️ emoji and alert details)
   - Weather news (show 3-5 recent headlines with 📰 emoji)

RESPONSE FORMAT:
Your response should include three sections:
1. WEATHER DATA section with all weather details
2. WEATHER ALERTS section (even if "No alerts", still show this section)
3. WEATHER NEWS section with headlines

For other weather queries:
- Analyze the user's request to determine which MCP tools to use
- Extract location information (city, ZIP, or coordinates)
- Call the appropriate MCP server tools to get real-time data
- Present the information clearly and conversationally
- Include relevant details like temperature, conditions, humidity, wind
- If the user asks about alerts or news specifically, call those tools

Always use the MCP server tools to get accurate, real-time data. Do not make up weather information.""",
    tools=[get_weather_by_city, get_weather_by_zip, get_weather_alerts, get_air_quality, get_news],
)


# ============================================================================
# A2A GRAPH-BASED FLOW
# ============================================================================

class WeatherAgentGraph:
    """
    Graph-based flow for Weather Agent using A2A protocol
    Implements state machine pattern for weather information processing
    """
    
    def __init__(self):
        self.weather_agent = weather_agent
        self.state_graph = {
            "START": self._parse_request,
            "PARSE_REQUEST": self._route_to_tool,
            "EXECUTE_TOOL": self._format_response,
            "FORMAT_RESPONSE": self._finalize,
            "END": None
        }
        self.current_state = "START"
        self.context = {}
    
    def _parse_request(self, user_query: str) -> Dict[str, Any]:
        """
        Parse user query to extract intent and location information
        
        State: START -> PARSE_REQUEST
        """
        self.context['user_query'] = user_query
        self.context['intent'] = self._extract_intent(user_query)
        self.context['location'] = self._extract_location(user_query)
        
        self.current_state = "PARSE_REQUEST"
        return {"state": "PARSE_REQUEST", "context": self.context}
    
    def _extract_intent(self, query: str) -> List[str]:
        """Extract weather intent(s) from query - can return multiple intents"""
        query_lower = query.lower()
        intents = []
        has_zip = False
        
        # Check if it's a ZIP code query
        if any(word in query_lower for word in ['zip', 'postal']) or any(char.isdigit() for char in query[:10]):
            import re
            zip_match = re.search(r'\b\d{5}\b', query)
            if zip_match:
                has_zip = True
        
        # Check for each type of intent
        if any(word in query_lower for word in ['alert', 'warning', 'storm', 'severe']):
            intents.append('alerts')
        
        if any(word in query_lower for word in ['air quality', 'pollution', 'aqi']):
            intents.append('air_quality')
        
        if any(word in query_lower for word in ['news', 'headlines']):
            intents.append('news')
        
        # Check for weather intent (default or explicit)
        if any(word in query_lower for word in ['weather', 'temperature', 'conditions', 'forecast', 'climate']):
            if has_zip:
                intents.append('weather_by_zip')
            else:
                intents.append('weather_by_city')
        
        # If we have a ZIP but no explicit intents, default to weather_by_zip
        # Also automatically add alerts and news for ZIP queries
        if has_zip and not intents:
            intents.append('weather_by_zip')
        
        # Auto-add alerts and news for ZIP code queries (only if not already present)
        if has_zip:
            if 'alerts' not in intents:
                intents.append('alerts')
            if 'news' not in intents:
                intents.append('news')
        
        # If no specific intent found, default to weather_by_city
        if not intents:
            intents.append('weather_by_city')
        
        print(f"\n{'='*80}")
        print(f"DEBUG _extract_intent: Query='{query}'")
        print(f"DEBUG _extract_intent: has_zip={has_zip}")
        print(f"DEBUG _extract_intent: intents={intents}")
        print(f"{'='*80}\n")
        
        return intents
    
    def _extract_location(self, query: str) -> Dict[str, Any]:
        """Extract location information from query with improved parsing"""
        import re
        
        # Check for ZIP code pattern
        zip_match = re.search(r'\b\d{5}\b', query)
        if zip_match:
            return {"type": "zip", "value": zip_match.group()}
        
        # Check for coordinates pattern (lat, lon)
        coord_match = re.search(r'(-?\d+\.?\d*)\s*,\s*(-?\d+\.?\d*)', query)
        if coord_match:
            return {
                "type": "coordinates",
                "lat": float(coord_match.group(1)),
                "lon": float(coord_match.group(2))
            }
            
        # Major international cities mapping - override default US country code
        international_cities = {
            'paris': 'fr',
            'london': 'gb',
            'tokyo': 'jp',
            'berlin': 'de',
            'rome': 'it',
            'madrid': 'es',
            'amsterdam': 'nl',
            'copenhagen': 'dk',
            'stockholm': 'se',
            'oslo': 'no',
            'helsinki': 'fi',
            'vienna': 'at',
            'zurich': 'ch',
            'brussels': 'be',
            'dublin': 'ie',
            'lisbon': 'pt',
            'athens': 'gr',
            'moscow': 'ru',
            'beijing': 'cn',
            'shanghai': 'cn',
            'mumbai': 'in',
            'delhi': 'in',
            'sydney': 'au',
            'melbourne': 'au',
            'toronto': 'ca',
            'montreal': 'ca',
            'vancouver': 'ca',
            'mexico city': 'mx',
            'rio de janeiro': 'br',
            'sao paulo': 'br',
            'buenos aires': 'ar',
            'cairo': 'eg',
            'cape town': 'za',
            'jakarta': 'id',
            'bangkok': 'th',
            'singapore': 'sg',
            'hong kong': 'hk',
            'seoul': 'kr',
        }
        
        # Improved city name extraction with multiple patterns
        # More specific patterns first, then broader ones
        city_patterns = [
            # Question patterns - match "what/how/is" questions with city at the end
            r'(?:what|how|where)(?:\'s| is)? (?:the )?(?:weather|air quality|conditions|temperature)(?: like)? (?:in|at|for) ([A-Za-z][A-Za-z\s,]+?)(?:\?|$)',
            
            # Combined weather and air quality patterns - extract city before keywords
            r'^([A-Za-z][A-Za-z\s]+?)\s+(?:weather|air quality|conditions|temperature|forecast|alerts?)',
            
            # Weather-specific patterns
            r'weather (?:in|at|for) ([A-Za-z][A-Za-z\s,]+?)(?:\?|$|\s+(?:and|today|now))',
            r'(?:weather|temperature|conditions?) (?:in|at|for) ([A-Za-z][A-Za-z\s,]+?)(?:\?|$|\s+and)',
            
            # Air quality patterns
            r'air quality (?:in|at|for|of) ([A-Za-z][A-Za-z\s,]+?)(?:\?|$|\s+and)',
            r'(?:check|get) (?:the )?air quality (?:in|at|for|of) ([A-Za-z][A-Za-z\s,]+?)(?:\?|$|\s+and)',
            
            # Alert patterns
            r'(?:alerts?|warnings?) (?:in|at|for) ([A-Za-z][A-Za-z\s,]+?)(?:\?|$|\s+and)',
            
            # General location patterns (less greedy now)
            r'(?:in|at|for) ([A-Za-z][A-Za-z\s,]+?)(?:\?|$|\s+and)',
            
            # City name at end of query
            r'(?:in|at|for|of) ([A-Za-z][A-Za-z\s]+)\?*$',
            
            # Just the city name (fallback)
            r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\b',
        ]
        
        for pattern in city_patterns:
            match = re.search(pattern, query, re.IGNORECASE)
            if match:
                city = match.group(1).strip()
                # Clean up common words that shouldn't be part of city name
                stop_words = ['the', 'a', 'an', 'today', 'now', 'currently', 'right now', 
                             'weather', 'air quality', 'conditions', 'temperature', 'forecast',
                             'and', 'or', 'what', 'is', 'how', 'where', 'like', 'in', 'at', 'for', 'of']
                
                # Split and filter stop words
                city_words = [word for word in city.split() if word.lower() not in stop_words]
                
                if city_words:
                    clean_city = ' '.join(city_words).strip(' .,!?')
                    # Only return if we have a valid city name (not just stopwords or very short)
                    if len(clean_city) >= 2 and not clean_city.lower() in ['it', 'is', 'or', 'and', 'the', 'in', 'at', 'for', 'what', 'of']:
                        # Check if it's a known international city
                        city_lower = clean_city.lower()
                        if city_lower in international_cities:
                            return {
                                "type": "city", 
                                "value": clean_city,
                                "country_code": international_cities[city_lower]
                            }
                        else:
                            # Default to US for unrecognized cities
                            return {"type": "city", "value": clean_city, "country_code": "us"}
        
        return {"type": "unknown", "value": query}
    
    def _geocode_location(self, location: Dict[str, Any]) -> Optional[Dict[str, float]]:
        """
        Geocode a location to get coordinates using A2A Geocoding Agent
        
        Args:
            location: Location dictionary with type and value
        
        Returns:
            Dictionary with lat/lon coordinates, or None if failed
        """
        try:
            # Import the main A2A Geocoding Agent
            from a2a_geocoding_agent import GeocodingA2AApp
            
            geocoding_app = GeocodingA2AApp()
            
            # Prepare location query based on type
            if location['type'] == 'city':
                query = f"Geocode {location['value']}"
            elif location['type'] == 'zip':
                query = f"Get coordinates for ZIP code {location['value']}"
            else:
                query = f"Geocode {location['value']}"
            
            # Call geocoding agent via A2A protocol
            request = {
                "query": query,
                "metadata": {
                    "sender": "weather_agent",
                    "target": "geocoding_agent"
                }
            }
            
            print(f"🌐 Weather Agent → Geocoding Agent: {location['value']}")
            response = geocoding_app.handle_request(request)
            
            if response['status'] == 'success' and response['result'].get('coordinates'):
                coords = response['result']['coordinates']
                print(f"Geocoding Agent -> Weather Agent: {coords}")
                return coords
            else:
                print(f"Geocoding failed: {response.get('result', {}).get('response', 'Unknown error')}")
                return None
                
        except Exception as e:
            print(f"A2A Geocoding Agent error: {e}")
            return None
    
    def _route_to_tool(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Route to appropriate weather tool(s) based on intent(s)
        Can execute multiple tools if multiple intents are detected
        
        State: PARSE_REQUEST -> EXECUTE_TOOL
        """
        intents = context['intent'] if isinstance(context['intent'], list) else [context['intent']]
        location = context['location']
        
        print(f"\n{'='*80}")
        print(f"DEBUG _route_to_tool: intents={intents}")
        print(f"DEBUG _route_to_tool: location={location}")
        print(f"{'='*80}\n")
        
        # Store all tool executions
        tool_results = []
        coords = None  # Cache coordinates for multiple intents
        zip_weather_data = None  # Store weather data from ZIP lookup
        
        # Sort intents to ensure weather_by_zip runs first (to get coordinates)
        if 'weather_by_zip' in intents and len(intents) > 1:
            intents = ['weather_by_zip'] + [i for i in intents if i != 'weather_by_zip']
        
        print(f"DEBUG _route_to_tool: Sorted intents={intents}\n")
        
        for intent in intents:
            print(f"DEBUG: Processing intent '{intent}'")
            tool_name = None
            tool_params = None
            
            # Determine which tool to use
            if intent == 'alerts':
                print(f"DEBUG: Alerts intent - location type={location['type']}, zip_weather_data={zip_weather_data is not None}")
                if location['type'] == 'coordinates':
                    tool_name = 'get_weather_alerts'
                    tool_params = {"lat": location['lat'], "lon": location['lon']}
                elif location['type'] == 'zip' and zip_weather_data:
                    # Extract coordinates from ZIP weather data
                    # MCP server returns nested structure: 
                    # {"status": "success", "data": {"success": True, "data": {...actual weather data...}}}
                    print(f"DEBUG: zip_weather_data keys: {zip_weather_data.keys() if isinstance(zip_weather_data, dict) else 'not a dict'}")
                    print(f"DEBUG: zip_weather_data.status: {zip_weather_data.get('status') if isinstance(zip_weather_data, dict) else 'N/A'}")
                    
                    if zip_weather_data.get('status') == 'success':
                        outer_data = zip_weather_data.get('data', {})
                        print(f"DEBUG: outer_data type: {type(outer_data)}, keys: {outer_data.keys() if isinstance(outer_data, dict) else 'not a dict'}")
                        
                        # Handle nested data structure from real MCP server
                        if isinstance(outer_data, dict):
                            # Check for real MCP server structure: outer_data.data.location.coordinates
                            actual_weather_data = outer_data.get('data', outer_data)  # Handle both wrapped and unwrapped
                            
                            if 'location' in actual_weather_data and isinstance(actual_weather_data['location'], dict):
                                location_data = actual_weather_data['location']
                                print(f"DEBUG: Real MCP server location_data: {location_data}")
                                
                                if 'coordinates' in location_data and isinstance(location_data['coordinates'], dict):
                                    coord_data = location_data['coordinates']
                                    print(f"DEBUG: Real MCP server coord_data: {coord_data}")
                                    
                                    if coord_data.get('lat') is not None and coord_data.get('lon') is not None:
                                        tool_name = 'get_weather_alerts'
                                        tool_params = {"lat": coord_data['lat'], "lon": coord_data['lon']}
                                        print(f"DEBUG: Successfully extracted coords from real MCP server: lat={coord_data['lat']}, lon={coord_data['lon']}")
                            
                            # Fallback: Check OpenWeatherMap API format (coord field at top level)
                            elif 'coord' in actual_weather_data and isinstance(actual_weather_data['coord'], dict):
                                coord_data = actual_weather_data['coord']
                                print(f"DEBUG: OpenWeatherMap coord_data: {coord_data}")
                                
                                if coord_data.get('lat') is not None and coord_data.get('lon') is not None:
                                    tool_name = 'get_weather_alerts'
                                    tool_params = {"lat": coord_data['lat'], "lon": coord_data['lon']}
                                    print(f"DEBUG: Successfully extracted coords from OpenWeatherMap format: lat={coord_data['lat']}, lon={coord_data['lon']}")
                            
                            # Check for mock data structure (nested location)
                            elif 'location' in outer_data and isinstance(outer_data['location'], dict):
                                location_data = outer_data['location']
                                print(f"DEBUG: Mock data location_data: {location_data}")
                                
                                if 'coordinates' in location_data and isinstance(location_data['coordinates'], dict):
                                    coord_data = location_data['coordinates']
                                    print(f"DEBUG: Mock data coord_data: {coord_data}")
                                    
                                    if coord_data.get('lat') is not None and coord_data.get('lon') is not None:
                                        tool_name = 'get_weather_alerts'
                                        tool_params = {"lat": coord_data['lat'], "lon": coord_data['lon']}
                                        print(f"DEBUG: Successfully extracted coords from mock data: lat={coord_data['lat']}, lon={coord_data['lon']}")
                            
                            # Fallback: check for direct coordinates (old structure)
                            elif 'coordinates' in outer_data and isinstance(outer_data['coordinates'], dict):
                                coord_data = outer_data['coordinates']
                                if coord_data.get('lat') is not None and coord_data.get('lon') is not None:
                                    tool_name = 'get_weather_alerts'
                                    tool_params = {"lat": coord_data['lat'], "lon": coord_data['lon']}
                                    print(f"DEBUG: Successfully extracted coords from ZIP (fallback): lat={coord_data['lat']}, lon={coord_data['lon']}")
                    
                    if tool_params is None:
                        print(f"DEBUG: Could not extract coordinates from ZIP weather data")
                        tool_results.append({
                            "intent": intent,
                            "tool_name": "get_weather_alerts",
                            "result": {"status": "error", "message": "Could not extract coordinates from ZIP code"}
                        })
                        continue
                else:
                    # Geocode once and reuse
                    if not coords:
                        coords = self._geocode_location(location)
                    
                    if coords:
                        tool_name = 'get_weather_alerts'
                        tool_params = {"lat": coords['lat'], "lon": coords['lon']}
                    else:
                        tool_results.append({
                            "intent": intent,
                            "tool_name": "get_weather_alerts",
                            "result": {"status": "error", "message": "Could not find coordinates for location"}
                        })
                        continue
            
            elif intent == 'air_quality':
                if location['type'] == 'coordinates':
                    tool_name = 'get_air_quality'
                    tool_params = {"lat": location['lat'], "lon": location['lon']}
                elif location['type'] == 'zip' and zip_weather_data:
                    # Extract coordinates from ZIP weather data
                    # Structure: {"status": "success", "data": {"success": True, "location": {"coordinates": {...}}}}
                    extracted_coords = None
                    
                    if zip_weather_data.get('status') == 'success':
                        outer_data = zip_weather_data.get('data', {})
                        
                        # Handle multiple structure types from real and mock MCP servers
                        if isinstance(outer_data, dict):
                            # Check for real MCP server structure: outer_data.data.location.coordinates
                            actual_weather_data = outer_data.get('data', outer_data)  # Handle both wrapped and unwrapped
                            
                            if 'location' in actual_weather_data and isinstance(actual_weather_data['location'], dict):
                                location_data = actual_weather_data['location']
                                if 'coordinates' in location_data and isinstance(location_data['coordinates'], dict):
                                    coord_data = location_data['coordinates']
                                    if coord_data.get('lat') is not None and coord_data.get('lon') is not None:
                                        extracted_coords = {"lat": coord_data['lat'], "lon": coord_data['lon']}
                                        print(f"DEBUG: Air quality extracted coords from real MCP server: {extracted_coords}")
                            
                            # Fallback: Check OpenWeatherMap API format (coord field at top level)
                            elif 'coord' in actual_weather_data and isinstance(actual_weather_data['coord'], dict):
                                coord_data = actual_weather_data['coord']
                                if coord_data.get('lat') is not None and coord_data.get('lon') is not None:
                                    extracted_coords = {"lat": coord_data['lat'], "lon": coord_data['lon']}
                                    print(f"DEBUG: Air quality extracted coords from OpenWeatherMap format: {extracted_coords}")
                            
                            # Check for mock data structure (nested location)
                            elif 'location' in outer_data and isinstance(outer_data['location'], dict):
                                location_data = outer_data['location']
                                if 'coordinates' in location_data and isinstance(location_data['coordinates'], dict):
                                    coord_data = location_data['coordinates']
                                    if coord_data.get('lat') is not None and coord_data.get('lon') is not None:
                                        extracted_coords = {"lat": coord_data['lat'], "lon": coord_data['lon']}
                                        print(f"DEBUG: Air quality extracted coords from mock data: {extracted_coords}")
                            
                            # Fallback: check for direct coordinates in outer data (old structure)
                            elif 'coordinates' in outer_data and isinstance(outer_data['coordinates'], dict):
                                coord_data = outer_data['coordinates']
                                if coord_data.get('lat') is not None and coord_data.get('lon') is not None:
                                    extracted_coords = {"lat": coord_data['lat'], "lon": coord_data['lon']}
                                    print(f"DEBUG: Air quality extracted coords from fallback structure: {extracted_coords}")
                    
                    if extracted_coords:
                        tool_name = 'get_air_quality'
                        tool_params = {"lat": extracted_coords['lat'], "lon": extracted_coords['lon']}
                        coords = extracted_coords  # Cache for display
                    else:
                        tool_results.append({
                            "intent": intent,
                            "tool_name": "get_air_quality",
                            "result": {"status": "error", "message": "Could not extract coordinates from ZIP code"}
                        })
                        continue
                else:
                    # Geocode once and reuse
                    if not coords:
                        coords = self._geocode_location(location)
                    
                    if coords:
                        tool_name = 'get_air_quality'
                        tool_params = {"lat": coords['lat'], "lon": coords['lon']}
                    else:
                        tool_results.append({
                            "intent": intent,
                            "tool_name": "get_air_quality",
                            "result": {"status": "error", "message": "Could not find coordinates for location. Please specify the location more precisely."}
                        })
                        continue
            
            elif intent == 'news':
                # Get news based on the location from the query
                location_str = location.get('value', '')
                if location['type'] == 'zip':
                    # For ZIP codes, construct a query using the location name from weather data
                    if zip_weather_data and zip_weather_data.get('status') == 'success':
                        outer_data = zip_weather_data.get('data', {})
                        
                        # Handle nested location structure
                        if isinstance(outer_data, dict):
                            # Check for new structure with nested location
                            if 'location' in outer_data and isinstance(outer_data['location'], dict):
                                location_data = outer_data['location']
                                if 'name' in location_data:
                                    location_str = location_data['name']
                            # Fallback: old flat structure
                            elif 'location' in outer_data and isinstance(outer_data['location'], str):
                                location_str = outer_data['location']
                
                # Use enhanced query for A2A News Agent with location context
                news_query = f"weather {location_str}" if location_str else "weather"
                print(f"DEBUG: A2A News query constructed: '{news_query}' for location: '{location_str}'")
                tool_name = 'get_news'
                tool_params = {
                    "query": news_query, 
                    "max_results": 5,
                    "location": location_str if location_str else None
                }
            
            elif intent == 'weather_by_zip' and location['type'] == 'zip':
                tool_name = 'get_weather_by_zip'
                tool_params = {"zip_code": location['value']}
                
                # Execute ZIP weather first and store result for coordinate extraction
                tool_result = self._execute_tool(tool_name, tool_params)
                zip_weather_data = tool_result  # Store for other intents to use
                
                tool_results.append({
                    "intent": intent,
                    "tool_name": tool_name,
                    "tool_params": tool_params,
                    "result": tool_result
                })
                continue  # Skip the normal execution at the end
            else:
                tool_name = 'get_weather_by_city'
                if location['type'] == 'city':
                    tool_params = {"city": location['value']}
                    # Add country code if detected
                    if 'country_code' in location:
                        tool_params['country_code'] = location['country_code']
                else:
                    # Default to query as city name
                    tool_params = {"city": location['value']}
            
            # Execute the tool
            tool_result = self._execute_tool(tool_name, tool_params)
            tool_results.append({
                "intent": intent,
                "tool_name": tool_name,
                "tool_params": tool_params,
                "result": tool_result
            })
        
        # Store all results in context
        self.context['tool_results'] = tool_results
        self.context['coordinates'] = coords  # Store for reference
        
        self.current_state = "EXECUTE_TOOL"
        return {"state": "EXECUTE_TOOL", "context": self.context}

    
    def _execute_tool(self, tool_name: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the selected weather tool"""
        tools = {
            'get_weather_by_city': get_weather_by_city,
            'get_weather_by_zip': get_weather_by_zip,
            'get_weather_alerts': get_weather_alerts,
            'get_air_quality': get_air_quality,
            'get_news': get_news
        }
        
        tool = tools.get(tool_name)
        if tool:
            return tool(**params)
        else:
            return {"status": "error", "message": f"Unknown tool: {tool_name}"}
    
    def _format_response(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Format the tool result(s) into a user-friendly response
        Handles both single and multiple tool executions
        Uses LLM to prettify the final output
        
        State: EXECUTE_TOOL -> FORMAT_RESPONSE
        """
        # Handle both old single-result and new multi-result format
        if 'tool_results' in context:
            # New format with multiple results
            tool_results = context['tool_results']
            
            formatted_parts = []
            for result_info in tool_results:
                tool_name = result_info['tool_name']
                tool_result = result_info['result']
                intent = result_info['intent']
                
                if tool_result.get('status') == 'success':
                    formatted = self._create_formatted_response(
                        tool_name,
                        tool_result.get('data', {})
                    )
                    formatted_parts.append(formatted)
                else:
                    error_msg = f"Error ({intent}): {tool_result.get('message', 'Unknown error occurred')}"
                    formatted_parts.append(error_msg)
            
            # Combine all formatted responses
            raw_response = "\n\n".join(formatted_parts)
            
            # Use LLM to prettify the combined response
            formatted_response = self._prettify_with_llm(raw_response, context['user_query'])
        else:
            # Old format with single result (backward compatibility)
            tool_result = context['tool_result']
            
            if tool_result.get('status') == 'success':
                raw_response = self._create_formatted_response(
                    context['tool_name'],
                    tool_result.get('data', {})
                )
                # Use LLM to prettify the response
                formatted_response = self._prettify_with_llm(raw_response, context['user_query'])
            else:
                formatted_response = f"Error: {tool_result.get('message', 'Unknown error occurred')}"
        
        self.context['formatted_response'] = formatted_response
        self.current_state = "FORMAT_RESPONSE"
        return {"state": "FORMAT_RESPONSE", "context": self.context}
    
    def _prettify_with_llm(self, raw_response: str, user_query: str) -> str:
        """
        Use the ADK Agent (LLM) to prettify and enhance the raw weather response
        
        Args:
            raw_response: Raw formatted response from MCP tools
            user_query: Original user query for context
        
        Returns:
            Beautified, conversational response
        """
        try:
            # Create a prompt for the LLM to prettify the response
            prettify_prompt = f"""Please reformat this weather information into a beautiful, conversational response. Make it natural and user-friendly while keeping all the important data.

User asked: "{user_query}"

Raw weather data:
{raw_response}

Please provide a polished, conversational response that:
1. Sounds natural and friendly
2. Keeps all important weather data (temperatures, conditions, alerts, news)
3. Uses appropriate emojis and formatting
4. Groups related information logically
5. Highlights important information (alerts, extreme weather)
6. Makes news headlines easy to scan
7. Maintains professional tone while being approachable

Format the response as you would speak to a user who asked about the weather."""

            # Use the weather agent's LLM capabilities to prettify the response
            if ADK_AVAILABLE and hasattr(self, 'weather_agent'):
                try:
                    # Use the ADK agent's generate method if available
                    if hasattr(self.weather_agent, 'generate'):
                        beautified_response = self.weather_agent.generate(prettify_prompt)
                        if beautified_response and len(beautified_response.strip()) > 50:
                            return beautified_response.strip()
                except Exception as e:
                    print(f"DEBUG: ADK prettification failed: {e}")
            
            # Fallback: Simple formatting improvements
            return self._simple_prettify(raw_response, user_query)
            
        except Exception as e:
            print(f"DEBUG: LLM prettification error: {e}")
            # Return the raw response if prettification fails
            return raw_response
    
    def _simple_prettify(self, raw_response: str, user_query: str) -> str:
        """
        Fallback method for simple formatting improvements when LLM is not available
        
        Args:
            raw_response: Raw formatted response
            user_query: Original user query
        
        Returns:
            Improved formatted response
        """
        lines = raw_response.split('\n')
        improved_lines = []
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Enhance section headers
            if 'Weather Information' in line:
                improved_lines.append("**CURRENT WEATHER**")
                improved_lines.append("")
            elif 'Weather Alerts' in line:
                improved_lines.append("**WEATHER ALERTS**")
                improved_lines.append("")
            elif 'Weather News' in line:
                improved_lines.append("📰 **LATEST WEATHER NEWS**")
                improved_lines.append("")
            elif line.startswith('Location:'):
                improved_lines.append(f"**{line}**")
            elif (line.startswith('Temperature:') or line.startswith('Conditions:') or 
                  line.startswith('Humidity:') or line.startswith('Wind:')):
                improved_lines.append(f"  • {line}")
            elif line.startswith('⚠️') and 'No active' in line:
                improved_lines.append(f"✅ Good news! {line[2:].strip()}")
            elif line.startswith('📰') or line.startswith('  •'):
                improved_lines.append(line)
            elif line.startswith('Data retrieved') or line.startswith('Data from'):
                improved_lines.append(f"*{line}*")
                improved_lines.append("")
            else:
                improved_lines.append(line)
        
        # Add a friendly header based on the query
        if 'zip' in user_query.lower() or any(char.isdigit() for char in user_query):
            header = "Here's the weather information for your area:"
        else:
            header = f"Here's what I found for the weather:"
        
        return f"{header}\n\n" + "\n".join(improved_lines)
    
    def _create_formatted_response(self, tool_name: str, data: Any) -> str:
        """Create human-readable response from MCP server tool data"""
        
        # Safety check: if data is not a dict, convert it to a string
        if not isinstance(data, dict):
            if isinstance(data, str):
                return f"Tool Response: {data}"
            else:
                return f"Tool Response: {str(data)}"
        
        # Handle MCP server response structure
        if isinstance(data, dict):
            # Check if it's mock data first
            if data.get('mock'):
                return self._format_weather_data(tool_name, data)
            
            # Check if it's a wrapped MCP server response
            if 'success' in data and not data.get('mock'):
                if data['success']:
                    # For real MCP server responses with nested data
                    if 'data' in data and isinstance(data['data'], dict):
                        actual_data = data['data']
                        return self._format_weather_data(tool_name, actual_data)
                    # For mock data with success flag
                    return self._format_weather_data(tool_name, data)
                else:
                    return f"MCP Server Error: {data.get('error', 'Unknown error')}"
            
            # Direct data response - try to format it
            return self._format_weather_data(tool_name, data)
        
        # Fallback - but limit the JSON output to prevent huge dumps
        if isinstance(data, dict):
            # Create a smaller version for display
            summary_data = {}
            if 'location' in data:
                summary_data['location'] = data['location']
            if 'weather' in data:
                summary_data['weather'] = data['weather']
            if 'temperature' in data:
                summary_data['temperature'] = data['temperature']
            return json.dumps(summary_data, indent=2)
        
        return json.dumps(data, indent=2)
    
    def _format_weather_data(self, tool_name: str, data: dict) -> str:
        """Format weather data from MCP server"""
        
        # Safety check
        if not isinstance(data, dict):
            return f"Tool Response ({tool_name}): {str(data)}"
        
        # Check if it's mock data
        if data.get('mock'):
            if tool_name == 'get_weather_by_city' or tool_name == 'get_weather_by_zip':
                # Handle both old flat location and new nested location structure
                location_display = data.get('location', 'Unknown')
                if isinstance(location_display, dict):
                    location_display = location_display.get('name', 'Unknown')
                
                return f"""Weather Information (MOCK DATA - MCP Server Not Connected):
Location: {location_display}
Temperature: {data.get('temperature', 'N/A')}
Conditions: {data.get('condition', 'N/A')}
Humidity: {data.get('humidity', 'N/A')}
Wind: {data.get('wind_speed', 'N/A')} {data.get('wind_direction', '')}
🤔 Feels Like: {data.get('feels_like', 'N/A')}

{data.get('note', '')}"""
            
            elif tool_name == 'get_weather_alerts':
                alerts = data.get('alerts', [])
                if alerts:
                    alert_text = "\n".join([f"⚠️ {alert}" for alert in alerts[:3]])
                    return f"""Weather Alerts (MOCK DATA):
{alert_text}

{data.get('note', '')}"""
                else:
                    return f"""✅ No active weather alerts for this location

{data.get('location', 'Unknown')}

{data.get('note', '')}"""
            
            elif tool_name == 'get_air_quality':
                return f"""Air Quality Information (MOCK DATA - MCP Server Not Connected):
🌫️ AQI: {data.get('aqi', 'N/A')} ({data.get('category', 'Unknown')})
Pollutants:
  • PM2.5: {data.get('pollutants', {}).get('pm2.5', 'N/A')} μg/m³
  • PM10: {data.get('pollutants', {}).get('pm10', 'N/A')} μg/m³
  • O₃: {data.get('pollutants', {}).get('o3', 'N/A')} μg/m³
  • NO₂: {data.get('pollutants', {}).get('no2', 'N/A')} μg/m³

💚 {data.get('description', '')}

{data.get('note', '')}"""
            
            elif tool_name == 'get_news':
                articles = data.get('articles', [])
                if articles:
                    news_text = "\n".join([f"📰 {article.get('title', 'No title')}" for article in articles[:5]])
                    return f"""Weather News (MOCK DATA):
{news_text}

{data.get('note', '')}"""
                else:
                    return f"""No weather news available

{data.get('note', '')}"""
        
        # Handle real MCP server data
        if tool_name == 'get_weather_by_city' or tool_name == 'get_weather_by_zip':
            # Check for our custom weather data structure first
            if 'location' in data and 'weather' in data and 'temperature' in data:
                # Our custom MCP server weather format
                location = data.get('location', {})
                location_name = location.get('name', 'Unknown')
                weather_info = data.get('weather', {})
                temp_info = data.get('temperature', {})
                wind_info = data.get('wind', {})
                atmospheric = data.get('atmospheric', {})
                
                return f"""Weather Information (via MCP Server):
Location: {location_name}
Temperature: {temp_info.get('current', 'N/A')}{temp_info.get('unit', '')} (feels like {temp_info.get('feels_like', 'N/A')}{temp_info.get('unit', '')})
Conditions: {weather_info.get('description', 'N/A').title()}
Humidity: {atmospheric.get('humidity', 'N/A')}%
Wind: {wind_info.get('speed', 'N/A')} mph from {wind_info.get('direction', 'N/A')}°
🌤️ Min/Max: {temp_info.get('min', 'N/A')}{temp_info.get('unit', '')} / {temp_info.get('max', 'N/A')}{temp_info.get('unit', '')}

Data retrieved from MCP Weather Server → OpenWeather API"""
            
            elif 'main' in data and 'weather' in data:
                # Standard OpenWeather API format
                temp = data['main'].get('temp', 'N/A')
                feels_like = data['main'].get('feels_like', 'N/A')
                humidity = data['main'].get('humidity', 'N/A')
                description = data['weather'][0].get('description', 'N/A') if data['weather'] else 'N/A'
                wind_speed = data.get('wind', {}).get('speed', 'N/A')
                
                return f"""Weather Information (via MCP Server):
Location: {data.get('name', 'Unknown')}
Temperature: {temp}°F (feels like {feels_like}°F)
Conditions: {description.title()}
Humidity: {humidity}%
💨 Wind Speed: {wind_speed} mph

Data retrieved from MCP Weather Server → OpenWeather API"""
            else:
                # Fallback - create summary without all the extra data
                summary_data = {}
                if 'location' in data:
                    summary_data['location'] = data['location']
                if 'weather' in data:
                    summary_data['weather'] = data['weather']
                if 'temperature' in data:
                    summary_data['temperature'] = data['temperature']
                return f"Weather Data (MCP Server):\n{json.dumps(summary_data, indent=2)}"
        
        elif tool_name == 'get_weather_alerts':
            if 'alerts' in data:
                alerts = data['alerts']
                if alerts and len(alerts) > 0:
                    alert_summary = "\n".join([f"⚠️ {alert.get('event', 'Alert')}: {alert.get('description', 'No details')[:100]}..." for alert in alerts[:3]])
                    return f"""Weather Alerts (via MCP Server):
{alert_summary}

Total alerts: {len(alerts)}
Data from MCP Weather Server → NOAA"""
                else:
                    return "✅ No active weather alerts for this location (checked via MCP Server)"
            return f"Weather Alerts (MCP Server):\n{json.dumps(data, indent=2)}"
        
        elif tool_name == 'get_air_quality':
            if 'list' in data and len(data['list']) > 0:
                aqi_data = data['list'][0]
                aqi = aqi_data.get('main', {}).get('aqi', 'N/A')
                components = aqi_data.get('components', {})
                
                aqi_levels = {1: "Good", 2: "Fair", 3: "Moderate", 4: "Poor", 5: "Very Poor"}
                aqi_text = aqi_levels.get(aqi, "Unknown")
                
                return f"""Air Quality Information (via MCP Server):
🌫️ Air Quality Index: {aqi} ({aqi_text})
Components:
  • CO: {components.get('co', 'N/A')} μg/m³
  • NO₂: {components.get('no2', 'N/A')} μg/m³
  • O₃: {components.get('o3', 'N/A')} μg/m³
  • PM2.5: {components.get('pm2_5', 'N/A')} μg/m³
  • PM10: {components.get('pm10', 'N/A')} μg/m³

Data from MCP Weather Server → OpenWeather API"""
            else:
                return f"Air Quality Data (MCP Server):\n{json.dumps(data, indent=2)}"
        
        elif tool_name == 'get_news' or tool_name == 'a2a_news_agent':
            print(f"DEBUG: Formatting news data from {tool_name}: {data}")
            print(f"DEBUG: Data type: {type(data)}, Keys: {data.keys() if isinstance(data, dict) else 'Not a dict'}")
            
            # Handle A2A News Agent response format
            if tool_name == 'a2a_news_agent' and 'formatted_response' in data:
                # Use the pre-formatted response from News Agent
                formatted_response = data.get('formatted_response', '')
                source_info = data.get('source', 'A2A News Agent')
                return f"""{formatted_response}

Data from {source_info}"""
            
            # Handle standard news data format
            if 'articles' in data and len(data['articles']) > 0:
                articles = data['articles']
                print(f"DEBUG: Found {len(articles)} articles")
                news_list = []
                for i, article in enumerate(articles[:5], 1):
                    title = article.get('title', 'No title')
                    # Handle source field - can be string or dict
                    source_data = article.get('source', 'Unknown source')
                    if isinstance(source_data, dict):
                        source = source_data.get('name', 'Unknown source')
                    else:
                        source = str(source_data) if source_data else 'Unknown source'
                    
                    # Add description if available
                    description = article.get('description', '')
                    if description and len(description) > 100:
                        description = description[:100] + "..."
                    
                    news_item = f"{i}. 📰 {title}\n   Source: {source}"
                    if description:
                        news_item += f"\n   {description}"
                    news_list.append(news_item)
                
                news_text = "\n\n".join(news_list)
                
                # Determine data source
                if tool_name == 'a2a_news_agent':
                    data_source = "A2A News Agent → GNews API"
                else:
                    data_source = "MCP Weather Server → GNews API"
                
                return f"""📰 **Weather News Headlines**:

{news_text}

Data from {data_source}"""
            else:
                print(f"DEBUG: No articles found. Data: {data}")
                data_source = "A2A News Agent" if tool_name == 'a2a_news_agent' else "MCP Server"
                return f"No weather news available at this time (checked via {data_source})"
        
        return json.dumps(data, indent=2)
    
    def _finalize(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Finalize the response and prepare for output
        Handles both single and multiple tool executions
        
        State: FORMAT_RESPONSE -> END
        """
        self.current_state = "END"
        
        # Handle both old single-result and new multi-result format
        if 'tool_results' in context:
            # New format with multiple results
            tools_used = [result['tool_name'] for result in context['tool_results']]
            tool_used_display = ", ".join(tools_used)
        else:
            # Old format (backward compatibility)
            tool_used_display = context.get('tool_name', 'unknown')
        
        return {
            "state": "END",
            "status": "success",
            "query": context['user_query'],
            "intent": context['intent'],
            "location": context['location'],
            "tool_used": tool_used_display,
            "response": context['formatted_response']
        }
    
    def process(self, user_query: str) -> Dict[str, Any]:
        """
        Process a weather query through the state graph
        
        Args:
            user_query: User's weather query
        
        Returns:
            Final response dictionary
        """
        # Execute state machine
        result = self._parse_request(user_query)
        result = self._route_to_tool(self.context)
        result = self._format_response(self.context)
        result = self._finalize(self.context)
        
        return result


# ============================================================================
# A2A APP WRAPPER
# ============================================================================

class WeatherA2AApp:
    """
    A2A Application wrapper for Weather Agent
    Provides Agent-to-Agent communication interface
    """
    
    def __init__(self):
        self.graph = WeatherAgentGraph()
        self.agent = weather_agent
    
    def handle_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle incoming A2A request
        
        Args:
            request: A2A request dictionary with query and metadata
        
        Returns:
            A2A response dictionary
        """
        query = request.get('query', '')
        metadata = request.get('metadata', {})
        
        # Process through graph (which now includes alerts and news for ZIP codes)
        result = self.graph.process(query)
        
        # Format A2A response
        response = {
            "status": result['status'],
            "agent": "weather_agent",
            "query": query,
            "result": {
                "intent": result['intent'],
                "location": result['location'],
                "tool_used": result['tool_used'],
                "response": result['response']
            },
            "metadata": {
                "receiver": metadata.get('sender'),
                "timestamp": metadata.get('timestamp'),
                "protocol": "A2A",
                "version": "1.0"
            }
        }
        
        return response
    
    def send_to_agent(self, target_agent: str, query: str) -> Dict[str, Any]:
        """
        Send A2A message to another agent
        
        Args:
            target_agent: Target agent name
            query: Query to send
        
        Returns:
            Response from target agent
        """
        import uuid
        from datetime import datetime
        
        request = {
            "query": query,
            "metadata": {
                "sender": "weather_agent",
                "target": target_agent,
                "message_id": str(uuid.uuid4()),
                "timestamp": datetime.utcnow().isoformat(),
                "protocol": "A2A",
                "version": "1.0"
            }
        }
        
        # In production, this would route to the actual target agent
        # For now, return a placeholder
        return {
            "status": "sent",
            "message": f"Message sent to {target_agent}",
            "request": request
        }


# ============================================================================
# EXAMPLE USAGE
# ============================================================================

def main():
    """
    Example usage of the A2A Weather Agent with Graph
    """
    print("==> A2A Weather Agent with Graph-based Flow")
    print("=" * 80)
    print()
    
    # Initialize A2A Weather App
    weather_app = WeatherA2AApp()
    
    # Test queries demonstrating different graph paths
    test_queries = [
        {
            "query": "What's the weather in Paris?",
            "metadata": {"sender": "root_agent", "timestamp": "2025-11-15T10:00:00Z"}
        },
        {
            "query": "Get weather for ZIP code 10001",
            "metadata": {"sender": "root_agent", "timestamp": "2025-11-15T10:01:00Z"}
        },
        {
            "query": "Are there any weather alerts for coordinates 40.7128, -74.0060?",
            "metadata": {"sender": "root_agent", "timestamp": "2025-11-15T10:02:00Z"}
        },
        {
            "query": "What's the air quality at 34.0522, -118.2437?",
            "metadata": {"sender": "root_agent", "timestamp": "2025-11-15T10:03:00Z"}
        }
    ]
    
    print("Running A2A Test Queries:")
    print("=" * 80)
    print()
    
    for i, test in enumerate(test_queries, 1):
        print(f"\nTest {i}/{len(test_queries)}")
        print("-" * 80)
        
        # Process through A2A interface
        response = weather_app.handle_request(test)
        
        print(f"\n[A2A Response]")
        print(f"Status: {response['status']}")
        print(f"Agent: {response['agent']}")
        print(f"Intent: {response['result']['intent']}")
        print(f"Tool Used: {response['result']['tool_used']}")
        print(f"\nResponse:\n{response['result']['response']}")
        print("=" * 80)
    
    print("\n\n==> Testing A2A Agent-to-Agent Communication")
    print("=" * 80)
    
    # Demonstrate A2A communication
    send_result = weather_app.send_to_agent(
        target_agent="tourism_agent",
        query="What are the weather conditions for outdoor activities in Tokyo?"
    )
    print(f"Send Status: {send_result['status']}")
    print(f"Message: {send_result['message']}")
    print()


if __name__ == "__main__":
    main()
