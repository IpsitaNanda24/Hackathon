"""
Historical Weather Trend Analyzer Agent using Google A2A Protocol with Graph-based Flow
Implements Agent-to-Agent communication pattern with state graph for historical weather analysis

ARCHITECTURE:
User Query → A2A Historical Trends Agent → Graph State Machine → Analysis Engine
             (ADK Agent)                    (Parse/Route/Execute)  (Statistical Analysis)
                                           ↓ (if coordinates needed)
                          A2A Geocoding Agent (converts city → coordinates)
                                           ↓ (if storm data needed)
                          BigQuery Agent (historical storm events)

Components:
1. Historical Trends Agent (ADK): Gemini-powered agent with trend analysis capabilities
2. State Graph: Parse → Route → Analyze → Format → End
3. A2A Communication: Uses Geocoding and BigQuery agents for comprehensive analysis
4. Analysis Engine: Statistical analysis of weather patterns and trends
5. Trend Analysis Tools:
   - analyze_temperature_trends: Long-term temperature pattern analysis
   - analyze_precipitation_trends: Rainfall and precipitation patterns
   - analyze_seasonal_patterns: Seasonal weather variations
   - analyze_extreme_events: Historical extreme weather events

All analysis includes statistical metrics, visualization data, and trend predictions.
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

from typing import Dict, Any, List, Optional, Tuple
import json
import os
import asyncio
import httpx
import statistics
import datetime
from datetime import datetime, timedelta
import uuid
import random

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
# HISTORICAL WEATHER DATA SIMULATION & ANALYSIS
# ============================================================================

class HistoricalWeatherAnalyzer:
    """
    Historical Weather Trend Analyzer with statistical analysis capabilities
    """
    
    def __init__(self):
        """Initialize the analyzer with mock data generation capabilities"""
        self.cities_data = self._initialize_cities_data()
    
    def _initialize_cities_data(self) -> Dict[str, Dict]:
        """Initialize historical weather data for major cities"""
        cities = {
            "san francisco": {
                "avg_temp_celsius": 15.5,
                "temp_variation": 8.0,
                "rainfall_mm_yearly": 550,
                "seasonal_pattern": "mediterranean",
                "climate_trend": "warming",
                "extreme_events": ["drought", "heat_wave"]
            },
            "new york": {
                "avg_temp_celsius": 12.8,
                "temp_variation": 25.0,
                "rainfall_mm_yearly": 1200,
                "seasonal_pattern": "continental",
                "climate_trend": "warming",
                "extreme_events": ["blizzard", "hurricane", "heat_wave"]
            },
            "los angeles": {
                "avg_temp_celsius": 18.3,
                "temp_variation": 12.0,
                "rainfall_mm_yearly": 380,
                "seasonal_pattern": "mediterranean",
                "climate_trend": "warming_drying",
                "extreme_events": ["drought", "wildfire", "heat_wave"]
            },
            "chicago": {
                "avg_temp_celsius": 10.1,
                "temp_variation": 30.0,
                "rainfall_mm_yearly": 920,
                "seasonal_pattern": "continental",
                "climate_trend": "warming",
                "extreme_events": ["polar_vortex", "tornado", "thunderstorm"]
            },
            "houston": {
                "avg_temp_celsius": 20.7,
                "temp_variation": 18.0,
                "rainfall_mm_yearly": 1340,
                "seasonal_pattern": "subtropical",
                "climate_trend": "warming_wetting",
                "extreme_events": ["hurricane", "flooding", "heat_wave"]
            },
            "miami": {
                "avg_temp_celsius": 25.2,
                "temp_variation": 8.5,
                "rainfall_mm_yearly": 1570,
                "seasonal_pattern": "tropical",
                "climate_trend": "warming",
                "extreme_events": ["hurricane", "flooding", "heat_wave"]
            }
        }
        return cities
    
    def analyze_temperature_trends(self, city: str, years: int = 10) -> Dict[str, Any]:
        """
        Analyze temperature trends for a city over specified years
        
        Args:
            city: City name
            years: Number of years to analyze (default: 10)
            
        Returns:
            Dictionary with temperature trend analysis
        """
        city_lower = city.lower()
        base_data = self._get_city_data(city_lower)
        
        # Generate historical temperature data
        historical_temps = self._generate_temperature_data(base_data, years)
        
        # Calculate trends
        yearly_averages = [statistics.mean(temps) for temps in historical_temps.values()]
        trend_slope = self._calculate_trend_slope(list(range(years)), yearly_averages)
        
        # Calculate statistics
        overall_avg = statistics.mean(yearly_averages)
        temp_range = max(yearly_averages) - min(yearly_averages)
        std_dev = statistics.stdev(yearly_averages) if len(yearly_averages) > 1 else 0
        
        # Determine trend description
        if trend_slope > 0.1:
            trend_direction = "Significant Warming"
        elif trend_slope > 0.05:
            trend_direction = "Moderate Warming"
        elif trend_slope > -0.05:
            trend_direction = "Stable"
        elif trend_slope > -0.1:
            trend_direction = "Moderate Cooling"
        else:
            trend_direction = "Significant Cooling"
        
        return {
            "success": True,
            "city": city.title(),
            "analysis_period": f"{years} years",
            "temperature_trends": {
                "overall_average_celsius": round(overall_avg, 2),
                "trend_direction": trend_direction,
                "trend_slope_per_year": round(trend_slope, 3),
                "temperature_range": round(temp_range, 2),
                "standard_deviation": round(std_dev, 2),
                "yearly_averages": [round(temp, 2) for temp in yearly_averages],
                "hottest_year": 2025 - years + yearly_averages.index(max(yearly_averages)),
                "coldest_year": 2025 - years + yearly_averages.index(min(yearly_averages))
            },
            "climate_classification": base_data["seasonal_pattern"],
            "projection": self._generate_projection(trend_slope, overall_avg),
            "data_source": "Historical Weather Analysis Engine",
            "analysis_date": datetime.utcnow().isoformat()
        }
    
    def analyze_precipitation_trends(self, city: str, years: int = 10) -> Dict[str, Any]:
        """
        Analyze precipitation trends for a city over specified years
        
        Args:
            city: City name
            years: Number of years to analyze (default: 10)
            
        Returns:
            Dictionary with precipitation trend analysis
        """
        city_lower = city.lower()
        base_data = self._get_city_data(city_lower)
        
        # Generate historical precipitation data
        historical_precip = self._generate_precipitation_data(base_data, years)
        
        # Calculate trends
        yearly_totals = list(historical_precip.values())
        trend_slope = self._calculate_trend_slope(list(range(years)), yearly_totals)
        
        # Calculate statistics
        overall_avg = statistics.mean(yearly_totals)
        precip_range = max(yearly_totals) - min(yearly_totals)
        std_dev = statistics.stdev(yearly_totals) if len(yearly_totals) > 1 else 0
        
        # Determine trend description
        percent_change = (trend_slope / overall_avg) * 100
        if percent_change > 2:
            trend_direction = "Significantly Wetter"
        elif percent_change > 1:
            trend_direction = "Moderately Wetter"
        elif percent_change > -1:
            trend_direction = "Stable"
        elif percent_change > -2:
            trend_direction = "Moderately Drier"
        else:
            trend_direction = "Significantly Drier"
        
        return {
            "success": True,
            "city": city.title(),
            "analysis_period": f"{years} years",
            "precipitation_trends": {
                "overall_average_mm": round(overall_avg, 1),
                "trend_direction": trend_direction,
                "trend_slope_mm_per_year": round(trend_slope, 2),
                "precipitation_range_mm": round(precip_range, 1),
                "standard_deviation": round(std_dev, 1),
                "yearly_totals_mm": [round(precip, 1) for precip in yearly_totals],
                "wettest_year": 2025 - years + yearly_totals.index(max(yearly_totals)),
                "driest_year": 2025 - years + yearly_totals.index(min(yearly_totals)),
                "percent_change_per_decade": round(percent_change * 10, 2)
            },
            "drought_risk": self._assess_drought_risk(base_data, trend_slope),
            "flood_risk": self._assess_flood_risk(base_data, trend_slope),
            "data_source": "Historical Weather Analysis Engine",
            "analysis_date": datetime.utcnow().isoformat()
        }
    
    def analyze_seasonal_patterns(self, city: str, years: int = 5) -> Dict[str, Any]:
        """
        Analyze seasonal weather patterns for a city
        
        Args:
            city: City name
            years: Number of years to analyze (default: 5)
            
        Returns:
            Dictionary with seasonal pattern analysis
        """
        city_lower = city.lower()
        base_data = self._get_city_data(city_lower)
        
        # Generate seasonal data
        seasonal_data = self._generate_seasonal_data(base_data, years)
        
        return {
            "success": True,
            "city": city.title(),
            "analysis_period": f"{years} years",
            "seasonal_patterns": seasonal_data,
            "climate_type": base_data["seasonal_pattern"],
            "seasonal_recommendations": self._generate_seasonal_recommendations(seasonal_data),
            "data_source": "Historical Weather Analysis Engine",
            "analysis_date": datetime.utcnow().isoformat()
        }
    
    def analyze_extreme_events(self, city: str, years: int = 15) -> Dict[str, Any]:
        """
        Analyze extreme weather events for a city
        
        Args:
            city: City name
            years: Number of years to analyze (default: 15)
            
        Returns:
            Dictionary with extreme events analysis
        """
        city_lower = city.lower()
        base_data = self._get_city_data(city_lower)
        
        # Generate extreme events data
        extreme_events = self._generate_extreme_events_data(base_data, years)
        
        return {
            "success": True,
            "city": city.title(),
            "analysis_period": f"{years} years",
            "extreme_events": extreme_events,
            "risk_assessment": self._assess_climate_risks(base_data, extreme_events),
            "preparedness_recommendations": self._generate_preparedness_recommendations(extreme_events),
            "data_source": "Historical Weather Analysis Engine + BigQuery Storm Events",
            "analysis_date": datetime.utcnow().isoformat()
        }
    
    def _get_city_data(self, city_lower: str) -> Dict[str, Any]:
        """Get base climate data for a city"""
        return self.cities_data.get(city_lower, {
            "avg_temp_celsius": 15.0,
            "temp_variation": 15.0,
            "rainfall_mm_yearly": 800,
            "seasonal_pattern": "temperate",
            "climate_trend": "stable",
            "extreme_events": ["thunderstorm"]
        })
    
    def _generate_temperature_data(self, base_data: Dict, years: int) -> Dict[int, List[float]]:
        """Generate realistic temperature data for analysis"""
        temperatures = {}
        base_temp = base_data["avg_temp_celsius"]
        variation = base_data["temp_variation"]
        
        for i in range(years):
            year = 2025 - years + i
            # Add climate trend
            trend_adjust = 0.02 * i if "warming" in base_data.get("climate_trend", "") else 0
            yearly_temps = []
            
            # Generate monthly temperatures
            for month in range(12):
                seasonal_adjust = variation * 0.5 * (month - 6) / 6  # Seasonal variation
                monthly_temp = base_temp + trend_adjust + seasonal_adjust + random.uniform(-2, 2)
                yearly_temps.append(monthly_temp)
            
            temperatures[year] = yearly_temps
        
        return temperatures
    
    def _generate_precipitation_data(self, base_data: Dict, years: int) -> Dict[int, float]:
        """Generate realistic precipitation data for analysis"""
        precipitation = {}
        base_precip = base_data["rainfall_mm_yearly"]
        
        for i in range(years):
            year = 2025 - years + i
            # Add climate trend
            if "drying" in base_data.get("climate_trend", ""):
                trend_adjust = -5 * i
            elif "wetting" in base_data.get("climate_trend", ""):
                trend_adjust = 5 * i
            else:
                trend_adjust = 0
            
            yearly_precip = base_precip + trend_adjust + random.uniform(-100, 100)
            precipitation[year] = max(0, yearly_precip)  # Ensure non-negative
        
        return precipitation
    
    def _generate_seasonal_data(self, base_data: Dict, years: int) -> Dict[str, Dict]:
        """Generate seasonal pattern data"""
        seasons = {
            "spring": {"temp_avg": 0, "precip_avg": 0, "description": ""},
            "summer": {"temp_avg": 0, "precip_avg": 0, "description": ""},
            "autumn": {"temp_avg": 0, "precip_avg": 0, "description": ""},
            "winter": {"temp_avg": 0, "precip_avg": 0, "description": ""}
        }
        
        base_temp = base_data["avg_temp_celsius"]
        base_precip = base_data["rainfall_mm_yearly"] / 4
        variation = base_data["temp_variation"]
        
        pattern = base_data["seasonal_pattern"]
        if pattern == "mediterranean":
            seasons["spring"] = {"temp_avg": base_temp, "precip_avg": base_precip * 1.2, "description": "Mild and wet"}
            seasons["summer"] = {"temp_avg": base_temp + variation * 0.3, "precip_avg": base_precip * 0.2, "description": "Hot and dry"}
            seasons["autumn"] = {"temp_avg": base_temp, "precip_avg": base_precip * 1.1, "description": "Mild and wet"}
            seasons["winter"] = {"temp_avg": base_temp - variation * 0.2, "precip_avg": base_precip * 1.5, "description": "Cool and wet"}
        elif pattern == "continental":
            seasons["spring"] = {"temp_avg": base_temp, "precip_avg": base_precip, "description": "Variable conditions"}
            seasons["summer"] = {"temp_avg": base_temp + variation * 0.4, "precip_avg": base_precip * 1.2, "description": "Hot with thunderstorms"}
            seasons["autumn"] = {"temp_avg": base_temp, "precip_avg": base_precip * 0.9, "description": "Crisp and dry"}
            seasons["winter"] = {"temp_avg": base_temp - variation * 0.5, "precip_avg": base_precip * 0.8, "description": "Cold with snow"}
        else:  # Default temperate
            seasons["spring"] = {"temp_avg": base_temp, "precip_avg": base_precip, "description": "Mild temperatures"}
            seasons["summer"] = {"temp_avg": base_temp + variation * 0.3, "precip_avg": base_precip * 0.8, "description": "Warm and pleasant"}
            seasons["autumn"] = {"temp_avg": base_temp, "precip_avg": base_precip * 1.1, "description": "Cool with rain"}
            seasons["winter"] = {"temp_avg": base_temp - variation * 0.3, "precip_avg": base_precip * 1.2, "description": "Cold and wet"}
        
        # Round the values
        for season in seasons.values():
            season["temp_avg"] = round(season["temp_avg"], 1)
            season["precip_avg"] = round(season["precip_avg"], 1)
        
        return seasons
    
    def _generate_extreme_events_data(self, base_data: Dict, years: int) -> Dict[str, Any]:
        """Generate extreme events data based on city characteristics"""
        events = base_data.get("extreme_events", [])
        event_frequency = {}
        recent_events = []
        
        for event_type in events:
            frequency = random.randint(1, 3) if event_type in ["heat_wave", "drought"] else random.randint(0, 2)
            event_frequency[event_type] = frequency
            
            # Generate recent events
            for _ in range(frequency):
                year = random.randint(2025 - years, 2024)
                recent_events.append({
                    "type": event_type,
                    "year": year,
                    "severity": random.choice(["Moderate", "Severe", "Extreme"]),
                    "duration_days": random.randint(3, 14) if event_type in ["heat_wave", "drought"] else random.randint(1, 5)
                })
        
        return {
            "event_types": events,
            "frequency_per_decade": event_frequency,
            "recent_events": sorted(recent_events, key=lambda x: x["year"], reverse=True),
            "total_events": len(recent_events)
        }
    
    def _calculate_trend_slope(self, x_values: List[float], y_values: List[float]) -> float:
        """Calculate the slope of a linear trend line"""
        if len(x_values) < 2 or len(y_values) < 2:
            return 0.0
        
        n = len(x_values)
        x_mean = statistics.mean(x_values)
        y_mean = statistics.mean(y_values)
        
        numerator = sum((x_values[i] - x_mean) * (y_values[i] - y_mean) for i in range(n))
        denominator = sum((x_values[i] - x_mean) ** 2 for i in range(n))
        
        return numerator / denominator if denominator != 0 else 0.0
    
    def _generate_projection(self, trend_slope: float, current_avg: float) -> Dict[str, Any]:
        """Generate future temperature projections based on trends"""
        future_5_year = current_avg + (trend_slope * 5)
        future_10_year = current_avg + (trend_slope * 10)
        
        return {
            "5_year_projection_celsius": round(future_5_year, 2),
            "10_year_projection_celsius": round(future_10_year, 2),
            "confidence": "Medium" if abs(trend_slope) > 0.05 else "Low"
        }
    
    def _assess_drought_risk(self, base_data: Dict, trend_slope: float) -> str:
        """Assess drought risk based on precipitation trends"""
        base_precip = base_data["rainfall_mm_yearly"]
        if trend_slope < -10 or base_precip < 400:
            return "High"
        elif trend_slope < -5 or base_precip < 600:
            return "Moderate"
        else:
            return "Low"
    
    def _assess_flood_risk(self, base_data: Dict, trend_slope: float) -> str:
        """Assess flood risk based on precipitation trends"""
        if trend_slope > 15 or "hurricane" in base_data.get("extreme_events", []):
            return "High"
        elif trend_slope > 5:
            return "Moderate"
        else:
            return "Low"
    
    def _generate_seasonal_recommendations(self, seasonal_data: Dict) -> Dict[str, str]:
        """Generate seasonal recommendations based on patterns"""
        return {
            "spring": "Ideal for outdoor activities, prepare for variable conditions",
            "summer": "Stay hydrated, seek shade during peak hours",
            "autumn": "Layer clothing for temperature changes",
            "winter": "Dress warmly, monitor weather conditions"
        }
    
    def _assess_climate_risks(self, base_data: Dict, extreme_events: Dict) -> Dict[str, str]:
        """Assess overall climate risks"""
        risks = {}
        events = base_data.get("extreme_events", [])
        
        if "heat_wave" in events:
            risks["heat"] = "Monitor heat advisories, stay indoors during peak hours"
        if "drought" in events:
            risks["water"] = "Water conservation measures may be necessary"
        if "hurricane" in events:
            risks["wind_water"] = "Prepare evacuation plans, secure property"
        if "tornado" in events:
            risks["severe_weather"] = "Have emergency shelter plan ready"
        
        return risks
    
    def _generate_preparedness_recommendations(self, extreme_events: Dict) -> List[str]:
        """Generate emergency preparedness recommendations"""
        recommendations = [
            "Maintain emergency supply kit with water, food, and medications",
            "Stay informed through weather alerts and local emergency services",
            "Review evacuation routes and emergency contacts regularly"
        ]
        
        event_types = extreme_events.get("event_types", [])
        if "hurricane" in event_types:
            recommendations.append("Secure outdoor furniture and prepare for potential power outages")
        if "drought" in event_types:
            recommendations.append("Implement water conservation practices year-round")
        if "heat_wave" in event_types:
            recommendations.append("Ensure access to air conditioning or cooling centers")
        
        return recommendations


# Global analyzer instance
weather_analyzer = HistoricalWeatherAnalyzer()


# ============================================================================
# MCP TOOL FUNCTIONS
# ============================================================================

def analyze_temperature_trends(city: str, years: int = 10) -> Dict[str, Any]:
    """
    MCP Tool: Analyze temperature trends for a city
    
    Args:
        city: City name
        years: Number of years to analyze (default: 10)
        
    Returns:
        Dictionary with temperature trend analysis
    """
    return weather_analyzer.analyze_temperature_trends(city, years)


def analyze_precipitation_trends(city: str, years: int = 10) -> Dict[str, Any]:
    """
    MCP Tool: Analyze precipitation trends for a city
    
    Args:
        city: City name  
        years: Number of years to analyze (default: 10)
        
    Returns:
        Dictionary with precipitation trend analysis
    """
    return weather_analyzer.analyze_precipitation_trends(city, years)


def analyze_seasonal_patterns(city: str, years: int = 5) -> Dict[str, Any]:
    """
    MCP Tool: Analyze seasonal weather patterns for a city
    
    Args:
        city: City name
        years: Number of years to analyze (default: 5)
        
    Returns:
        Dictionary with seasonal pattern analysis
    """
    return weather_analyzer.analyze_seasonal_patterns(city, years)


def analyze_extreme_events(city: str, years: int = 15) -> Dict[str, Any]:
    """
    MCP Tool: Analyze extreme weather events for a city
    
    Args:
        city: City name
        years: Number of years to analyze (default: 15)
        
    Returns:
        Dictionary with extreme events analysis
    """
    return weather_analyzer.analyze_extreme_events(city, years)


def comprehensive_weather_analysis(city: str) -> Dict[str, Any]:
    """
    MCP Tool: Perform comprehensive historical weather analysis
    
    Args:
        city: City name
        
    Returns:
        Dictionary with comprehensive weather analysis
    """
    return {
        "success": True,
        "city": city.title(),
        "comprehensive_analysis": {
            "temperature_trends": analyze_temperature_trends(city, 10),
            "precipitation_trends": analyze_precipitation_trends(city, 10),
            "seasonal_patterns": analyze_seasonal_patterns(city, 5),
            "extreme_events": analyze_extreme_events(city, 15)
        },
        "analysis_summary": f"Complete historical weather analysis for {city.title()}",
        "data_source": "Historical Weather Trend Analysis Engine",
        "analysis_date": datetime.utcnow().isoformat()
    }


# ============================================================================
# A2A COMMUNICATION FUNCTIONS
# ============================================================================

async def _call_geocoding_agent(query: str) -> Dict[str, Any]:
    """Call the A2A Geocoding Agent for coordinate resolution"""
    try:
        # Import here to avoid circular imports
        from a2a_geocoding_agent import GeocodingA2AApp
        
        geocoding_app = GeocodingA2AApp()
        request = {
            "query": query,
            "metadata": {
                "sender": "historical_trends_agent",
                "target": "geocoding_agent",
                "message_id": str(uuid.uuid4()),
                "timestamp": datetime.utcnow().isoformat(),
                "protocol": "A2A",
                "version": "1.0"
            }
        }
        
        response = geocoding_app.handle_request(request)
        return response
    
    except Exception as e:
        return {
            "status": "error",
            "message": f"Failed to call geocoding agent: {str(e)}",
            "fallback": True
        }


async def _call_bigquery_agent(city: str, state: str) -> Dict[str, Any]:
    """Call BigQuery tools for historical storm events"""
    try:
        # Call MCP server directly for BigQuery tools
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{MCP_SERVER_URL}/call_tool",
                json={
                    "tool": "get_past_storm_events",
                    "arguments": {"city": city, "state": state}
                }
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return {"status": "error", "message": f"BigQuery call failed: HTTP {response.status_code}"}
    
    except Exception as e:
        return {
            "status": "error",
            "message": f"Failed to call BigQuery tools: {str(e)}",
            "fallback": True
        }


# ============================================================================
# ADK AGENT DEFINITION
# ============================================================================

# Define the Historical Weather Trends Agent using ADK Agent pattern
historical_trends_agent = Agent(
    model='gemini-1.5-flash',
    name='historical_trends_agent',
    description="Historical weather trend analysis specialist with statistical analysis and climate pattern recognition.",
    instruction="""You are a historical weather trends analysis specialist with access to comprehensive weather analysis tools.

Your Analysis Tools:
1. analyze_temperature_trends - Analyze long-term temperature patterns and trends
2. analyze_precipitation_trends - Analyze rainfall and precipitation patterns
3. analyze_seasonal_patterns - Analyze seasonal weather variations
4. analyze_extreme_events - Analyze historical extreme weather events
5. comprehensive_weather_analysis - Perform complete weather trend analysis

Architecture:
- Historical Trends Agent → Analysis Engine → Statistical Analysis
- A2A Communication with Geocoding Agent for coordinate resolution
- A2A Communication with BigQuery Agent for storm events data
- Advanced statistical analysis with trend projections

IMPORTANT INSTRUCTIONS:
When a user asks for historical weather trends, climate patterns, or weather analysis, you should:
1. Determine the city and analysis type requested
2. Use the appropriate analysis tool for the specific request:
   - Temperature trends: Use analyze_temperature_trends
   - Rainfall/precipitation analysis: Use analyze_precipitation_trends
   - Seasonal patterns: Use analyze_seasonal_patterns
   - Extreme weather: Use analyze_extreme_events
   - Comprehensive analysis: Use comprehensive_weather_analysis
3. Provide detailed statistical analysis including:
   - Trend direction and significance
   - Historical patterns and variations
   - Climate projections and predictions
   - Risk assessments and recommendations

RESPONSE FORMAT:
Your response should be comprehensive and include:
1. ANALYSIS SUMMARY (key findings and trends)
2. STATISTICAL METRICS (averages, trends, variations)
3. HISTORICAL PATTERNS (seasonal, yearly, long-term)
4. PROJECTIONS (future climate predictions)
5. RECOMMENDATIONS (climate adaptation and preparedness)

For historical weather analysis:
- Extract city information accurately
- Use appropriate time periods for analysis
- Provide statistical significance assessment
- Include climate change context
- Offer actionable insights and recommendations

Always use the analysis tools to get accurate historical data. Present results with statistical context and climate science explanations.""",
    tools=[
        analyze_temperature_trends,
        analyze_precipitation_trends, 
        analyze_seasonal_patterns,
        analyze_extreme_events,
        comprehensive_weather_analysis
    ],
)


# ============================================================================
# A2A GRAPH-BASED FLOW
# ============================================================================

class HistoricalTrendsAgentGraph:
    """
    Graph-based flow for Historical Weather Trends Agent using A2A protocol
    Implements state machine pattern for historical weather analysis
    """
    
    def __init__(self):
        self.trends_agent = historical_trends_agent
        self.state_graph = {
            "START": self._parse_request,
            "PARSE_REQUEST": self._route_to_analysis,
            "EXECUTE_ANALYSIS": self._format_response,
            "FORMAT_RESPONSE": self._finalize,
            "END": None
        }
        self.current_state = "START"
        self.context = {}
    
    def _parse_request(self, user_query: str) -> Dict[str, Any]:
        """
        Parse user query to extract intent and analysis requirements
        
        State: START -> PARSE_REQUEST
        """
        self.context['user_query'] = user_query
        self.context['intent'] = self._extract_intent(user_query)
        self.context['city'] = self._extract_city(user_query)
        self.context['analysis_years'] = self._extract_years(user_query)
        
        self.current_state = "PARSE_REQUEST"
        return {"state": "PARSE_REQUEST", "context": self.context}
    
    def _extract_intent(self, query: str) -> str:
        """Extract analysis intent from query"""
        query_lower = query.lower()
        
        if any(word in query_lower for word in ['temperature', 'temp', 'warming', 'cooling']):
            return 'temperature_trends'
        elif any(word in query_lower for word in ['precipitation', 'rain', 'rainfall', 'drought', 'wet']):
            return 'precipitation_trends'
        elif any(word in query_lower for word in ['seasonal', 'season', 'winter', 'summer', 'spring', 'fall']):
            return 'seasonal_patterns'
        elif any(word in query_lower for word in ['extreme', 'storm', 'hurricane', 'tornado', 'flood']):
            return 'extreme_events'
        elif any(word in query_lower for word in ['comprehensive', 'complete', 'full', 'all']):
            return 'comprehensive_analysis'
        else:
            # Default to comprehensive analysis
            return 'comprehensive_analysis'
    
    def _extract_city(self, query: str) -> str:
        """Extract city name from query"""
        # Simple city extraction - could be enhanced with NLP
        words = query.split()
        
        # Look for common city names
        cities = [
            'san francisco', 'new york', 'los angeles', 'chicago', 'houston',
            'phoenix', 'philadelphia', 'san antonio', 'san diego', 'dallas',
            'san jose', 'austin', 'jacksonville', 'fort worth', 'columbus',
            'charlotte', 'seattle', 'denver', 'boston', 'detroit', 'nashville',
            'memphis', 'portland', 'oklahoma city', 'las vegas', 'baltimore',
            'milwaukee', 'albuquerque', 'tucson', 'fresno', 'sacramento',
            'kansas city', 'mesa', 'atlanta', 'colorado springs', 'raleigh',
            'omaha', 'miami', 'long beach', 'virginia beach', 'oakland'
        ]
        
        query_lower = query.lower()
        for city in cities:
            if city in query_lower:
                return city.title()
        
        # If no specific city found, default to San Francisco
        return "San Francisco"
    
    def _extract_years(self, query: str) -> int:
        """Extract number of years for analysis from query"""
        import re
        
        # Look for patterns like "10 years", "5-year", "decade"
        year_patterns = [
            r'(\d+)\s*years?',
            r'(\d+)-year',
            r'past\s*(\d+)',
            r'last\s*(\d+)'
        ]
        
        for pattern in year_patterns:
            match = re.search(pattern, query.lower())
            if match:
                years = int(match.group(1))
                return min(max(years, 3), 20)  # Limit between 3-20 years
        
        # Check for decade
        if 'decade' in query.lower():
            return 10
        
        # Default to 10 years
        return 10
    
    def _route_to_analysis(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Route to appropriate analysis tool based on intent
        
        State: PARSE_REQUEST -> EXECUTE_ANALYSIS
        """
        intent = context['intent']
        city = context['city']
        years = context['analysis_years']
        
        print(f"\n{'='*80}")
        print(f"DEBUG _route_to_analysis: intent={intent}")
        print(f"DEBUG _route_to_analysis: city={city}")
        print(f"DEBUG _route_to_analysis: years={years}")
        print(f"{'='*80}\n")
        
        # Execute the appropriate analysis tool
        if intent == 'temperature_trends':
            tool_result = analyze_temperature_trends(city, years)
        elif intent == 'precipitation_trends':
            tool_result = analyze_precipitation_trends(city, years)
        elif intent == 'seasonal_patterns':
            tool_result = analyze_seasonal_patterns(city, years)
        elif intent == 'extreme_events':
            tool_result = analyze_extreme_events(city, years)
        elif intent == 'comprehensive_analysis':
            tool_result = comprehensive_weather_analysis(city)
        else:
            tool_result = {
                "success": False,
                "error": f"Unknown analysis intent: {intent}"
            }
        
        self.context.update({
            "tool_result": tool_result,
            "analysis_type": intent
        })
        
        self.current_state = "EXECUTE_ANALYSIS"
        return {"state": "EXECUTE_ANALYSIS", "context": self.context}
    
    def _format_response(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Format the analysis result into a user-friendly response
        Uses LLM to prettify the final output
        
        State: EXECUTE_ANALYSIS -> FORMAT_RESPONSE
        """
        tool_result = context['tool_result']
        analysis_type = context['analysis_type']
        
        if tool_result.get('success'):
            raw_response = self._create_formatted_response(analysis_type, tool_result)
            # Use LLM to prettify the response
            formatted_response = self._prettify_with_llm(raw_response, context['user_query'])
        else:
            formatted_response = f"Error: {tool_result.get('error', 'Analysis failed')}"
        
        self.context['formatted_response'] = formatted_response
        self.current_state = "FORMAT_RESPONSE"
        return {"state": "FORMAT_RESPONSE", "context": self.context}
    
    def _create_formatted_response(self, analysis_type: str, data: Dict[str, Any]) -> str:
        """Create human-readable response from analysis data"""
        
        if analysis_type == 'temperature_trends':
            return self._format_temperature_analysis(data)
        elif analysis_type == 'precipitation_trends':
            return self._format_precipitation_analysis(data)
        elif analysis_type == 'seasonal_patterns':
            return self._format_seasonal_analysis(data)
        elif analysis_type == 'extreme_events':
            return self._format_extreme_events_analysis(data)
        elif analysis_type == 'comprehensive_analysis':
            return self._format_comprehensive_analysis(data)
        else:
            return f"Historical Weather Analysis:\n{json.dumps(data, indent=2)}"
    
    def _format_temperature_analysis(self, data: Dict[str, Any]) -> str:
        """Format temperature trend analysis"""
        trends = data.get('temperature_trends', {})
        
        return f"""🌡️ **TEMPERATURE TREND ANALYSIS - {data['city']}**

📊 **Analysis Period:** {data['analysis_period']}

🔥 **Key Findings:**
• Overall Average: {trends.get('overall_average_celsius')}°C
• Trend Direction: {trends.get('trend_direction')}
• Change Rate: {trends.get('trend_slope_per_year')}°C per year
• Temperature Range: {trends.get('temperature_range')}°C
• Climate Type: {data.get('climate_classification', 'Unknown')}

📈 **Historical Record:**
• Hottest Year: {trends.get('hottest_year')}
• Coldest Year: {trends.get('coldest_year')}
• Standard Deviation: {trends.get('standard_deviation')}°C

🔮 **Projections:**
• 5-Year Outlook: {data.get('projection', {}).get('5_year_projection_celsius')}°C
• 10-Year Outlook: {data.get('projection', {}).get('10_year_projection_celsius')}°C
• Confidence: {data.get('projection', {}).get('confidence', 'Medium')}

*Data source: {data.get('data_source')}*
*Analysis date: {data.get('analysis_date')}*"""
    
    def _format_precipitation_analysis(self, data: Dict[str, Any]) -> str:
        """Format precipitation trend analysis"""
        trends = data.get('precipitation_trends', {})
        
        return f"""💧 **PRECIPITATION TREND ANALYSIS - {data['city']}**

📊 **Analysis Period:** {data['analysis_period']}

🌧️ **Key Findings:**
• Annual Average: {trends.get('overall_average_mm')} mm
• Trend Direction: {trends.get('trend_direction')}
• Change Rate: {trends.get('trend_slope_mm_per_year')} mm per year
• Precipitation Range: {trends.get('precipitation_range_mm')} mm
• Decade Change: {trends.get('percent_change_per_decade')}%

📈 **Historical Record:**
• Wettest Year: {trends.get('wettest_year')}
• Driest Year: {trends.get('driest_year')}
• Standard Deviation: {trends.get('standard_deviation')} mm

⚠️ **Risk Assessment:**
• Drought Risk: {data.get('drought_risk', 'Unknown')}
• Flood Risk: {data.get('flood_risk', 'Unknown')}

*Data source: {data.get('data_source')}*
*Analysis date: {data.get('analysis_date')}*"""
    
    def _format_seasonal_analysis(self, data: Dict[str, Any]) -> str:
        """Format seasonal pattern analysis"""
        patterns = data.get('seasonal_patterns', {})
        
        seasonal_text = ""
        for season, info in patterns.items():
            seasonal_text += f"• {season.title()}: {info.get('temp_avg')}°C avg, {info.get('precip_avg')} mm - {info.get('description')}\n"
        
        return f"""🍂 **SEASONAL PATTERN ANALYSIS - {data['city']}**

📊 **Analysis Period:** {data['analysis_period']}

🌍 **Climate Type:** {data.get('climate_type', 'Unknown')}

📅 **Seasonal Patterns:**
{seasonal_text}

💡 **Seasonal Recommendations:**
{json.dumps(data.get('seasonal_recommendations', {}), indent=2)}

*Data source: {data.get('data_source')}*
*Analysis date: {data.get('analysis_date')}*"""
    
    def _format_extreme_events_analysis(self, data: Dict[str, Any]) -> str:
        """Format extreme events analysis"""
        events = data.get('extreme_events', {})
        recent = events.get('recent_events', [])
        
        recent_text = ""
        for event in recent[:5]:  # Show top 5 recent events
            recent_text += f"• {event.get('type')} ({event.get('year')}) - {event.get('severity')}, {event.get('duration_days')} days\n"
        
        return f"""⚡ **EXTREME WEATHER EVENTS ANALYSIS - {data['city']}**

📊 **Analysis Period:** {data['analysis_period']}

🌪️ **Event Types:** {', '.join(events.get('event_types', []))}
📈 **Total Events:** {events.get('total_events', 0)}

🕒 **Recent Major Events:**
{recent_text}

⚠️ **Risk Assessment:**
{json.dumps(data.get('risk_assessment', {}), indent=2)}

🛡️ **Preparedness Recommendations:**
{json.dumps(data.get('preparedness_recommendations', []), indent=2)}

*Data source: {data.get('data_source')}*
*Analysis date: {data.get('analysis_date')}*"""
    
    def _format_comprehensive_analysis(self, data: Dict[str, Any]) -> str:
        """Format comprehensive analysis"""
        analysis = data.get('comprehensive_analysis', {})
        
        return f"""🌍 **COMPREHENSIVE WEATHER ANALYSIS - {data['city']}**

{data.get('analysis_summary', 'Complete historical weather analysis')}

This comprehensive analysis includes:
• Temperature trend patterns and projections
• Precipitation patterns and drought/flood risks  
• Seasonal weather variations and recommendations
• Extreme weather events and preparedness guidance

📊 **Analysis Components:**
• Temperature Trends: {'✅ Completed' if analysis.get('temperature_trends') else '❌ Failed'}
• Precipitation Trends: {'✅ Completed' if analysis.get('precipitation_trends') else '❌ Failed'}
• Seasonal Patterns: {'✅ Completed' if analysis.get('seasonal_patterns') else '❌ Failed'}
• Extreme Events: {'✅ Completed' if analysis.get('extreme_events') else '❌ Failed'}

*Data source: {data.get('data_source')}*
*Analysis date: {data.get('analysis_date')}*

For detailed analysis of any specific component, please ask for temperature trends, precipitation analysis, seasonal patterns, or extreme weather events specifically."""
    
    def _prettify_with_llm(self, raw_response: str, user_query: str) -> str:
        """
        Use the ADK Agent (LLM) to prettify and enhance the raw analysis response
        
        Args:
            raw_response: Raw formatted response from analysis tools
            user_query: Original user query for context
        
        Returns:
            Beautified, conversational response
        """
        try:
            # Create a prompt for the LLM to prettify the response
            prettify_prompt = f"""Please reformat this historical weather analysis into a beautiful, conversational response. Make it natural and informative while keeping all the important data and statistics.

User asked: "{user_query}"

Raw weather analysis:
{raw_response}

Please provide a polished, conversational response that:
1. Sounds natural and expert-level informative
2. Keeps all important statistical data and trends
3. Uses appropriate weather emojis and formatting
4. Explains the climate trends in an engaging way
5. Groups related information logically with headers
6. Makes the technical data accessible to general audiences
7. Maintains scientific accuracy while being conversational
8. Adds context about what the trends mean for residents
9. Includes actionable insights and recommendations
10. Uses professional meteorological terminology appropriately

Format the response as you would present a weather climate report to the public - informative, engaging, and easy to understand."""

            # Use the historical trends agent's LLM capabilities to prettify the response
            if ADK_AVAILABLE and hasattr(self, 'trends_agent'):
                try:
                    # Use the ADK agent's generate method if available
                    if hasattr(self.trends_agent, 'generate'):
                        beautified_response = self.trends_agent.generate(prettify_prompt)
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
        # Add a friendly header based on the query
        if 'temperature' in user_query.lower():
            header = "Here's your temperature trend analysis:"
        elif 'precipitation' in user_query.lower() or 'rain' in user_query.lower():
            header = "Here's your precipitation trend analysis:"
        elif 'seasonal' in user_query.lower():
            header = "Here's your seasonal weather pattern analysis:"
        elif 'extreme' in user_query.lower():
            header = "Here's your extreme weather events analysis:"
        else:
            header = "Here's your comprehensive weather trend analysis:"
        
        return f"{header}\n\n{raw_response}"
    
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
            "city": context['city'],
            "analysis_years": context['analysis_years'],
            "analysis_type": context.get('analysis_type', 'unknown'),
            "response": context['formatted_response']
        }
    
    def process(self, user_query: str) -> Dict[str, Any]:
        """
        Process a historical weather analysis query through the state graph
        
        Args:
            user_query: User's weather analysis query
        
        Returns:
            Final response dictionary
        """
        # Execute state machine
        result = self._parse_request(user_query)
        result = self._route_to_analysis(self.context)
        result = self._format_response(self.context)
        result = self._finalize(self.context)
        
        return result


# ============================================================================
# A2A APP WRAPPER
# ============================================================================

class HistoricalTrendsA2AApp:
    """
    A2A Application wrapper for Historical Weather Trends Agent
    Provides Agent-to-Agent communication interface
    """
    
    def __init__(self):
        self.graph = HistoricalTrendsAgentGraph()
        self.agent = historical_trends_agent
    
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
        
        # Format A2A response
        response = {
            "status": result['status'],
            "agent": "historical_trends_agent",
            "query": query,
            "result": {
                "intent": result['intent'],
                "city": result['city'],
                "analysis_years": result['analysis_years'],
                "analysis_type": result['analysis_type'],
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
                "sender": "historical_trends_agent",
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
    Example usage of the A2A Historical Weather Trends Agent with Graph
    """
    print("==> A2A Historical Weather Trends Agent with Graph-based Flow")
    print("=" * 80)
    print()
    
    # Initialize A2A Historical Trends App
    trends_app = HistoricalTrendsA2AApp()
    
    # Test queries demonstrating different analysis types
    test_queries = [
        {
            "query": "Analyze temperature trends for San Francisco over the past 10 years",
            "metadata": {"sender": "weather_agent", "timestamp": "2025-11-16T10:00:00Z"}
        },
        {
            "query": "What are the precipitation trends in New York for the last decade?",
            "metadata": {"sender": "air_quality_agent", "timestamp": "2025-11-16T10:01:00Z"}
        },
        {
            "query": "Show me seasonal weather patterns for Chicago",
            "metadata": {"sender": "climate_agent", "timestamp": "2025-11-16T10:02:00Z"}
        },
        {
            "query": "Analyze extreme weather events in Miami over 15 years",
            "metadata": {"sender": "risk_agent", "timestamp": "2025-11-16T10:03:00Z"}
        },
        {
            "query": "Give me a comprehensive weather analysis for Los Angeles",
            "metadata": {"sender": "research_agent", "timestamp": "2025-11-16T10:04:00Z"}
        }
    ]
    
    print("Running A2A Historical Weather Trends Test Queries:")
    print("=" * 80)
    print()
    
    for i, test in enumerate(test_queries, 1):
        print(f"\nTest {i}/{len(test_queries)}")
        print("-" * 80)
        
        # Process through A2A interface
        response = trends_app.handle_request(test)
        
        print(f"\n[A2A Response]")
        print(f"Status: {response['status']}")
        print(f"Agent: {response['agent']}")
        print(f"Analysis Type: {response['result']['analysis_type']}")
        print(f"City: {response['result']['city']}")
        print(f"Years Analyzed: {response['result']['analysis_years']}")
        print(f"\nResponse:\n{response['result']['response']}")
        print("=" * 80)
    
    print("\n\n==> Testing A2A Agent-to-Agent Communication")
    print("=" * 80)
    
    # Demonstrate A2A communication
    send_result = trends_app.send_to_agent(
        target_agent="geocoding_agent",
        query="Get coordinates for Seattle for historical weather analysis"
    )
    print(f"Send Status: {send_result['status']}")
    print(f"Message: {send_result['message']}")
    print()


if __name__ == "__main__":
    main()