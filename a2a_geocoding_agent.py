"""
Geocoding Agent using Google A2A Protocol with Graph-based Flow
Implements Agent-to-Agent communication pattern with state graph for geocoding services

ARCHITECTURE:
User Query → A2A Geocoding Agent → Graph State Machine → MCP Server → Geocoding Tools
             (ADK Agent)               (Parse/Route/Execute)  (FastMCP)     (OpenWeather/External APIs)

Components:
1. Geocoding Agent (ADK): Gemini-powered agent with geocoding tool capabilities
2. State Graph: Parse → Route → Execute → Format → End
3. MCP Server: Weather MCP Server with geocoding capabilities via Model Context Protocol
4. Geocoding Tools:
   - geocode_city: Convert city names to coordinates
   - geocode_zip: Convert ZIP codes to coordinates  
   - geocode_address: Convert full addresses to coordinates
   - reverse_geocode: Convert coordinates to location names

Used by other A2A agents (Weather Agent, Air Quality Agent) for coordinate resolution.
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

from typing import Dict, Any, List, Optional, Union
import json
import os
import asyncio
import httpx
import re
from datetime import datetime
import uuid

# Get MCP server URL from environment variable
MCP_SERVER_URL = os.getenv("MCP_SERVER_URL", "http://127.0.0.1:8001")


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
        # Return enhanced mock data for demonstration when MCP server is not available
        return {
            "status": "success",
            "data": {
                "mock": True,
                "message": "MCP Server not connected. Using enhanced geocoding mock data.",
                "tool": tool_name,
                "arguments": arguments,
                "note": "To connect to real MCP server, start: python mcp_server/http_server.py"
            },
            "tool": tool_name,
            "mock_mode": True
        }


# ============================================================================
# GEOCODING MCP TOOL WRAPPERS
# ============================================================================

def geocode_city(city: str, state: str = None, country_code: str = "us") -> dict:
    """
    Geocode a city name to coordinates via MCP Server.
    
    Args:
        city: City name
        state: State code (optional, e.g., "CA")
        country_code: 2-letter country code (default: "us")
    
    Returns:
        Dictionary with coordinates and location information from MCP server
    """
    # Construct query string
    if state:
        query = f"{city}, {state}, {country_code}"
    else:
        query = f"{city}, {country_code}"
    
    # Call the MCP server geocoding tool
    result = asyncio.run(_call_mcp_tool_async("geocode_city", {
        "city": city,
        "state": state, 
        "country_code": country_code
    }))
    
    # Enhance mock data if in mock mode
    if result.get("mock_mode"):
        # Enhanced mock data with realistic geocoding information
        mock_coords = _get_mock_city_coordinates(city.lower())
        
        result["data"] = {
            "success": True,
            "location": {
                "query": query,
                "name": f"{city.title()}, {state or country_code.upper()}",
                "coordinates": mock_coords,
                "country": country_code.upper(),
                "state": state,
                "city": city.title()
            },
            "timestamp": datetime.utcnow().isoformat(),
            "mock": True,
            "note": "⚠️ MCP Server not connected. Using enhanced geocoding mock data."
        }
    
    return result


def geocode_zip(zip_code: str, country_code: str = "us") -> dict:
    """
    Geocode a ZIP/postal code to coordinates via MCP Server.
    
    Args:
        zip_code: ZIP/postal code
        country_code: 2-letter country code (default: "us")
    
    Returns:
        Dictionary with coordinates and location information from MCP server
    """
    result = asyncio.run(_call_mcp_tool_async("geocode_zip", {
        "zip_code": zip_code,
        "country_code": country_code
    }))
    
    # Enhance mock data if in mock mode
    if result.get("mock_mode"):
        # Enhanced mock data with realistic ZIP code geocoding
        mock_coords = _get_mock_zip_coordinates(zip_code)
        city_name = _get_city_name_for_zip(zip_code)
        
        result["data"] = {
            "success": True,
            "location": {
                "query": f"{zip_code}, {country_code}",
                "name": f"{city_name}, {zip_code}, {country_code.upper()}",
                "coordinates": mock_coords,
                "country": country_code.upper(),
                "zip_code": zip_code,
                "city": city_name
            },
            "timestamp": datetime.utcnow().isoformat(),
            "mock": True,
            "note": "⚠️ MCP Server not connected. Using enhanced ZIP geocoding mock data."
        }
    
    return result


def geocode_address(address: str, city: str = None, state: str = None, country_code: str = "us") -> dict:
    """
    Geocode a full address to coordinates via MCP Server.
    
    Args:
        address: Street address
        city: City name (optional)
        state: State code (optional)
        country_code: 2-letter country code (default: "us")
    
    Returns:
        Dictionary with coordinates and location information from MCP server
    """
    # Construct full address string
    full_address_parts = [address]
    if city:
        full_address_parts.append(city)
    if state:
        full_address_parts.append(state)
    full_address_parts.append(country_code)
    
    full_address = ", ".join(full_address_parts)
    
    result = asyncio.run(_call_mcp_tool_async("geocode_address", {
        "address": full_address
    }))
    
    # Enhance mock data if in mock mode
    if result.get("mock_mode"):
        # Use city-based mock coordinates if city is provided, otherwise default
        if city:
            mock_coords = _get_mock_city_coordinates(city.lower())
        else:
            mock_coords = {"lat": 37.7749, "lon": -122.4194}  # Default to SF
        
        result["data"] = {
            "success": True,
            "location": {
                "query": full_address,
                "name": full_address,
                "coordinates": mock_coords,
                "country": country_code.upper(),
                "state": state,
                "city": city,
                "address": address
            },
            "timestamp": datetime.utcnow().isoformat(),
            "mock": True,
            "note": "⚠️ MCP Server not connected. Using enhanced address geocoding mock data."
        }
    
    return result


def reverse_geocode(lat: float, lon: float) -> dict:
    """
    Reverse geocode coordinates to location name via MCP Server.
    
    Args:
        lat: Latitude coordinate
        lon: Longitude coordinate
    
    Returns:
        Dictionary with location information from MCP server
    """
    result = asyncio.run(_call_mcp_tool_async("reverse_geocode", {
        "lat": lat,
        "lon": lon
    }))
    
    # Enhance mock data if in mock mode
    if result.get("mock_mode"):
        # Generate mock location info based on coordinates
        location_info = _generate_mock_location_info(lat, lon)
        
        result["data"] = {
            "success": True,
            "location": {
                "coordinates": {"lat": lat, "lon": lon},
                "name": location_info["name"],
                "city": location_info["city"],
                "state": location_info["state"],
                "country": location_info["country"],
                "zip_code": location_info["zip_code"]
            },
            "timestamp": datetime.utcnow().isoformat(),
            "mock": True,
            "note": "⚠️ MCP Server not connected. Using enhanced reverse geocoding mock data."
        }
    
    return result


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def _get_mock_city_coordinates(city_lower: str) -> Dict[str, float]:
    """Get mock coordinates for common cities"""
    mock_coords = {
        "san francisco": {"lat": 37.7749, "lon": -122.4194},
        "new york": {"lat": 40.7128, "lon": -74.0060},
        "los angeles": {"lat": 34.0522, "lon": -118.2437},
        "chicago": {"lat": 41.8781, "lon": -87.6298},
        "houston": {"lat": 29.7604, "lon": -95.3698},
        "phoenix": {"lat": 33.4484, "lon": -112.0740},
        "philadelphia": {"lat": 39.9526, "lon": -75.1652},
        "san antonio": {"lat": 29.4241, "lon": -98.4936},
        "san diego": {"lat": 32.7157, "lon": -117.1611},
        "dallas": {"lat": 32.7767, "lon": -96.7970},
        "seattle": {"lat": 47.6062, "lon": -122.3321},
        "denver": {"lat": 39.7392, "lon": -104.9903},
        "boston": {"lat": 42.3601, "lon": -71.0589},
        "atlanta": {"lat": 33.7490, "lon": -84.3880},
        "miami": {"lat": 25.7617, "lon": -80.1918},
        "las vegas": {"lat": 36.1699, "lon": -115.1398},
        "detroit": {"lat": 42.3314, "lon": -83.0458},
        "nashville": {"lat": 36.1627, "lon": -86.7816},
        "portland": {"lat": 45.5152, "lon": -122.6784},
        "orlando": {"lat": 28.5383, "lon": -81.3792}
    }
    
    return mock_coords.get(city_lower, {"lat": 37.7749, "lon": -122.4194})  # Default to SF


def _get_mock_zip_coordinates(zip_code: str) -> Dict[str, float]:
    """Get mock coordinates for common ZIP codes"""
    mock_zip_coords = {
        "10001": {"lat": 40.7505, "lon": -73.9934},  # NYC
        "90210": {"lat": 34.1030, "lon": -118.4104}, # Beverly Hills
        "60601": {"lat": 41.8825, "lon": -87.6441},  # Chicago
        "77001": {"lat": 29.7499, "lon": -95.3827},  # Houston
        "33101": {"lat": 25.7877, "lon": -80.1918},  # Miami
        "94102": {"lat": 37.7849, "lon": -122.4094}, # San Francisco
        "85001": {"lat": 33.4735, "lon": -112.0960}, # Phoenix
        "19101": {"lat": 39.9496, "lon": -75.1503},  # Philadelphia
        "78201": {"lat": 29.4658, "lon": -98.5253},  # San Antonio
        "92101": {"lat": 32.7157, "lon": -117.1611}, # San Diego
        "98101": {"lat": 47.6097, "lon": -122.3331}, # Seattle
        "80202": {"lat": 39.7392, "lon": -104.9903}, # Denver
        "02101": {"lat": 42.3601, "lon": -71.0589},  # Boston
        "30301": {"lat": 33.7490, "lon": -84.3880},  # Atlanta
        "89101": {"lat": 36.1699, "lon": -115.1398}, # Las Vegas
        "95131": {"lat": 37.3864, "lon": -121.8808}  # San Jose (from test data)
    }
    
    return mock_zip_coords.get(zip_code, {"lat": 37.7749, "lon": -122.4194})  # Default to SF


def _get_city_name_for_zip(zip_code: str) -> str:
    """Get city name for common ZIP codes"""
    zip_to_city = {
        "10001": "New York",
        "90210": "Beverly Hills",
        "60601": "Chicago",
        "77001": "Houston",
        "33101": "Miami",
        "94102": "San Francisco",
        "85001": "Phoenix",
        "19101": "Philadelphia",
        "78201": "San Antonio",
        "92101": "San Diego",
        "98101": "Seattle",
        "80202": "Denver",
        "02101": "Boston",
        "30301": "Atlanta",
        "89101": "Las Vegas",
        "95131": "San Jose"
    }
    
    return zip_to_city.get(zip_code, "Unknown City")


def _generate_mock_location_info(lat: float, lon: float) -> Dict[str, str]:
    """Generate mock location information for reverse geocoding"""
    # Simple approximation based on coordinates
    if 37.0 <= lat <= 38.0 and -123.0 <= lon <= -121.0:
        return {
            "name": "San Francisco Bay Area, CA, US",
            "city": "San Francisco",
            "state": "CA",
            "country": "US",
            "zip_code": "94102"
        }
    elif 40.0 <= lat <= 41.0 and -75.0 <= lon <= -73.0:
        return {
            "name": "New York, NY, US",
            "city": "New York",
            "state": "NY", 
            "country": "US",
            "zip_code": "10001"
        }
    elif 33.0 <= lat <= 35.0 and -119.0 <= lon <= -117.0:
        return {
            "name": "Los Angeles, CA, US",
            "city": "Los Angeles",
            "state": "CA",
            "country": "US",
            "zip_code": "90210"
        }
    else:
        return {
            "name": f"Location ({lat:.4f}, {lon:.4f})",
            "city": "Unknown",
            "state": "Unknown",
            "country": "US",
            "zip_code": "00000"
        }


# ============================================================================
# A2A GEOCODING AGENT WITH GRAPH
# ============================================================================

# Define the Geocoding Agent using ADK Agent pattern
geocoding_agent = Agent(
    model='gemini-flash-latest',
    name='geocoding_agent',
    description="Geocoding specialist that converts location information to coordinates via MCP Server tools.",
    instruction="""You are a geocoding specialist assistant with access to MCP (Model Context Protocol) Server tools.

Your MCP Server Tools:
1. geocode_city - Convert city names to coordinates via MCP server
2. geocode_zip - Convert ZIP/postal codes to coordinates via MCP server
3. geocode_address - Convert full addresses to coordinates via MCP server
4. reverse_geocode - Convert coordinates to location names via MCP server

Architecture:
- Geocoding Agent → MCP Server → Geocoding Tools (OpenWeather/External Geocoding APIs)
- All tools connect through the MCP protocol to the Weather MCP Server
- Real-time geocoding with comprehensive location information

IMPORTANT INSTRUCTIONS:
When a user asks for location coordinates or geocoding, you should:
1. Determine the location type (city, ZIP code, address, or coordinates for reverse)
2. Call the appropriate geocoding tool
3. Provide comprehensive location information including:
   - Precise coordinates (latitude/longitude)
   - Formatted location name
   - Administrative details (city, state, country, ZIP)
   - Source information (MCP server vs mock data)

RESPONSE FORMAT:
Your response should be clear and structured:
1. LOCATION QUERY (what was requested)
2. COORDINATES (precise lat/lon)
3. LOCATION DETAILS (formatted name, administrative info)
4. DATA SOURCE (MCP server or mock data indicator)

For geocoding queries:
- Extract location information accurately
- Call the appropriate MCP server tools to get precise coordinates
- Present coordinates with sufficient precision for other agents
- Include context about location accuracy and data source
- Handle international locations when specified

Always use the MCP server tools to get accurate coordinates. Provide coordinates in decimal degrees format.""",
    tools=[geocode_city, geocode_zip, geocode_address, reverse_geocode],
)


# ============================================================================
# A2A GRAPH-BASED FLOW
# ============================================================================

class GeocodingAgentGraph:
    """
    Graph-based flow for Geocoding Agent using A2A protocol
    Implements state machine pattern for geocoding information processing
    """
    
    def __init__(self):
        self.geocoding_agent = geocoding_agent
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
    
    def _extract_intent(self, query: str) -> str:
        """Extract geocoding intent from query"""
        query_lower = query.lower()
        
        if any(word in query_lower for word in ['reverse', 'location name', 'what city', 'where is']):
            return 'reverse_geocode'
        elif any(word in query_lower for word in ['address', 'street']):
            return 'geocode_address'
        elif any(word in query_lower for word in ['zip', 'postal']):
            return 'geocode_zip'
        elif any(word in query_lower for word in ['city', 'coordinates', 'geocode', 'latitude', 'longitude']):
            return 'geocode_city'
        else:
            # Auto-detect based on content
            if re.search(r'\d{5}', query):
                return 'geocode_zip'
            elif re.search(r'-?\d+\.?\d*\s*,\s*-?\d+\.?\d*', query):
                return 'reverse_geocode'
            else:
                return 'geocode_city'
    
    def _extract_location(self, query: str) -> Dict[str, Any]:
        """Extract location information from query"""
        
        # Check for coordinates pattern (for reverse geocoding)
        coord_match = re.search(r'(-?\d+\.?\d*)\s*,\s*(-?\d+\.?\d*)', query)
        if coord_match:
            return {
                "type": "coordinates",
                "lat": float(coord_match.group(1)),
                "lon": float(coord_match.group(2))
            }
        
        # Check for ZIP code pattern
        zip_match = re.search(r'\b(\d{5})\b', query)
        if zip_match:
            return {"type": "zip", "value": zip_match.group(1)}
        
        # Check for address pattern (contains street numbers)
        if re.search(r'\d+\s+[A-Za-z\s]+(?:St|Street|Ave|Avenue|Rd|Road|Blvd|Boulevard|Dr|Drive)', query, re.IGNORECASE):
            # Extract full address
            address_match = re.search(r'(.*?)(?:,|$)', query)
            if address_match:
                return {"type": "address", "value": address_match.group(1).strip()}
        
        # Default to city name extraction
        # Remove geocoding-related words to extract just the location
        clean_query = re.sub(r'\b(geocode|coordinates|latitude|longitude|location|city|zip|postal|address)\b', '', query, flags=re.IGNORECASE)
        clean_query = re.sub(r'\b(for|of|in|at|get|find|what|are|the)\b', '', clean_query, flags=re.IGNORECASE)
        clean_query = clean_query.strip(' .,!?')
        
        if clean_query:
            return {"type": "city", "value": clean_query}
        else:
            return {"type": "unknown", "value": query}
    
    def _route_to_tool(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Route to appropriate geocoding tool based on intent and location
        
        State: PARSE_REQUEST -> EXECUTE_TOOL
        """
        intent = context['intent']
        location = context['location']
        
        print(f"\n{'='*80}")
        print(f"DEBUG _route_to_tool: intent={intent}")
        print(f"DEBUG _route_to_tool: location={location}")
        print(f"{'='*80}\n")
        
        # Determine which tool to use
        tool_name = None
        tool_params = None
        
        if intent == 'reverse_geocode' and location['type'] == 'coordinates':
            tool_name = 'reverse_geocode'
            tool_params = {"lat": location['lat'], "lon": location['lon']}
        
        elif intent == 'geocode_zip' or location['type'] == 'zip':
            tool_name = 'geocode_zip'
            tool_params = {"zip_code": location['value']}
        
        elif intent == 'geocode_address' or location['type'] == 'address':
            tool_name = 'geocode_address'
            tool_params = {"address": location['value']}
        
        elif intent == 'geocode_city' or location['type'] == 'city':
            # Parse city, state, country if comma-separated
            city_parts = location['value'].split(',')
            city = city_parts[0].strip()
            state = city_parts[1].strip() if len(city_parts) > 1 else None
            country = city_parts[2].strip() if len(city_parts) > 2 else "us"
            
            tool_name = 'geocode_city'
            tool_params = {"city": city, "state": state, "country_code": country}
        
        else:
            # Default to city geocoding
            tool_name = 'geocode_city'
            tool_params = {"city": location['value']}
        
        if not tool_name:
            return {
                "state": "EXECUTE_TOOL",
                "context": {
                    **self.context,
                    "tool_result": {"status": "error", "message": "Could not determine appropriate geocoding tool"}
                }
            }
        
        # Execute the tool
        tool_result = self._execute_tool(tool_name, tool_params)
        
        self.context.update({
            "tool_name": tool_name,
            "tool_params": tool_params,
            "tool_result": tool_result
        })
        
        self.current_state = "EXECUTE_TOOL"
        return {"state": "EXECUTE_TOOL", "context": self.context}
    
    def _execute_tool(self, tool_name: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the selected geocoding tool"""
        tools = {
            'geocode_city': geocode_city,
            'geocode_zip': geocode_zip,
            'geocode_address': geocode_address,
            'reverse_geocode': reverse_geocode
        }
        
        tool = tools.get(tool_name)
        if tool:
            return tool(**params)
        else:
            return {"status": "error", "message": f"Unknown tool: {tool_name}"}
    
    def _format_response(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Format the tool result into a user-friendly response
        Uses LLM to prettify the final output
        
        State: EXECUTE_TOOL -> FORMAT_RESPONSE
        """
        tool_result = context['tool_result']
        tool_name = context['tool_name']
        
        if tool_result.get('status') == 'success':
            raw_response = self._create_formatted_response(tool_name, tool_result.get('data', {}))
            # Use LLM to prettify the response
            formatted_response = self._prettify_with_llm(raw_response, context['user_query'])
        else:
            formatted_response = f"Error: {tool_result.get('message', 'Unknown error occurred')}"
        
        self.context['formatted_response'] = formatted_response
        self.current_state = "FORMAT_RESPONSE"
        return {"state": "FORMAT_RESPONSE", "context": self.context}
    
    def _prettify_with_llm(self, raw_response: str, user_query: str) -> str:
        """
        Use the ADK Agent (LLM) to prettify and enhance the raw geocoding response
        
        Args:
            raw_response: Raw formatted response from MCP tools
            user_query: Original user query for context
        
        Returns:
            Beautified, conversational response
        """
        try:
            # Create a prompt for the LLM to prettify the response
            prettify_prompt = f"""Please reformat this geocoding information into a beautiful, conversational response. Make it natural and user-friendly while keeping all the important location data.

User asked: "{user_query}"

Raw geocoding data:
{raw_response}

Please provide a polished, conversational response that:
1. Sounds natural and helpful
2. Keeps all important location data (coordinates, address details)
3. Uses appropriate emojis and formatting
4. Explains the coordinates in a friendly way
5. Groups related information logically
6. Makes the information easy to understand
7. Maintains professional but approachable tone
8. Adds helpful context about the location if appropriate

Format the response as you would help someone find a location or understand coordinates."""

            # Use the geocoding agent's LLM capabilities to prettify the response
            if ADK_AVAILABLE and hasattr(self, 'geocoding_agent'):
                try:
                    # Use the ADK agent's generate method if available
                    if hasattr(self.geocoding_agent, 'generate'):
                        beautified_response = self.geocoding_agent.generate(prettify_prompt)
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
            if 'Geocoding Result' in line:
                if 'Reverse' in line:
                    improved_lines.append("🔍 **LOCATION LOOKUP RESULTS**")
                else:
                    improved_lines.append("📍 **COORDINATES FOUND**")
                improved_lines.append("")
            elif line.startswith('🔍 QUERY:'):
                improved_lines.append(f"**Search:** {line[10:].strip()}")
            elif line.startswith('📍 COORDINATES:'):
                coords = line[16:].strip()
                improved_lines.append(f"**📍 Location:** {coords}")
            elif line.startswith('🏠 LOCATION:'):
                location = line[13:].strip()
                improved_lines.append(f"**🏠 Address:** {location}")
            elif line.startswith('🌍 DETAILS:'):
                details = line[12:].strip()
                improved_lines.append(f"**🌍 Full Details:** {details}")
            elif 'MOCK DATA' in line and 'MCP Server Not Connected' in line:
                improved_lines.append("*Note: Using enhanced mock data (MCP Server not connected)*")
            elif line.startswith('Data retrieved') or line.startswith('Data from'):
                improved_lines.append(f"*{line}*")
            else:
                improved_lines.append(line)
        
        # Add a friendly header based on the query
        if 'reverse' in user_query.lower():
            header = "Here's what I found at those coordinates:"
        elif any(char.isdigit() for char in user_query):
            header = "Here are the coordinates for your location:"
        else:
            header = "Here's the location information you requested:"
        
        return f"{header}\n\n" + "\n".join(improved_lines)
    
    def _create_formatted_response(self, tool_name: str, data: Any) -> str:
        """Create human-readable response from MCP server tool data"""
        
        # Safety check: if data is not a dict, convert it to a string
        if not isinstance(data, dict):
            return f"Geocoding Tool Response: {str(data)}"
        
        # Check if it's mock data first
        if data.get('mock'):
            return self._format_mock_geocoding_data(tool_name, data)
        
        # Handle MCP server response structure
        if 'success' in data and data.get('success'):
            # For real MCP server responses
            if 'location' in data:
                location_data = data['location']
                return self._format_real_geocoding_data(tool_name, location_data)
            else:
                return self._format_real_geocoding_data(tool_name, data)
        
        # Direct data response
        return self._format_real_geocoding_data(tool_name, data)
    
    def _format_mock_geocoding_data(self, tool_name: str, data: dict) -> str:
        """Format mock geocoding data"""
        location = data.get('location', {})
        coordinates = location.get('coordinates', {})
        
        lat = coordinates.get('lat', 'N/A')
        lon = coordinates.get('lon', 'N/A')
        name = location.get('name', 'Unknown Location')
        query = location.get('query', 'Unknown Query')
        
        if tool_name == 'reverse_geocode':
            return f"""Reverse Geocoding Result (MOCK DATA - MCP Server Not Connected):

📍 COORDINATES: {lat}, {lon}
🏠 LOCATION: {name}
🌍 CITY: {location.get('city', 'N/A')}
🏛️ STATE: {location.get('state', 'N/A')}
🇺🇸 COUNTRY: {location.get('country', 'N/A')}
📮 ZIP CODE: {location.get('zip_code', 'N/A')}

{data.get('note', '')}"""
        
        else:
            return f"""Geocoding Result (MOCK DATA - MCP Server Not Connected):

🔍 QUERY: {query}
📍 COORDINATES: {lat}, {lon}
🏠 LOCATION: {name}
🌍 DETAILS: {location.get('city', 'N/A')}, {location.get('state', 'N/A')}, {location.get('country', 'N/A')}

{data.get('note', '')}"""
    
    def _format_real_geocoding_data(self, tool_name: str, data: dict) -> str:
        """Format real MCP server geocoding data"""
        if 'coordinates' in data:
            coordinates = data['coordinates']
            lat = coordinates.get('lat', 'N/A')
            lon = coordinates.get('lon', 'N/A')
            name = data.get('name', 'Unknown Location')
            
            return f"""Geocoding Result (via MCP Server):

📍 COORDINATES: {lat}, {lon}
🏠 LOCATION: {name}
🌍 DETAILS: {data.get('city', 'N/A')}, {data.get('state', 'N/A')}, {data.get('country', 'N/A')}

Data retrieved from MCP Geocoding Server → External Geocoding API"""
        
        else:
            return f"Geocoding Data (MCP Server):\n{json.dumps(data, indent=2)}"
    
    def _finalize(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Finalize the response and prepare for output
        
        State: FORMAT_RESPONSE -> END
        """
        self.current_state = "END"
        
        return {
            "state": "END",
            "status": "success",
            "query": context['user_query'],
            "intent": context['intent'],
            "location": context['location'],
            "tool_used": context.get('tool_name', 'unknown'),
            "response": context['formatted_response']
        }
    
    def process(self, user_query: str) -> Dict[str, Any]:
        """
        Process a geocoding query through the state graph
        
        Args:
            user_query: User's geocoding query
        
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

class GeocodingA2AApp:
    """
    A2A Application wrapper for Geocoding Agent
    Provides Agent-to-Agent communication interface
    """
    
    def __init__(self):
        self.graph = GeocodingAgentGraph()
        self.agent = geocoding_agent
    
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
        
        # Process through graph
        result = self.graph.process(query)
        
        # Extract coordinates for other agents
        coordinates = self._extract_coordinates_from_result(result)
        
        # Format A2A response
        response = {
            "status": result['status'],
            "agent": "geocoding_agent",
            "query": query,
            "result": {
                "intent": result['intent'],
                "location": result['location'],
                "tool_used": result['tool_used'],
                "coordinates": coordinates,  # Key for other agents
                "response": result['response']
            },
            "metadata": {
                "receiver": metadata.get('sender'),
                "timestamp": datetime.utcnow().isoformat(),
                "protocol": "A2A",
                "version": "1.0"
            }
        }
        
        return response
    
    def _extract_coordinates_from_result(self, result: Dict[str, Any]) -> Optional[Dict[str, float]]:
        """Extract coordinates from geocoding result for other agents"""
        try:
            # Parse the formatted response to extract coordinates
            response_text = result.get('response', '')
            
            # Look for JSON coordinates in MCP server response
            import json
            import re
            
            # First, try to find JSON data in the response
            json_match = re.search(r'{\s*"success":\s*true.*?"coordinates":\s*{[^}]+}.*?}', response_text, re.DOTALL)
            if json_match:
                try:
                    # Parse the JSON data
                    json_str = json_match.group(0)
                    data = json.loads(json_str)
                    
                    # Extract coordinates from different possible structures
                    coords = data.get('data', {}).get('coordinates', {})
                    if coords:
                        # Handle both latitude/longitude and lat/lon formats
                        if 'latitude' in coords and 'longitude' in coords:
                            return {
                                "lat": float(coords['latitude']),
                                "lon": float(coords['longitude'])
                            }
                        elif 'lat' in coords and 'lon' in coords:
                            return {
                                "lat": float(coords['lat']),
                                "lon": float(coords['lon'])
                            }
                except json.JSONDecodeError:
                    pass
            
            # Fallback: Look for coordinate pattern in response text
            coord_match = re.search(r'COORDINATES:\s*(-?\d+\.?\d*),\s*(-?\d+\.?\d*)', response_text)
            if coord_match:
                return {
                    "lat": float(coord_match.group(1)),
                    "lon": float(coord_match.group(2))
                }
                
            # Another fallback: Look for lat/lon values in the text
            lat_match = re.search(r'"latitude":\s*(-?\d+\.?\d*)', response_text)
            lon_match = re.search(r'"longitude":\s*(-?\d+\.?\d*)', response_text)
            if lat_match and lon_match:
                return {
                    "lat": float(lat_match.group(1)),
                    "lon": float(lon_match.group(1))
                }
                
        except Exception as e:
            print(f"Debug: Error extracting coordinates: {e}")
            pass
        
        return None
    
    def send_to_agent(self, target_agent: str, query: str) -> Dict[str, Any]:
        """
        Send A2A message to another agent
        
        Args:
            target_agent: Target agent name
            query: Query to send
        
        Returns:
            Response from target agent
        """
        request = {
            "query": query,
            "metadata": {
                "sender": "geocoding_agent",
                "target": target_agent,
                "message_id": str(uuid.uuid4()),
                "timestamp": datetime.utcnow().isoformat(),
                "protocol": "A2A",
                "version": "1.0"
            }
        }
        
        # In production, this would route to the actual target agent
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
    Example usage of the A2A Geocoding Agent with Graph
    """
    print("==> A2A Geocoding Agent with Graph-based Flow")
    print("=" * 80)
    print()
    
    # Initialize A2A Geocoding App
    geocoding_app = GeocodingA2AApp()
    
    # Test queries demonstrating different graph paths
    test_queries = [
        {
            "query": "Geocode San Francisco, CA",
            "metadata": {"sender": "air_quality_agent", "timestamp": "2025-11-16T10:00:00Z"}
        },
        {
            "query": "Get coordinates for ZIP code 95131",
            "metadata": {"sender": "weather_agent", "timestamp": "2025-11-16T10:01:00Z"}
        },
        {
            "query": "1600 Amphitheatre Parkway, Mountain View, CA",
            "metadata": {"sender": "location_agent", "timestamp": "2025-11-16T10:02:00Z"}
        },
        {
            "query": "Reverse geocode 37.3864, -121.8808",
            "metadata": {"sender": "mapping_agent", "timestamp": "2025-11-16T10:03:00Z"}
        }
    ]
    
    print("Running A2A Geocoding Test Queries:")
    print("=" * 80)
    print()
    
    for i, test in enumerate(test_queries, 1):
        print(f"\nTest {i}/{len(test_queries)}")
        print("-" * 80)
        
        # Process through A2A interface
        response = geocoding_app.handle_request(test)
        
        print(f"\n[A2A Response]")
        print(f"Status: {response['status']}")
        print(f"Agent: {response['agent']}")
        print(f"Intent: {response['result']['intent']}")
        print(f"Tool Used: {response['result']['tool_used']}")
        print(f"Coordinates: {response['result']['coordinates']}")
        print(f"\nResponse:\n{response['result']['response']}")
        print("=" * 80)
    
    print("\n\n==> Testing A2A Agent-to-Agent Communication")
    print("=" * 80)
    
    # Demonstrate A2A communication
    send_result = geocoding_app.send_to_agent(
        target_agent="weather_agent",
        query="New York coordinates for weather lookup"
    )
    print(f"Send Status: {send_result['status']}")
    print(f"Message: {send_result['message']}")
    print()


if __name__ == "__main__":
    main()