# Enhanced Air Quality Routing with Intelligent Geocoding Integration

## Overview

The enhanced air quality routing system in the A2A Weather Agent orchestrator provides intelligent, multi-agent coordination for comprehensive environmental analysis. When users ask about air quality, the system automatically:

1. **Analyzes user intent** using LLM to extract location information
2. **Resolves coordinates** via the A2A Geocoding Agent
3. **Retrieves air quality data** through the A2A Air Quality Agent
4. **Gathers weather context** from the A2A Weather Agent
5. **Combines data intelligently** for comprehensive environmental reports

## Architecture

```
User Query → Root Orchestrator → Enhanced Air Quality Router
                                          ↓
                    LLM Intent Analysis (Extract Location)
                                          ↓
                              A2A Geocoding Agent
                                    ↓ (coordinates)
                    ┌─────────────────┬─────────────────┐
                    ↓                 ↓                 ↓
          A2A Air Quality Agent  A2A Weather Agent   Location Context
                    ↓                 ↓                 ↓
                    └─────────────────┬─────────────────┘
                                      ↓
                           LLM Response Synthesis
                                      ↓
                        Comprehensive Environmental Report
```

## Key Features

### 🧠 Intelligent Location Processing
- **LLM-powered location extraction** from natural language queries
- **Multi-format support**: Cities, ZIP codes, addresses, coordinates
- **Context-aware parsing** that understands intent and location together
- **Confidence scoring** for location extraction accuracy

### 🌍 Multi-Agent Coordination
- **A2A Geocoding Agent**: Precise coordinate resolution
- **A2A Air Quality Agent**: AQI and pollutant data
- **A2A Weather Agent**: Environmental context factors
- **Seamless data passing** between agents using A2A protocol

### 📊 Comprehensive Environmental Analysis
- **Air Quality Index (AQI)** with health recommendations
- **Pollutant-specific data** (PM2.5, PM10, NO2, O3, SO2, CO, NH3)
- **Weather factors** affecting air quality (wind, humidity, temperature)
- **Health guidance** based on combined environmental conditions

### 🤖 LLM-Enhanced Response Generation
- **Natural language synthesis** of technical data
- **Health-focused recommendations** for different user groups
- **Contextual explanations** of how weather affects air quality
- **Actionable advice** for current conditions

## Usage Examples

### Basic City Query
```
User: "What's the air quality in San Francisco?"

Process:
1. LLM extracts: location="San Francisco", type="city", needs_geocoding=true
2. Geocoding Agent → coordinates: 37.7749, -122.4194
3. Air Quality Agent → AQI data for coordinates
4. Weather Agent → current conditions affecting air quality
5. LLM synthesizes comprehensive response

Response: Detailed environmental report with AQI, weather context, and health recommendations
```

### ZIP Code Query
```
User: "Air quality for ZIP code 94102"

Process:
1. LLM extracts: location="94102", type="zip", needs_geocoding=true
2. Geocoding Agent → resolves ZIP to coordinates
3. Multi-agent data collection
4. Comprehensive response generation
```

### Health-Focused Query
```
User: "Is it safe to exercise outdoors in New York today?"

Process:
1. Location extraction: "New York"
2. Coordinate resolution
3. Air quality + weather data collection
4. Health-focused LLM response with exercise recommendations
```

## Technical Implementation

### Enhanced Routing Function
```python
def route_to_air_quality_agent(query: str, model_name: str = 'gemini-2.0-flash-exp') -> dict:
    """
    Enhanced air quality routing with intelligent geocoding and weather integration.
    
    Returns:
        dict: {
            'formatted_response': str,      # LLM-enhanced comprehensive response
            'air_quality_data': dict,       # Raw AQI and pollutant data
            'weather_context': dict,        # Weather factors affecting air quality
            'location_info': dict,          # Resolved coordinates and location details
            'raw_response': dict           # Original agent responses
        }
    """
```

### Location Extraction with LLM
```python
def _extract_location_with_llm(query: str, model_name: str) -> dict:
    """
    Uses LLM to intelligently extract location information from user queries.
    
    Returns:
        dict: {
            'needs_geocoding': bool,        # Whether coordinates needed
            'location': str,                # Extracted location string
            'location_type': str,           # Type: city|zip|address|coordinates
            'confidence': str,              # Confidence: high|medium|low
            'has_location': bool           # Whether location was found
        }
    """
```

### A2A Agent Coordination
```python
# Geocoding coordination
def _get_coordinates_for_air_quality(location: str, original_query: str) -> dict:
    """Calls A2A Geocoding Agent with air quality context"""

# Weather context gathering  
def _get_weather_context_for_air_quality(coordinates: dict, location: str) -> dict:
    """Calls A2A Weather Agent for environmental context"""

# Air quality data with coordinates
def _get_air_quality_with_coordinates(query: str, coordinates_data: dict) -> dict:
    """Enhanced air quality query with coordinate information"""
```

## Response Quality Features

### 📋 Structured Data Presentation
- **Tabular pollutant data** with appropriate emojis
- **Health category indicators** (Good, Fair, Moderate, Poor, Very Poor)
- **Weather factor explanations** (wind dispersal, humidity effects)
- **Risk assessments** for sensitive groups

### 🏥 Health-Focused Recommendations
- **Activity guidance** based on current conditions
- **Sensitive group warnings** (children, elderly, asthmatics)
- **Protective measures** for poor air quality days
- **Time-of-day recommendations** for outdoor activities

### 🌡️ Environmental Context Integration
- **Weather impact explanations** on air quality
- **Seasonal pattern insights** when available
- **Geographic context** for pollution sources
- **Real-time alert integration** when applicable

## Error Handling and Fallbacks

### Graceful Degradation
1. **API failures**: Falls back to direct air quality agent call
2. **Location extraction errors**: Uses general location or user-specified fallback
3. **Geocoding failures**: Continues with city-based queries
4. **Weather context unavailable**: Provides air quality data without weather integration

### Robust Error Recovery
```python
def _fallback_air_quality_call(query: str) -> dict:
    """Fallback to direct air quality agent call if enhanced routing fails"""
```

## Configuration and Setup

### Required Environment Variables
```bash
GOOGLE_API_KEY=your_gemini_api_key  # For LLM analysis and response generation
```

### Agent Dependencies
- **A2A Air Quality Agent**: Must be running and accessible
- **A2A Geocoding Agent**: Must be running and accessible  
- **A2A Weather Agent**: Must be running and accessible
- **MCP Server**: Must be running on configured port (default: 8001)

### Integration Points
```python
# In adk_orchestrator.py
from a2a_weather_agent import WeatherA2AApp
from a2a_air_quality_agent import AirQualityA2AApp  
from a2a_geocoding_agent import GeocodingA2AApp

# Initialize agents
a2a_weather_app = WeatherA2AApp()
a2a_air_quality_app = AirQualityA2AApp()
a2a_geocoding_app = GeocodingA2AApp()
```

## Testing and Validation

### Test Coverage
- **Location extraction accuracy** across different query types
- **Multi-agent coordination** and data flow
- **Response quality** and comprehensiveness
- **Error handling** and fallback mechanisms
- **Performance** under various load conditions

### Test Script Usage
```bash
# Run comprehensive test suite
python test_enhanced_air_quality_routing.py

# Test specific functionality
python -c "from adk_orchestrator import route_to_air_quality_agent; print(route_to_air_quality_agent('Air quality in San Francisco'))"
```

## Benefits of Enhanced Routing

### For Users
- **Single query** gets comprehensive environmental information
- **Natural language** support for location specification
- **Health-focused** guidance tailored to conditions
- **Contextual understanding** of environmental factors

### For System
- **Intelligent agent coordination** reduces redundant calls
- **Contextual data passing** improves accuracy
- **LLM enhancement** provides better user experience
- **Modular architecture** allows easy extension and modification

### For Developers
- **Clear separation of concerns** between agents
- **Robust error handling** prevents system failures
- **Comprehensive logging** for debugging and monitoring
- **Standardized A2A protocol** for agent communication

## Future Enhancements

### Planned Features
- **Historical trend integration** with Historical Trends Agent
- **Pollution source identification** using geographic data
- **Personalized health recommendations** based on user profiles
- **Multi-language support** for global deployment

### Scalability Improvements
- **Caching layer** for frequently requested locations
- **Batch processing** for multiple location queries
- **Load balancing** across multiple agent instances
- **Real-time data streaming** for live updates

## Conclusion

The Enhanced Air Quality Routing system represents a significant advancement in environmental data orchestration, providing users with comprehensive, contextual, and health-focused air quality information through intelligent multi-agent coordination and LLM-enhanced response generation.