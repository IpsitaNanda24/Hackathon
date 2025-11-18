"""
Enhanced Agent Implementation using Google ADK Agent class
Refactored to use google.adk.agents.llm_agent.Agent pattern
Integrated with A2A Weather Agent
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
        
        def chat(self, message):
            """Mock chat method for when ADK is not available"""
            return {
                "status": "success",
                "response": f"Mock response to: {message}",
                "mock": True
            }
    
    ADK_AVAILABLE = False
    print("Warning: Google ADK not available, using mock agent")

from typing import Dict, Any
import json
import asyncio
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import A2A Agents
from a2a_weather_agent import WeatherA2AApp
from a2a_air_quality_agent import AirQualityA2AApp
from a2a_geocoding_agent import GeocodingA2AApp
from a2a_historical_trends_agent import HistoricalTrendsA2AApp
from a2a_news_agent import NewsA2AApp


# ============================================================================
# TOOL IMPLEMENTATIONS (MCP Tools as Python Functions)
# ============================================================================

def get_weather_by_city(city: str, state: str = None, country_code: str = "us") -> dict:
    """
    Get current weather conditions by city name.
    
    Args:
        city: City name
        state: State code (optional, e.g., "CA")
        country_code: 2-letter country code (default: "us")
    
    Returns:
        Dictionary with weather information
    """
    try:
        from mcp_client import get_weather_by_city as mcp_weather
        result = mcp_weather(city, state, country_code)
        return {"status": "success", "data": result, "tool": "get_weather_by_city"}
    except Exception as e:
        return {"status": "error", "message": str(e), "tool": "get_weather_by_city"}


def get_weather_by_zip(zip_code: str, country_code: str = "us") -> dict:
    """
    Get current weather conditions by ZIP code.
    
    Args:
        zip_code: ZIP/postal code
        country_code: 2-letter country code (default: "us")
    
    Returns:
        Dictionary with weather information
    """
    try:
        from mcp_client import get_weather_by_zip as mcp_zip
        result = mcp_zip(zip_code, country_code)
        return {"status": "success", "data": result, "tool": "get_weather_by_zip"}
    except Exception as e:
        return {"status": "error", "message": str(e), "tool": "get_weather_by_zip"}


def get_weather_alerts(lat: float, lon: float) -> dict:
    """
    Get weather alerts and warnings for a specific location (US only).
    
    Args:
        lat: Latitude coordinate
        lon: Longitude coordinate
    
    Returns:
        Dictionary with weather alerts
    """
    try:
        from mcp_client import get_alerts
        result = get_alerts(lat, lon)
        return {"status": "success", "data": result, "tool": "get_alerts"}
    except Exception as e:
        return {"status": "error", "message": str(e), "tool": "get_alerts"}


def get_air_quality(lat: float, lon: float) -> dict:
    """
    Get air quality index and pollution data for a location.
    
    Args:
        lat: Latitude coordinate
        lon: Longitude coordinate
    
    Returns:
        Dictionary with air quality information
    """
    try:
        from mcp_client import get_air_quality as mcp_air
        result = mcp_air(lat, lon)
        return {"status": "success", "data": result, "tool": "get_air_quality"}
    except Exception as e:
        return {"status": "error", "message": str(e), "tool": "get_air_quality"}


def get_news_headlines(query: str, max_results: int = 5) -> dict:
    """
    Get latest news headlines related to a query topic.
    
    Args:
        query: Search query for news
        max_results: Maximum number of results (default: 5)
    
    Returns:
        Dictionary with news headlines
    """
    try:
        from mcp_client import get_news
        result = get_news(query, max_results)
        return {"status": "success", "data": result, "tool": "get_news"}
    except Exception as e:
        return {"status": "error", "message": str(e), "tool": "get_news"}


def get_tourist_attractions(city: str) -> dict:
    """
    Get top tourist attractions and landmarks in a city.
    
    Args:
        city: City name
    
    Returns:
        Dictionary with tourist information
    """
    # Simulated response - in production, this would call a real API
    return {
        "status": "success",
        "city": city,
        "attractions": [
            f"Famous landmarks in {city}",
            f"Popular museums in {city}",
            f"Historic sites in {city}",
            f"Scenic viewpoints in {city}"
        ],
        "tool": "get_tourist_attractions"
    }


def get_restaurant_recommendations(city: str, cuisine: str = None) -> dict:
    """
    Get restaurant recommendations in a city.
    
    Args:
        city: City name
        cuisine: Type of cuisine (optional)
    
    Returns:
        Dictionary with restaurant information
    """
    cuisine_text = f"{cuisine} restaurants" if cuisine else "restaurants"
    return {
        "status": "success",
        "city": city,
        "cuisine": cuisine,
        "recommendations": [
            f"Top-rated {cuisine_text} in {city}",
            f"Local favorites in {city}",
            f"Fine dining options in {city}"
        ],
        "tool": "get_restaurant_recommendations"
    }


def get_transportation_info(city: str) -> dict:
    """
    Get transportation information for a city.
    
    Args:
        city: City name
    
    Returns:
        Dictionary with transportation information
    """
    return {
        "status": "success",
        "city": city,
        "transportation": {
            "public_transit": f"Metro, bus, and tram systems in {city}",
            "taxi_services": f"Taxi and ride-sharing options in {city}",
            "bike_rentals": f"Bike rental services in {city}",
            "parking": f"Parking information for {city}"
        },
        "tool": "get_transportation_info"
    }


def get_local_events(city: str, date: str = None) -> dict:
    """
    Get information about local events and activities.
    
    Args:
        city: City name
        date: Date for events (optional)
    
    Returns:
        Dictionary with event information
    """
    date_text = f"on {date}" if date else "upcoming"
    return {
        "status": "success",
        "city": city,
        "date": date,
        "events": [
            f"Festivals {date_text} in {city}",
            f"Concerts and shows {date_text} in {city}",
            f"Cultural events {date_text} in {city}",
            f"Sports events {date_text} in {city}"
        ],
        "tool": "get_local_events"
    }


# ============================================================================
# SPECIALIZED AGENTS using Google ADK Agent Pattern
# ============================================================================

# Weather Agent - Handles all weather-related queries
weather_agent = Agent(
    model='gemini-1.5-flash',
    name='weather_agent',
    description="Provides real-time weather information, forecasts, alerts, and air quality data for cities worldwide.",
    instruction="""You are a weather specialist assistant. Use the available tools to provide accurate, 
    real-time weather information. When users ask about weather, temperature, conditions, alerts, or air quality, 
    use the appropriate tool and present the information in a clear, conversational manner. 
    Always mention the source of your data and provide relevant context.""",
    tools=[get_weather_by_city, get_weather_by_zip, get_weather_alerts, get_air_quality],
)

# Tourism Agent - Handles tourist attractions and sightseeing
tourism_agent = Agent(
    model='gemini-1.5-flash',
    name='tourism_agent',
    description="Provides information about tourist attractions, landmarks, and sightseeing opportunities.",
    instruction="""You are a tourism and travel specialist. Help users discover the best attractions, 
    landmarks, and places to visit in cities. Provide detailed, engaging descriptions and practical 
    information about visiting these locations. Be enthusiastic and informative.""",
    tools=[get_tourist_attractions],
)

# Events Agent - Handles events, festivals, and activities
events_agent = Agent(
    model='gemini-1.5-flash',
    name='events_agent',
    description="Provides information about events, festivals, concerts, and local activities.",
    instruction="""You are an events and entertainment specialist. Help users find exciting events, 
    festivals, concerts, and activities. Use the news tool to find current events when needed. 
    Provide engaging descriptions and practical details like dates, locations, and ticket information.""",
    tools=[get_local_events, get_news_headlines],
)

# Note: Only 3 specialist agents for simplicity
# restaurant_agent and transportation_agent removed to keep system simple


# ============================================================================
# ROOT AGENT WITH SPECIALIST ROUTING
# ============================================================================

# Initialize A2A Agents
a2a_weather_app = WeatherA2AApp()
a2a_air_quality_app = AirQualityA2AApp()
a2a_geocoding_app = GeocodingA2AApp()
a2a_historical_trends_app = HistoricalTrendsA2AApp()

def route_to_air_quality_agent(query: str, model_name: str = 'gemini-2.0-flash-exp') -> str:
    """
    Enhanced air quality routing with intelligent geocoding and weather integration.
    
    Process:
    1. Uses LLM to analyze user intent and extract location information
    2. Calls geocoding agent to get precise coordinates for the location
    3. Passes coordinates to air quality agent for AQI/pollution data
    4. Calls weather agent with coordinates for environmental context
    5. Combines air quality + weather data for comprehensive environmental report
    
    Args:
        query: The user's air quality query to process
        model_name: The Gemini model to use for LLM analysis and response generation
    
    Returns:
        Comprehensive environmental response with air quality, weather, and health recommendations
    """
    import uuid
    import re
    from datetime import datetime
    import google.generativeai as genai
    
    try:
        # Step 1: Use LLM to analyze user intent and extract location
        location_info = _extract_location_with_llm(query, model_name)
        print(f"DEBUG: Extracted location info: {location_info}")
        
        # Step 2: Get coordinates using geocoding agent
        coordinates_data = None
        if location_info.get('needs_geocoding'):
            coordinates_data = _get_coordinates_for_air_quality(location_info['location'], query)
            print(f"DEBUG: Geocoding result: {coordinates_data}")
        
        # Step 3: Get air quality data with enhanced query
        air_quality_data = _get_air_quality_with_coordinates(query, coordinates_data)
        print(f"DEBUG: Air quality result status: {air_quality_data.get('status', 'unknown')}")
        
        # Step 4: Get weather context for environmental conditions
        weather_context = None
        if coordinates_data and coordinates_data.get('success'):
            weather_context = _get_weather_context_for_air_quality(
                coordinates_data.get('coordinates', {}), 
                location_info['location']
            )
            print(f"DEBUG: Weather context status: {weather_context.get('status', 'unknown') if weather_context else 'not obtained'}")
        
        # Step 5: Combine data and generate comprehensive response
        return _generate_comprehensive_environmental_response(
            query, air_quality_data, weather_context, coordinates_data, model_name
        )
        
    except Exception as e:
        print(f"ERROR: Air quality routing failed: {str(e)}")
        # Fallback to direct air quality agent call
        return _fallback_air_quality_call(query)


def _extract_location_with_llm(query: str, model_name: str) -> dict:
    """Use LLM to extract location information from user query"""
    try:
        import os
        import re
        import json
        
        api_key = os.getenv('GOOGLE_API_KEY')
        if not api_key:
            # Try to get from secret manager
            try:
                from get_secret import get_api_key_from_secret_manager
                api_key = get_api_key_from_secret_manager("173701449015", "lfs-api")
                if api_key:
                    os.environ['GOOGLE_API_KEY'] = api_key
            except Exception:
                pass
        
        if not api_key:
            return {'needs_geocoding': False, 'location': None, 'reason': 'No API key'}
        
        # Configure Gemini
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(model_name)
        
        # Analyze query for location information
        analysis_prompt = f"""
Analyze this air quality query and extract location information:

Query: "{query}"

Please identify:
1. Does this query contain a specific location (city, ZIP code, address)?
2. What is the location mentioned?
3. What type of location is it (city, ZIP code, address, coordinates)?

Respond in JSON format:
{{
    "has_location": true/false,
    "location": "extracted location string or null",
    "location_type": "city|zip|address|coordinates|none",
    "needs_geocoding": true/false,
    "confidence": "high|medium|low"
}}

Examples:
- "Air quality in San Francisco" → {{"has_location": true, "location": "San Francisco", "location_type": "city", "needs_geocoding": true, "confidence": "high"}}
- "What's the AQI for 94102?" → {{"has_location": true, "location": "94102", "location_type": "zip", "needs_geocoding": true, "confidence": "high"}}
- "How's the air pollution today?" → {{"has_location": false, "location": null, "location_type": "none", "needs_geocoding": false, "confidence": "high"}}
"""
        
        response = model.generate_content(analysis_prompt)
        response_text = response.text.strip()
        
        # Extract JSON from response
        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
        if json_match:
            location_data = json.loads(json_match.group())
            return {
                'needs_geocoding': location_data.get('needs_geocoding', False),
                'location': location_data.get('location'),
                'location_type': location_data.get('location_type', 'unknown'),
                'confidence': location_data.get('confidence', 'medium'),
                'has_location': location_data.get('has_location', False)
            }
        
        return {'needs_geocoding': False, 'location': None, 'reason': 'Failed to parse LLM response'}
        
    except Exception as e:
        print(f"WARNING: Location extraction failed: {str(e)}")
        return {'needs_geocoding': False, 'location': None, 'reason': f'Error: {str(e)}'}


def _get_coordinates_for_air_quality(location: str, original_query: str) -> dict:
    """Get coordinates using the geocoding agent"""
    import uuid
    from datetime import datetime
    
    try:
        geocoding_query = f"Get coordinates for {location} for air quality analysis"
        
        request = {
            "query": geocoding_query,
            "metadata": {
                "sender": "air_quality_orchestrator",
                "target": "geocoding_agent",
                "message_id": str(uuid.uuid4()),
                "timestamp": datetime.utcnow().isoformat(),
                "protocol": "A2A",
                "version": "1.0",
                "purpose": "air_quality_coordination"
            }
        }
        
        response = a2a_geocoding_app.handle_request(request)
        
        if isinstance(response, dict) and response.get('status') == 'success':
            result = response.get('result', {})
            coordinates = result.get('coordinates')
            
            if coordinates and isinstance(coordinates, dict):
                return {
                    'success': True,
                    'coordinates': coordinates,
                    'location_details': result.get('location_details', {}),
                    'source': 'geocoding_agent'
                }
        
        return {'success': False, 'error': 'Geocoding failed', 'response': response}
        
    except Exception as e:
        return {'success': False, 'error': f'Geocoding error: {str(e)}'}


def _get_air_quality_with_coordinates(original_query: str, coordinates_data: dict) -> dict:
    """Get air quality data, optionally enhanced with coordinates"""
    import uuid
    from datetime import datetime
    
    try:
        # Enhance query with coordinates if available
        enhanced_query = original_query
        if coordinates_data and coordinates_data.get('success'):
            coords = coordinates_data['coordinates']
            lat = coords.get('latitude')
            lon = coords.get('longitude')
            if lat and lon:
                enhanced_query = f"{original_query} (coordinates: {lat}, {lon})"
        
        request = {
            "query": enhanced_query,
            "metadata": {
                "sender": "enhanced_orchestrator",
                "target": "air_quality_agent",
                "message_id": str(uuid.uuid4()),
                "timestamp": datetime.utcnow().isoformat(),
                "protocol": "A2A",
                "version": "1.0",
                "coordinates": coordinates_data.get('coordinates') if coordinates_data else None
            }
        }
        
        # Send to A2A Air Quality Agent
        response = a2a_air_quality_app.handle_request(request)
        
        return {
            'status': 'success' if isinstance(response, dict) and response.get('status') == 'success' else 'error',
            'response': response,
            'source': 'air_quality_agent'
        }
        
    except Exception as e:
        return {'status': 'error', 'error': f'Air quality call failed: {str(e)}'}


def _get_weather_context_for_air_quality(coordinates: dict, location: str) -> dict:
    """Get weather context to complement air quality data"""
    import uuid
    from datetime import datetime
    
    try:
        lat = coordinates.get('latitude')
        lon = coordinates.get('longitude')
        
        if not lat or not lon:
            return None
        
        # Create weather query with coordinates
        weather_query = f"Weather conditions for {location} at coordinates {lat}, {lon} - focus on factors affecting air quality"
        
        request = {
            "query": weather_query,
            "metadata": {
                "sender": "air_quality_orchestrator",
                "target": "weather_agent",
                "message_id": str(uuid.uuid4()),
                "timestamp": datetime.utcnow().isoformat(),
                "protocol": "A2A",
                "version": "1.0",
                "purpose": "air_quality_context"
            }
        }
        
        # Send to A2A Weather Agent
        response = a2a_weather_app.handle_request(request)
        
        if isinstance(response, dict) and response.get('status') == 'success':
            return {
                'status': 'success',
                'weather_data': response.get('result', {}),
                'source': 'weather_agent'
            }
        
        return {'status': 'error', 'error': 'Weather context failed', 'response': response}
        
    except Exception as e:
        return {'status': 'error', 'error': f'Weather context error: {str(e)}'}


def _generate_comprehensive_environmental_response(query: str, air_quality_data: dict, 
                                                 weather_context: dict, coordinates_data: dict, 
                                                 model_name: str) -> dict:
    """Generate comprehensive environmental response combining air quality and weather data"""
    try:
        # Extract air quality response
        aq_response = ""
        if air_quality_data.get('status') == 'success':
            aq_result = air_quality_data.get('response', {})
            if isinstance(aq_result, dict):
                aq_response = aq_result.get('result', {}).get('response', '')
            else:
                aq_response = str(aq_result)
        
        # Extract weather context
        weather_response = ""
        if weather_context and weather_context.get('status') == 'success':
            weather_result = weather_context.get('weather_data', {})
            if isinstance(weather_result, dict):
                weather_response = weather_result.get('response', '')
            else:
                weather_response = str(weather_result)
        
        # Location info
        location_info = ""
        if coordinates_data and coordinates_data.get('success'):
            coords = coordinates_data.get('coordinates', {})
            location_details = coordinates_data.get('location_details', {})
            city = location_details.get('city', 'Unknown')
            state = location_details.get('state', '')
            location_info = f"{city}{', ' + state if state else ''}"
        
        # Use LLM to create comprehensive response
        enhanced_response = _create_environmental_llm_response(
            query, aq_response, weather_response, location_info, model_name
        )
        
        return {
            'formatted_response': enhanced_response,
            'air_quality_data': air_quality_data,
            'weather_context': weather_context,
            'location_info': coordinates_data,
            'raw_response': {
                'air_quality': aq_response,
                'weather': weather_response
            }
        }
        
    except Exception as e:
        # Fallback response
        fallback_response = aq_response if aq_response else f"Environmental data processing error: {str(e)}"
        return {
            'formatted_response': fallback_response,
            'air_quality_data': air_quality_data,
            'weather_context': weather_context,
            'location_info': coordinates_data,
            'raw_response': fallback_response
        }


def _create_environmental_llm_response(query: str, air_quality: str, weather: str, 
                                     location: str, model_name: str) -> str:
    """Use LLM to create comprehensive environmental response"""
    try:
        import os
        api_key = os.getenv('GOOGLE_API_KEY')
        if not api_key:
            try:
                from get_secret import get_api_key_from_secret_manager
                api_key = get_api_key_from_secret_manager("173701449015", "lfs-api")
                if api_key:
                    os.environ['GOOGLE_API_KEY'] = api_key
            except Exception:
                pass
        
        if not api_key:
            return f"{location}\n\nAir Quality Information:\n{air_quality}\n\nWeather Context:\n{weather}"
        
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(model_name)
        
        # Create comprehensive environmental report prompt
        prompt = f"""Create a comprehensive environmental report combining air quality and weather information.

User Query: "{query}"
Location: {location}

Air Quality Data:
{air_quality}

Weather Context:
{weather}

Please create a unified, conversational response that:
1. Starts with a clear summary of current environmental conditions
2. Combines air quality and weather information naturally
3. Explains how weather conditions affect air quality
4. Provides health recommendations based on both factors
5. Uses appropriate emojis and formatting for readability
6. Is informative but accessible to general audiences

Focus on practical insights and actionable advice for residents."""
        
        response = model.generate_content(prompt)
        return response.text.strip()
        
    except Exception as e:
        # Fallback to basic combination
        return f"{location}\n\n🏭 **Air Quality Information:**\n{air_quality}\n\n🌤️ **Weather Context:**\n{weather}"


def _fallback_air_quality_call(query: str) -> dict:
    """Fallback to direct air quality agent call if enhanced routing fails"""
    try:
        import uuid
        from datetime import datetime
        
        request = {
            "query": query,
            "metadata": {
                "sender": "fallback_orchestrator",
                "target": "air_quality_agent",
                "message_id": str(uuid.uuid4()),
                "timestamp": datetime.utcnow().isoformat(),
                "protocol": "A2A",
                "version": "1.0"
            }
        }
        
        response = a2a_air_quality_app.handle_request(request)
        
        if isinstance(response, dict) and response.get('status') == 'success':
            result = response.get('result', {})
            return {
                'formatted_response': result.get('response', 'Air quality analysis completed'),
                'air_quality_data': response,
                'weather_context': None,
                'location_info': None,
                'raw_response': result.get('response', '')
            }
        else:
            return {
                'formatted_response': f"Air quality analysis error: {response}",
                'air_quality_data': response,
                'weather_context': None,
                'location_info': None,
                'raw_response': str(response)
            }
    
    except Exception as e:
        return {
            'formatted_response': f"Air quality service error: {str(e)}",
            'air_quality_data': None,
            'weather_context': None,
            'location_info': None,
            'raw_response': str(e)
        }



def route_to_geocoding_agent(query: str, model_name: str = 'gemini-2.0-flash-exp') -> str:
    """
    Routes geocoding queries to the A2A Geocoding Agent with MCP server integration.
    Handles cities, ZIP codes, addresses, and reverse geocoding with coordinate resolution.
    Uses LLM to generate a conversational response with location details.
    
    Args:
        query: The user's geocoding query to process
        model_name: The Gemini model to use for LLM polishing
    
    Returns:
        LLM-enhanced conversational response from the A2A Geocoding Agent
    """
    import uuid
    from datetime import datetime
    import google.generativeai as genai
    
    try:
        # Create A2A request for geocoding agent
        request = {
            "query": query,
            "metadata": {
                "sender": "root_agent",
                "target": "geocoding_agent",
                "message_id": str(uuid.uuid4()),
                "timestamp": datetime.utcnow().isoformat(),
                "protocol": "A2A",
                "version": "1.0"
            }
        }
        
        # Send to A2A Geocoding Agent
        response = a2a_geocoding_app.handle_request(request)
        
        # Handle case where response might be a string instead of dict
        if isinstance(response, str):
            return {
                'formatted_response': response,
                'coordinates': None,
                'location_details': None,
                'raw_response': response
            }
        
        # Ensure response is a dictionary
        if not isinstance(response, dict):
            return {
                'formatted_response': f"Error: Geocoding agent returned invalid response type: {type(response).__name__}. Response: {str(response)[:200]}",
                'coordinates': None,
                'location_details': None,
                'raw_response': str(response)
            }
        
        if response.get('status') == 'success':
            # Get raw data from geocoding agent
            result = response.get('result', {})
            
            # Handle case where result might be a string instead of dict
            if isinstance(result, str):
                raw_response = result
                agent_name = response.get('agent', 'Geocoding Agent')
                tool_used = 'unknown'
                coordinates = None
            elif isinstance(result, dict):
                raw_response = result.get('response', '')
                agent_name = response.get('agent', 'Geocoding Agent')
                tool_used = result.get('tool_used', 'unknown')
                coordinates = result.get('coordinates', None)
            else:
                return {
                    'formatted_response': f"Error: Geocoding agent result is not a dictionary or string: {type(result).__name__}. Result: {str(result)[:200]}",
                    'coordinates': None,
                    'location_details': None,
                    'raw_response': str(result)
                }
            
            # Use LLM to generate conversational response with location focus
            try:
                import os
                api_key = os.getenv('GOOGLE_API_KEY')
                if not api_key:
                    from get_secret import get_api_key_from_secret_manager
                    api_key = get_api_key_from_secret_manager("173701449015", "lfs-api")
                genai.configure(api_key=api_key)
                
                model = genai.GenerativeModel(model_name)
                
                prompt = f"""You are a helpful Geocoding Agent assistant providing location and coordinate information to users.

User Query: {query}

Raw Geocoding Data:
{raw_response}

Instructions:
1. Start with a warm, friendly greeting mentioning you're the Geocoding Agent
2. Briefly mention what type of geocoding was requested (city lookup, ZIP code, address, or reverse lookup)
3. Present the location data in a clean, organized format
4. Use a table format with these columns: "Location Info" and "Details"
5. Use relevant emojis for each row (📍 for coordinates, 🏠 for address, 🏙️ for city, 🇺🇸 for country)
6. Include ALL available location data (coordinates, city, state, country, ZIP code, full address)
7. **IMPORTANT**: Always display coordinates prominently with high precision (4+ decimal places)
8. For reverse geocoding, emphasize the found location name
9. For forward geocoding, emphasize the coordinates found
10. Add helpful context about coordinate precision or location accuracy
11. End with a friendly closing mentioning other location services available
12. Keep the tone helpful and informative

Example format:
Hello! I'm your Geocoding Agent, and I've processed your [geocoding type] request. [Brief comment about the location]

Here's your location information:

Location Info | Details
📍 Coordinates | [XX.XXXX, -XXX.XXXX]
🏠 Address | [Full address or location name]
🏙️ City | [City name]
🏛️ State/Region | [State/region]
🇺🇸 Country | [Country name]
📮 ZIP Code | [ZIP/postal code]

💡 **Location Notes:**
[Any relevant context about coordinate precision or location details]

[Friendly closing with offer to help with related location services]

Generate the response now:"""

                llm_response = model.generate_content(prompt)
                
                # Extract coordinates and location details from raw response
                location_details = []
                coord_data = coordinates  # From the result dict if available
                
                # Parse raw response for location-related content
                for line in raw_response.split('\n'):
                    line_stripped = line.strip()
                    if not line_stripped:
                        continue
                    
                    # Check for location detail indicators
                    if any(word in line.lower() for word in ['location', 'address', 'city', 'state', 'country', 'coordinates', 'zip']):
                        location_details.append(line_stripped)
                
                return {
                    'formatted_response': llm_response.text,
                    'coordinates': coord_data,
                    'location_details': location_details if location_details else None,
                    'raw_response': raw_response
                }
                
            except Exception as llm_error:
                # Fallback to raw response if LLM fails
                return {
                    'formatted_response': f"**Geocoding Agent** (via {tool_used}):\n\n{raw_response}",
                    'coordinates': coordinates,
                    'location_details': None,
                    'raw_response': raw_response
                }
        else:
            # Handle response error
            if isinstance(response, dict):
                error_msg = response.get('error', response.get('message', 'Unknown error'))
                error_detail = f"Status: {response.get('status', 'unknown')}, Error: {error_msg}"
            else:
                error_detail = f"Response type: {type(response).__name__}, Content: {str(response)[:200]}"
            
            return {
                'formatted_response': f"Geocoding agent error: {error_detail}",
                'coordinates': None,
                'location_details': None,
                'raw_response': str(response) if not isinstance(response, dict) else response.get('raw_response')
            }
            
    except Exception as e:
        return {
            'formatted_response': f"Error routing to Geocoding agent: {str(e)}",
            'coordinates': None,
            'location_details': None,
            'raw_response': None
        }


def route_to_weather_agent(query: str, model_name: str = 'gemini-2.0-flash-exp') -> str:
    """
    Routes weather queries to the A2A Weather Agent with MCP server integration.
    ZIP codes are handled directly by the weather agent's get_weather_by_zip tool.
    Uses LLM to generate a conversational response based on the weather data.
    
    Args:
        query: The user's weather query to process
        model_name: The Gemini model to use for LLM polishing
    
    Returns:
        LLM-enhanced conversational response from the A2A Weather Agent
    """
    import uuid
    from datetime import datetime
    import google.generativeai as genai
    
    try:
        # All queries go directly to weather agent
        # ZIP codes are handled by get_weather_by_zip tool
        # City names are handled by get_weather_by_city tool
        # Air quality coordinates are obtained via geocoding within weather agent
        
        # Create A2A request for weather agent
        request = {
            "query": query,
            "metadata": {
                "sender": "root_agent",
                "target": "weather_agent",
                "message_id": str(uuid.uuid4()),
                "timestamp": datetime.utcnow().isoformat(),
                "protocol": "A2A",
                "version": "1.0"
            }
        }
        
        # Send to A2A Weather Agent
        response = a2a_weather_app.handle_request(request)
        
        # Handle case where response might be a string instead of dict
        if isinstance(response, str):
            return {
                'formatted_response': response,
                'alerts': None,
                'news': None,
                'raw_response': response
            }
        
        # Ensure response is a dictionary
        if not isinstance(response, dict):
            return {
                'formatted_response': f"Error: Weather agent returned invalid response type: {type(response).__name__}. Response: {str(response)[:200]}",
                'alerts': None,
                'news': None,
                'raw_response': str(response)
            }
        
        if response.get('status') == 'success':
            # Get raw data from weather agent - use .get() for safety
            result = response.get('result', {})
            
            # Handle case where result might be a string instead of dict
            if isinstance(result, str):
                # If result is a string, treat it as the response
                raw_response = result
                agent_name = response.get('agent', 'Weather Agent')
                tool_used = 'unknown'
            elif isinstance(result, dict):
                # Normal case where result is a dictionary
                raw_response = result.get('response', '')
                agent_name = response.get('agent', 'Weather Agent')
                tool_used = result.get('tool_used', 'unknown')
            else:
                return {
                    'formatted_response': f"Error: Weather agent result is not a dictionary or string: {type(result).__name__}. Result: {str(result)[:200]}",
                    'alerts': None,
                    'news': None,
                    'raw_response': str(result)
                }
            
            # For debugging: print the raw response to see what we got
            print("\n" + "="*80)
            print("DEBUG: Raw response from weather agent:")
            print(raw_response)
            print("="*80 + "\n")
            
            # Get weather agent card information
            weather_agent_card = {
                "name": "Weather Agent",
                "description": "Provides real-time weather information, forecasts, alerts, and air quality data for cities worldwide.",
                "capabilities": [
                    "Current weather by city name",
                    "Current weather by ZIP code", 
                    "Weather alerts and warnings",
                    "Air quality index"
                ],
                "data_source": "MCP Weather Server → OpenWeather API"
            }
            
            # Use LLM to generate conversational response
            try:
                import os
                # Try to get API key from environment variable first
                api_key = os.getenv('GOOGLE_API_KEY')
                if not api_key:
                    # Fall back to secret manager
                    from get_secret import get_api_key_from_secret_manager
                    api_key = get_api_key_from_secret_manager("173701449015", "lfs-api")
                genai.configure(api_key=api_key)
                
                model = genai.GenerativeModel(model_name)
                
                prompt = f"""You are a helpful Weather Agent assistant presenting weather information to users.

User Query: {query}

Raw Weather Data:
{raw_response}

Instructions:
1. Start with a warm, friendly greeting mentioning you're the Weather Agent
2. Briefly mention the location/ZIP code from the query
3. Make a short (1-2 sentence) comment about the current conditions
4. Present the data in a clean table format with these columns: "Detail" and "Data"
5. Use simple text labels for each row (Location, Temperature, Conditions, etc.)
6. Include ALL available data fields from the raw data
7. For air quality, include the AQI number and level (e.g., "2 (Fair)")
8. **IMPORTANT**: If weather alerts are present in the data, display them prominently with a warning label
9. **IMPORTANT**: If weather news or headlines are available, include them in a separate section
10. End with a friendly closing remark
11. Keep the tone conversational and helpful

Example format:
Hello! I'm the Weather Agent, and I've pulled the current conditions for [location]. [Brief comment about weather]

Here is your current weather report:

Detail | Data
Location | [City, Country]
Current Temperature | [XX.XX°F (Feels Like: XX.XX°F)]
Conditions | [Description]
Humidity | [XX%]
Wind Speed | [X.XX mph]
Air Quality Index (AQI) | [X (Level)]

**Weather Alerts** (if any):
- [Alert details]

**Weather News** (if available):
- [News headline 1]
- [News headline 2]

[Friendly closing]

Generate the response now:"""

                llm_response = model.generate_content(prompt)
                
                # Extract alerts and news from raw response for structured display
                alerts_data = []
                news_data = []
                
                # Parse raw response to extract alerts
                for line in raw_response.split('\n'):
                    line_stripped = line.strip()
                    if not line_stripped:
                        continue
                    
                    # Check for alert indicators
                    if ('⚠️' in line or 'alert' in line.lower() or 'warning' in line.lower()) and not line.startswith('Error'):
                        alerts_data.append(line_stripped)
                    # Also check for "No alerts" message
                    elif '✅' in line and 'alert' in line.lower():
                        alerts_data.append(line_stripped)
                
                # Parse raw response to extract news
                for line in raw_response.split('\n'):
                    line_stripped = line.strip()
                    if not line_stripped:
                        continue
                    
                    # Check for news indicators
                    if '📰' in line or ('News' in line and ('Weather' in line or 'GNews' in line)):
                        news_data.append(line_stripped)
                    # Check for news article titles
                    elif ('title' in line.lower() and 'http' not in line.lower()):
                        news_data.append(line_stripped)
                    # Check for informational messages about news
                    elif line_stripped.startswith('Currently checking') or line_stripped.startswith('Note:') or line_stripped.startswith('Data from MCP'):
                        news_data.append(line_stripped)
                    # Also check for "No news" message
                    elif line_stripped.startswith('No weather news'):
                        news_data.append(line_stripped)
                
                # Return structured response with alerts and news extracted
                return {
                    'formatted_response': llm_response.text,
                    'alerts': alerts_data if alerts_data else None,
                    'news': news_data if news_data else None,
                    'raw_response': raw_response
                }
                
            except Exception as llm_error:
                # Fallback to raw response if LLM fails
                return {
                    'formatted_response': f"**{weather_agent_card['name']}** (via {tool_used}):\n\n{raw_response}",
                    'alerts': None,
                    'news': None,
                    'raw_response': raw_response
                }
        else:
            # Handle response error - response might be a string or dict
            if isinstance(response, dict):
                error_msg = response.get('error', response.get('message', 'Unknown error'))
                error_detail = f"Status: {response.get('status', 'unknown')}, Error: {error_msg}"
            else:
                error_detail = f"Response type: {type(response).__name__}, Content: {str(response)[:200]}"
            
            return {
                'formatted_response': f"Weather agent error: {error_detail}",
                'alerts': None,
                'news': None,
                'raw_response': str(response) if not isinstance(response, dict) else response.get('raw_response')
            }
            
    except Exception as e:
        return {
            'formatted_response': f"Error routing to weather agent: {str(e)}",
            'alerts': None,
            'news': None,
            'raw_response': None
        }


def route_to_historical_trends_agent(query: str, model_name: str = 'gemini-2.0-flash-exp') -> str:
    """
    Routes historical weather analysis queries to the A2A Historical Trends Agent.
    Handles temperature trends, precipitation analysis, seasonal patterns, and extreme weather events.
    Uses LLM to generate a conversational response based on the statistical analysis.
    
    Args:
        query: The user's historical weather analysis query to process
        model_name: The Gemini model to use for LLM polishing
    
    Returns:
        LLM-enhanced conversational response from the A2A Historical Trends Agent
    """
    import uuid
    from datetime import datetime
    import google.generativeai as genai
    
    try:
        # Create A2A request for historical trends agent
        request = {
            "query": query,
            "metadata": {
                "sender": "root_agent",
                "target": "historical_trends_agent",
                "message_id": str(uuid.uuid4()),
                "timestamp": datetime.utcnow().isoformat(),
                "protocol": "A2A",
                "version": "1.0"
            }
        }
        
        # Send to A2A Historical Trends Agent
        response = a2a_historical_trends_app.handle_request(request)
        
        # Handle case where response might be a string instead of dict
        if isinstance(response, str):
            return {
                'formatted_response': response,
                'analysis_type': None,
                'trend_data': None,
                'raw_response': response
            }
        
        # Check if the response is successful
        if response.get('status') == 'success':
            raw_response = response.get('result', {}).get('response', '')
            analysis_type = response.get('result', {}).get('analysis_type', 'unknown')
            city = response.get('result', {}).get('city', 'Unknown')
            
            # Return the already beautified response from the historical trends agent
            return {
                'formatted_response': raw_response,
                'analysis_type': analysis_type,
                'city': city,
                'trend_data': response.get('result', {}),
                'raw_response': raw_response
            }
        else:
            # Handle response error - response might be a string or dict
            if isinstance(response, dict):
                error_msg = response.get('error', response.get('message', 'Unknown error'))
                error_detail = f"Status: {response.get('status', 'unknown')}, Error: {error_msg}"
            else:
                error_detail = f"Response type: {type(response).__name__}, Content: {str(response)[:200]}"
            
            return {
                'formatted_response': f"Historical trends agent error: {error_detail}",
                'analysis_type': None,
                'trend_data': None,
                'raw_response': str(response) if not isinstance(response, dict) else response.get('raw_response')
            }
            
    except Exception as e:
        return {
            'formatted_response': f"Error routing to historical trends agent: {str(e)}",
            'analysis_type': None,
            'trend_data': None,
            'raw_response': None
        }


def route_to_news_agent(query: str, model_name: str = 'gemini-2.0-flash-exp') -> str:
    """
    Routes news and local events queries to the A2A News Agent.
    Handles local news, breaking news, event discovery, and location-based news searches.
    Uses LLM to generate a conversational response based on the news data.
    
    Args:
        query: The user's news query to process
        model_name: The Gemini model to use for LLM polishing
    
    Returns:
        LLM-enhanced conversational response from the A2A News Agent
    """
    import uuid
    from datetime import datetime
    import google.generativeai as genai
    
    try:
        # Create A2A request for news agent
        request = {
            "query": query,
            "metadata": {
                "sender": "root_agent",
                "target": "news_agent",
                "message_id": str(uuid.uuid4()),
                "timestamp": datetime.utcnow().isoformat(),
                "protocol": "A2A",
                "version": "1.0"
            }
        }
        
        print(f"🔄 Routing to News Agent: {query[:100]}...")
        
        # Initialize and call the A2A News Agent
        news_app = NewsA2AApp()
        response = news_app.handle_request(request)
        
        print(f"News Agent Response Status: {response.get('status') if isinstance(response, dict) else type(response)}")
        
        if isinstance(response, dict) and response.get('status') == 'success':
            # Extract response content
            response_data = response.get('response', {})
            
            # Configure Gemini for LLM enhancement
            genai.configure(api_key=os.getenv('GEMINI_API_KEY'))
            model = genai.GenerativeModel(model_name)
            
            # Create enhanced prompt for news presentation
            enhancement_prompt = f"""
            You are an intelligent news assistant presenting local news and events information.
            
            Original User Query: {query}
            
            News Agent Response: {response_data}
            
            Please provide a clear, conversational response that:
            1. Summarizes the key news items found
            2. Highlights any breaking or urgent news
            3. Organizes information by relevance to the user's query
            4. Provides publication dates and sources when available
            5. Suggests related news topics they might be interested in
            
            Format your response as a friendly, informative news briefing.
            """
            
            try:
                llm_response = model.generate_content(enhancement_prompt)
                enhanced_response = llm_response.text
                
                return {
                    'formatted_response': enhanced_response,
                    'news_items': response_data.get('news_items', []),
                    'location': response_data.get('location'),
                    'raw_response': response
                }
            except Exception as llm_error:
                print(f"LLM enhancement failed: {llm_error}")
                # Fallback to raw response
                return {
                    'formatted_response': f"📰 News Update: {json.dumps(response_data, indent=2)}",
                    'news_items': response_data.get('news_items', []),
                    'location': response_data.get('location'),
                    'raw_response': response
                }
        else:
            # Handle response error
            if isinstance(response, dict):
                error_msg = response.get('error', response.get('message', 'Unknown error'))
                error_detail = f"Status: {response.get('status', 'unknown')}, Error: {error_msg}"
            else:
                error_detail = f"Response type: {type(response).__name__}, Content: {str(response)[:200]}"
            
            return {
                'formatted_response': f"News agent error: {error_detail}",
                'news_items': [],
                'location': None,
                'raw_response': str(response) if not isinstance(response, dict) else response.get('raw_response')
            }
            
    except Exception as e:
        return {
            'formatted_response': f"Error routing to news agent: {str(e)}",
            'news_items': [],
            'location': None,
            'raw_response': None
        }


def route_to_specialist(query: str, agent_type: str) -> str:
    """
    Routes user queries to specialist agents (weather, air_quality, geocoding, historical_trends, tourism, events)
    A2A agents (weather, air_quality, geocoding, historical_trends) are handled by their dedicated routing functions
    Traditional agents (tourism, events) use ADK Agent execution
    
    Args:
        query: The user's query to process
        agent_type: Type of specialist agent ('weather', 'air_quality', 'geocoding', 'historical_trends', 'tourism', 'events')
    
    Returns:
        Response from the specialist agent
    """
    import asyncio
    
    try:
        from google.adk.runners import Runner
        runner_available = True
    except ImportError:
        runner_available = False
        print("Warning: Google ADK runners not available, using direct agent calls")
    
    # A2A Agents - route to dedicated A2A routing functions
    if agent_type.lower() == 'weather':
        return route_to_weather_agent(query)
    elif agent_type.lower() == 'air_quality':
        return route_to_air_quality_agent(query)
    elif agent_type.lower() == 'geocoding':
        return route_to_geocoding_agent(query)
    elif agent_type.lower() == 'historical_trends':
        return route_to_historical_trends_agent(query)
    elif agent_type.lower() == 'news':
        return route_to_news_agent(query)
    
    # Traditional ADK Agents for tourism and events
    agent_map = {
        'tourism': tourism_agent, 
        'events': events_agent
    }
    
    specialist = agent_map.get(agent_type.lower())
    if not specialist:
        return f"Unknown agent type: {agent_type}. Available types: weather, air_quality, geocoding, historical_trends, news, tourism, events"
    
    # Execute the specialist agent
    try:
        if runner_available:
            from google.ai.generativelanguage import Content, Part
            
            runner = Runner(
                app_name=f"specialist_{agent_type}",
                agent=specialist
            )
            
            # Run the agent and collect response
            async def run_agent():
                result_text = ""
                message = Content(role="user", parts=[Part(text=query)])
                async for event in runner.run_async(
                    user_id="user_001",
                    session_id=f"session_{agent_type}",
                    new_message=message
                ):
                    if hasattr(event, 'text') and event.text:
                        result_text += event.text
                    elif hasattr(event, 'content') and event.content:
                        result_text += str(event.content)
                return result_text
            
            # Run the async function
            response = asyncio.run(run_agent())
        else:
            # Fallback when Runner is not available
            response = f"""Mock {agent_type.title()} Agent Response:

Query: {query}

This is a mock response since Google ADK Runner is not available. In a production environment, this would provide specialized {agent_type} information.

Current Status: Using mock responses for demonstration purposes."""
        
        return response
        
    except Exception as e:
        return f"Error routing to {agent_type} agent: {str(e)}"


# Root Agent that analyzes intent and routes to specialist agents
root_agent = Agent(
    model='gemini-flash-latest',
    name='root_orchestrator',
    description="Intelligent root orchestrator that analyzes user queries, determines intent, and routes to specialist A2A and traditional agents.",
    instruction="""You are the root orchestrator for a comprehensive multi-agent city and location information system.
    
    Your responsibilities:
    1. Analyze the user's query to understand their intent
    2. Identify which specialist agent should handle the query:
       - weather: For weather, temperature, forecasts, alerts questions
         (Routes to A2A Weather Agent with MCP server integration and LLM prettification)
       - air_quality: For air quality, pollution, AQI, health recommendations
         (Routes to A2A Air Quality Agent with health-focused analysis and recommendations)
       - geocoding: For coordinates, addresses, ZIP codes, reverse geocoding
         (Routes to A2A Geocoding Agent with precise location resolution)
       - historical_trends: For historical weather trends, climate analysis, seasonal patterns, temperature trends, precipitation analysis, extreme weather events
         (Routes to A2A Historical Trends Agent with statistical analysis and projections)
       - tourism: For attractions, landmarks, sightseeing questions  
         (Routes to Tourism Agent)
       - events: For events, festivals, concerts, activities questions
         (Routes to Events Agent)
    
    3. Use the route_to_specialist function to forward the query to the appropriate specialist agent
       - Call route_to_specialist(query="<user query>", agent_type="weather"|"air_quality"|"geocoding"|"historical_trends"|"tourism"|"events")
       - A2A agents (weather, air_quality, geocoding, historical_trends) use MCP server tools with LLM prettification
       - Traditional agents (tourism, events) use ADK Agent execution
       - The specialist agent will process the query and return enhanced, conversational results
    
    4. Present the information from the specialist agent in a clear, helpful, and conversational manner
    
    IMPORTANT ROUTING LOGIC:
    - Weather queries: temperature, weather conditions, forecasts, alerts → weather agent
    - Air quality queries: AQI, pollution, air quality health advice → air_quality agent  
    - Location queries: coordinates, addresses, ZIP codes, "where is" → geocoding agent
    - Historical weather queries: temperature trends, precipitation analysis, climate patterns, seasonal trends, extreme weather history → historical_trends agent
    - Tourism queries: attractions, landmarks, sightseeing → tourism agent
    - Event queries: festivals, concerts, activities → events agent
    
    Always route queries to specialist agents. Do not make up data. Each agent provides specialized, 
    real-time information with appropriate formatting and recommendations.""",
    tools=[route_to_specialist],
)


# ============================================================================
# MAIN INTERFACE
# ============================================================================

class RootAgent:
    """
    Root Agent class that provides the main interface for processing user queries
    Uses Google ADK Agent to analyze intent and invoke MCP tools
    """
    
    def __init__(self):
        self.agent = root_agent
    
    async def process_query_async(self, city: str, query: str) -> Dict[str, Any]:
        """
        Process a user query through the root agent (async version)
        
        Args:
            city: City name
            query: User's question
        
        Returns:
            Response dictionary
        """
        # Construct query with city context
        full_query = f"City: {city}\nUser Question: {query}"
        
        try:
            # Use the Runner to execute the agent
            if ADK_AVAILABLE:
                from google.adk.runners import Runner
                from google.adk.sessions import InMemorySessionService
                
                # Create session service first
                session_service = InMemorySessionService()
                
                runner = Runner(
                    app_name="city_info_orchestrator",
                    agent=self.agent,
                    session_service=session_service
                )
                
                from google.ai.generativelanguage import Content, Part
                import uuid
                
                response_parts = []
                
                # Generate unique session ID
                session_id = str(uuid.uuid4())
                
                # Create the session first
                await session_service.create_session(
                    user_id="user_001",
                    session_id=session_id
                )
                
                # Create message content with proper types
                message = Content(
                    role="user",
                    parts=[Part(text=full_query)]
                )
                
                async for event in runner.run_async(
                    user_id="user_001",
                    session_id=session_id,
                    new_message=message
                ):
                    # Extract text from various event types
                    if hasattr(event, 'text') and event.text:
                        response_parts.append(event.text)
                    elif hasattr(event, 'content') and event.content:
                        response_parts.append(str(event.content))
                
                response = "".join(response_parts) if response_parts else "No response generated"
            else:
                # Fallback when ADK is not available
                response = f"""Mock City Information Response for {city}:

Query: {query}

This is a mock response since Google ADK is not available. In a production environment with ADK, this would provide comprehensive city information including:

- Weather data
- Tourist attractions  
- Local events
- Transportation options
- Dining recommendations
- Cultural highlights

To enable full functionality, install the Google Agent Development Kit (ADK).

Current Status: Using mock responses for demonstration purposes."""
            
            return {
                "status": "success",
                "city": city,
                "query": query,
                "response": response,
                "mock": not ADK_AVAILABLE
            }
            
        except Exception as e:
            import traceback
            return {
                "status": "error",
                "city": city,
                "query": query,
                "error": str(e),
                "traceback": traceback.format_exc()
            }
    
    def process_query(self, city: str, query: str) -> Dict[str, Any]:
        """
        Synchronous wrapper for process_query_async
        """
        return asyncio.run(self.process_query_async(city, query))
    
    def get_available_tools(self) -> Dict[str, str]:
        """Get information about available MCP tools and agents"""
        return {
            # A2A Weather Agent Tools (via MCP Server)
            "get_weather_by_city": "Get current weather by city name (A2A Weather Agent)",
            "get_weather_by_zip": "Get current weather by ZIP code (A2A Weather Agent)",
            "get_weather_alerts": "Get weather alerts by coordinates (A2A Weather Agent)",
            "get_air_quality": "Get air quality by coordinates (A2A Weather Agent)",
            
            # A2A Air Quality Agent Tools (via MCP Server)
            "air_quality_analysis": "Get comprehensive air quality analysis with health recommendations (A2A Air Quality Agent)",
            "pollutant_breakdown": "Get detailed pollutant data and health impacts (A2A Air Quality Agent)",
            
            # A2A Geocoding Agent Tools (via MCP Server)
            "geocode_city": "Convert city names to coordinates (A2A Geocoding Agent)",
            "geocode_zip": "Convert ZIP codes to coordinates (A2A Geocoding Agent)",
            "geocode_address": "Convert addresses to coordinates (A2A Geocoding Agent)",
            "reverse_geocode": "Convert coordinates to location names (A2A Geocoding Agent)",
            
            # Traditional ADK Agent Tools
            "get_tourist_attractions": "Get tourist attractions for a city (Tourism Agent)",
            "get_local_events": "Get local events for a city (Events Agent)",
            "get_news_headlines": "Get news headlines for a topic (Events Agent)"
        }


# ============================================================================
# EXAMPLE USAGE
# ============================================================================

def main():
    """
    Example usage of the ADK-based root agent with A2A multi-agent integration
    
    Architecture:
    User Query → Root Agent → route_to_specialist tool
                           ↓
                   agent_type="weather" → A2A Weather Agent → MCP Server → Weather Tools
                   agent_type="air_quality" → A2A Air Quality Agent → MCP Server → Air Quality Tools
                   agent_type="geocoding" → A2A Geocoding Agent → MCP Server → Geocoding Tools
                   agent_type="tourism" → Tourism Agent → get_tourist_attractions
                   agent_type="events" → Events Agent → get_local_events, get_news_headlines
    """
    print("==> Google ADK Root Agent with A2A Multi-Agent Integration")
    print("=" * 80)
    print()
    
    print("Architecture:")
    print("  Root Agent (orchestrator)")
    print("    ├── Weather Queries → A2A Weather Agent → MCP Server → Weather Tools (with LLM)")
    print("    ├── Air Quality Queries → A2A Air Quality Agent → MCP Server → Air Quality Tools (with LLM)")
    print("    ├── Geocoding Queries → A2A Geocoding Agent → MCP Server → Geocoding Tools (with LLM)")
    print("    ├── Tourism Queries → Tourism Agent")
    print("    └── Events Queries → Events Agent")
    print()
    
    # Initialize root agent
    orchestrator = RootAgent()
    
    # Show available MCP tools and agents
    print("Available Tools and Agents:")
    for name, description in orchestrator.get_available_tools().items():
        print(f"  * {name}: {description}")
    print()
    
    # Test queries demonstrating different agent types
    test_queries = [
        {"city": "San Francisco", "query": "What's the weather like today?"},
        {"city": "Los Angeles", "query": "What's the air quality index and health recommendations?"},
        {"city": "New York", "query": "What are the coordinates for ZIP code 10001?"},
        {"city": "Paris", "query": "What are the top tourist attractions?"},
        {"city": "Tokyo", "query": "What events are happening this weekend?"},
        {"city": "Chicago", "query": "Reverse geocode coordinates 41.8781, -87.6298"},
        {"city": "Miami", "query": "Is the air quality safe for outdoor exercise today?"}
    ]
    
    print("Running Multi-Agent Test Queries:")
    print("=" * 80)
    print()
    
    for i, test in enumerate(test_queries, 1):
        print(f"Test {i}/{len(test_queries)}")
        print(f"City: {test['city']}")
        print(f"Query: {test['query']}")
        print("-" * 80)
        
        result = orchestrator.process_query(test['city'], test['query'])
        
        if result['status'] == 'success':
            print(f"Response:\n{result['response']}")
        else:
            print(f"Error: {result.get('error', 'Unknown error')}")
            if 'traceback' in result:
                print("\nTraceback:")
                print(result['traceback'])
        
        print("=" * 80)
        print()
    
    print("\n==> A2A Agent Summary")
    print("=" * 80)
    print()
    print("Integrated A2A Agents:")
    print("  1. Weather Agent - Real-time weather with MCP server integration")
    print("  2. Air Quality Agent - Health-focused air quality analysis")
    print("  3. Geocoding Agent - Precise coordinate and location resolution")
    print()
    print("Features:")
    print("  • LLM-powered response prettification for all A2A agents")
    print("  • MCP (Model Context Protocol) server integration")
    print("  • Agent-to-Agent communication for coordinate resolution")
    print("  • Health recommendations and safety advice")
    print("  • Comprehensive location and environmental data")
    print("  • Professional conversational responses")
    print()


def route_comprehensive_zip_analysis(zip_code: str, country_code: str = "us", model_name: str = 'gemini-2.0-flash-exp') -> dict:
    """
    Comprehensive multi-agent ZIP code analysis workflow:
    
    1. Root Agent detects ZIP intent + uses LLM
    2. Routes to Weather Agent and Geocoding Agent  
    3. Geocoding Agent gets coordinates then passes to:
       - News Agent
       - Air Quality Agent  
       - Historical Trends Agent
    4. All agents use LLM for formatting
    5. Returns structured results for display
    
    Args:
        zip_code: ZIP/postal code to analyze
        country_code: Country code (default: "us")
        model_name: LLM model for processing and formatting
    
    Returns:
        Dict with comprehensive analysis results from all agents
    """
    import uuid
    from datetime import datetime
    import google.generativeai as genai
    
    try:
        print(f"🏁 Starting comprehensive ZIP code analysis for {zip_code}, {country_code.upper()}")
        
        # Step 1: Root Agent Intent Detection + LLM Processing
        zip_query = f"{zip_code},{country_code}"
        root_intent = f"Comprehensive environmental and location analysis for ZIP code {zip_code} in {country_code.upper()}"
        
        print(f"🧠 Root Agent: Detected ZIP code intent - {root_intent}")
        
        # Step 2: Parallel Weather + Geocoding Agent Calls
        print(f"Routing to Weather Agent for ZIP {zip_code}...")
        weather_app = WeatherA2AApp()
        weather_request = {
            "query": f"Get current weather for ZIP code {zip_code} in {country_code}",
            "metadata": {
                "sender": "comprehensive_zip_orchestrator",
                "timestamp": datetime.utcnow().isoformat(),
                "protocol": "A2A",
                "version": "1.0"
            }
        }
        weather_response = weather_app.handle_request(weather_request)
        
        print(f"Routing to Geocoding Agent for ZIP {zip_code}...")
        geocoding_app = GeocodingA2AApp()
        geocoding_request = {
            "query": f"Get coordinates and location details for ZIP code {zip_code} in {country_code}",
            "metadata": {
                "sender": "comprehensive_zip_orchestrator", 
                "timestamp": datetime.utcnow().isoformat(),
                "protocol": "A2A",
                "version": "1.0"
            }
        }
        geocoding_response = geocoding_app.handle_request(geocoding_request)
        
        # Step 3: Extract coordinates for downstream agents
        coordinates = None
        location_name = None
        
        if geocoding_response.get('status') == 'success':
            try:
                # Parse coordinates from geocoding response
                geocoding_result = geocoding_response.get('result', {}).get('response', '')
                print(f"Geocoding successful, parsing coordinates...")
                
                # Extract coordinates from the response using LLM
                coord_prompt = f"""
                Extract latitude and longitude coordinates from this geocoding response:
                {geocoding_result}
                
                Return ONLY in this format:
                lat: [latitude]
                lon: [longitude]
                city: [city name]
                
                If coordinates not found, return: COORDINATES_NOT_FOUND
                """
                
                genai.configure(api_key=os.getenv('GEMINI_API_KEY'))
                model = genai.GenerativeModel(model_name)
                coord_response = model.generate_content(coord_prompt)
                coord_text = coord_response.text.strip()
                
                if "COORDINATES_NOT_FOUND" not in coord_text:
                    import re
                    lat_match = re.search(r'lat:\s*([-\d.]+)', coord_text)
                    lon_match = re.search(r'lon:\s*([-\d.]+)', coord_text) 
                    city_match = re.search(r'city:\s*(.+)', coord_text)
                    
                    if lat_match and lon_match:
                        coordinates = {
                            "latitude": float(lat_match.group(1)),
                            "longitude": float(lon_match.group(1))
                        }
                        location_name = city_match.group(1).strip() if city_match else f"ZIP {zip_code}"
                        print(f"Extracted coordinates: {coordinates}")
                        print(f"Location: {location_name}")
                
            except Exception as e:
                print(f"Coordinate extraction error: {e}")
        
        # Step 4: Route to News, Air Quality, and Historical Trends with coordinates
        downstream_results = {}
        
        if coordinates:
            # News Agent
            try:
                print(f"Routing to News Agent with coordinates...")
                news_query = f"Find recent news and events for {location_name} near coordinates {coordinates['latitude']}, {coordinates['longitude']}"
                
                # Use the proper news agent routing function
                news_app = NewsA2AApp()
                news_request = {
                    "query": news_query,
                    "metadata": {
                        "sender": "comprehensive_zip_orchestrator",
                        "timestamp": datetime.utcnow().isoformat(),
                        "protocol": "A2A",
                        "version": "1.0"
                    }
                }
                
                news_response = news_app.handle_request(news_request)
                
                if isinstance(news_response, dict) and news_response.get('status') == 'success':
                    downstream_results['news'] = {
                        "status": "success",
                        "agent": "news_agent", 
                        "response": news_response.get('response', {}),
                        "raw_response": news_response
                    }
                else:
                    downstream_results['news'] = {
                        "status": "error",
                        "agent": "news_agent",
                        "error": news_response.get('error', 'Unknown error'),
                        "response": f"News data for {location_name} (ZIP {zip_code}) - Unable to retrieve news at this time."
                    }
                print(f"News Agent completed")
            except Exception as e:
                downstream_results['news'] = {
                    "status": "error",
                    "error": str(e),
                    "response": "News data unavailable"
                }
            
            # Air Quality Agent  
            try:
                print(f"Routing to Air Quality Agent with coordinates...")
                air_quality_app = AirQualityA2AApp()
                air_quality_request = {
                    "query": f"Get air quality data for {location_name} at coordinates {coordinates['latitude']}, {coordinates['longitude']}",
                    "metadata": {
                        "sender": "comprehensive_zip_orchestrator",
                        "timestamp": datetime.utcnow().isoformat(), 
                        "protocol": "A2A",
                        "version": "1.0"
                    }
                }
                air_quality_response = air_quality_app.handle_request(air_quality_request)
                downstream_results['air_quality'] = air_quality_response
                print(f"Air Quality Agent completed")
            except Exception as e:
                downstream_results['air_quality'] = {
                    "status": "error",
                    "error": str(e),
                    "response": "❌ Air quality data unavailable"
                }
            
            # Historical Trends Agent
            try:
                print(f"Routing to Historical Trends Agent with coordinates...")
                trends_app = HistoricalTrendsA2AApp()
                trends_request = {
                    "query": f"Analyze historical weather and environmental trends for {location_name} at coordinates {coordinates['latitude']}, {coordinates['longitude']}",
                    "metadata": {
                        "sender": "comprehensive_zip_orchestrator",
                        "timestamp": datetime.utcnow().isoformat(),
                        "protocol": "A2A", 
                        "version": "1.0"
                    }
                }
                trends_response = trends_app.handle_request(trends_request)
                downstream_results['historical_trends'] = trends_response
                print(f"✅ Historical Trends Agent completed")
            except Exception as e:
                downstream_results['historical_trends'] = {
                    "status": "error",
                    "error": str(e),
                    "response": "Historical trends analysis will be implemented with historical weather API integration."
                }
        
        else:
            print(f"⚠️ No coordinates available, using fallback responses...")
            downstream_results = {
                'news': {
                    "status": "warning",
                    "response": f"📰 News data for ZIP {zip_code} requires coordinate resolution"
                },
                'air_quality': {
                    "status": "warning", 
                    "response": f"🌬️ Air quality data for ZIP {zip_code} requires coordinate resolution"
                },
                'historical_trends': {
                    "status": "warning",
                    "response": f"Historical trends for ZIP {zip_code} requires coordinate resolution"
                }
            }
        
        # Step 5: Compile comprehensive results
        comprehensive_results = {
            "status": "success",
            "zip_code": zip_code,
            "country_code": country_code.upper(),
            "location_name": location_name or f"ZIP {zip_code}",
            "coordinates": coordinates,
            "timestamp": datetime.utcnow().isoformat(),
            "agents_used": ["weather", "geocoding", "news", "air_quality", "historical_trends"],
            "results": {
                "weather": weather_response,
                "geocoding": geocoding_response,
                "news": downstream_results.get('news'),
                "air_quality": downstream_results.get('air_quality'), 
                "historical_trends": downstream_results.get('historical_trends')
            }
        }
        
        print(f"🎉 Comprehensive ZIP code analysis complete!")
        return comprehensive_results
        
    except Exception as e:
        print(f"❌ Comprehensive ZIP analysis error: {e}")
        return {
            "status": "error",
            "zip_code": zip_code,
            "error": str(e),
            "message": f"Failed to complete comprehensive analysis for ZIP {zip_code}"
        }


if __name__ == "__main__":
    main()
