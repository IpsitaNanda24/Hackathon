"""
Enhanced MCP Tool Registry and Selector
Uses LLM to intelligently select appropriate MCP tools based on natural language queries
"""

import json
from typing import List, Dict, Any, Optional
from llm import LLMClient


class MCPToolRegistry:
    """
    Registry of all available MCP tools with their descriptions and capabilities
    """
    
    def __init__(self):
        self.tools = {
            "get_weather_by_zip": {
                "description": "Get current weather conditions by ZIP code",
                "parameters": {
                    "zip_code": {"type": "string", "required": True, "description": "ZIP/postal code"},
                    "country_code": {"type": "string", "required": False, "default": "us", "description": "2-letter country code"}
                },
                "capabilities": ["weather", "temperature", "conditions", "zip code", "postal code"],
                "use_cases": ["What's the weather in ZIP 94040?", "Weather for postal code", "Temperature by ZIP"]
            },
            "get_weather_by_city": {
                "description": "Get current weather conditions by city name",
                "parameters": {
                    "city": {"type": "string", "required": True, "description": "City name"},
                    "state": {"type": "string", "required": False, "description": "State code (e.g., CA)"},
                    "country_code": {"type": "string", "required": False, "default": "us", "description": "2-letter country code"}
                },
                "capabilities": ["weather", "temperature", "conditions", "city", "forecast"],
                "use_cases": ["What's the weather in Paris?", "Temperature in New York", "Weather conditions in Tokyo"]
            },
            "get_alerts": {
                "description": "Get weather alerts and warnings for a specific location (US only)",
                "parameters": {
                    "lat": {"type": "float", "required": True, "description": "Latitude coordinate"},
                    "lon": {"type": "float", "required": True, "description": "Longitude coordinate"}
                },
                "capabilities": ["alerts", "warnings", "severe weather", "emergency", "safety"],
                "use_cases": ["Are there any weather alerts?", "Weather warnings in my area", "Storm alerts"]
            },
            "get_air_quality": {
                "description": "Get air quality index and pollution data for a location",
                "parameters": {
                    "lat": {"type": "float", "required": True, "description": "Latitude coordinate"},
                    "lon": {"type": "float", "required": True, "description": "Longitude coordinate"}
                },
                "capabilities": ["air quality", "pollution", "aqi", "air pollution", "environmental"],
                "use_cases": ["What's the air quality?", "Is the air polluted?", "AQI in my area"]
            },
            "get_news": {
                "description": "Get news headlines related to a query topic",
                "parameters": {
                    "query": {"type": "string", "required": True, "description": "Search query for news"},
                    "max_results": {"type": "integer", "required": False, "default": 5, "description": "Maximum number of results"}
                },
                "capabilities": ["news", "headlines", "articles", "current events", "media"],
                "use_cases": ["Latest news about weather", "Headlines for climate", "News on storms"]
            },
            "get_server_info": {
                "description": "Get information about the MCP server status and version",
                "parameters": {},
                "capabilities": ["server", "status", "health", "info", "diagnostics"],
                "use_cases": ["Server status", "Is the server running?", "MCP info"]
            }
        }
    
    def get_all_tools(self) -> Dict[str, Dict[str, Any]]:
        """Get all registered tools"""
        return self.tools
    
    def get_tool_info(self, tool_name: str) -> Optional[Dict[str, Any]]:
        """Get information about a specific tool"""
        return self.tools.get(tool_name)
    
    def list_tool_names(self) -> List[str]:
        """Get list of all tool names"""
        return list(self.tools.keys())
    
    def get_tools_description_for_llm(self) -> str:
        """Get formatted tool descriptions for LLM prompt"""
        descriptions = []
        for tool_name, tool_info in self.tools.items():
            params = ", ".join([f"{k}" for k, v in tool_info["parameters"].items() if v.get("required", False)])
            descriptions.append(
                f"- {tool_name}({params}): {tool_info['description']}\n"
                f"  Capabilities: {', '.join(tool_info['capabilities'])}\n"
                f"  Example uses: {' | '.join(tool_info['use_cases'][:2])}"
            )
        return "\n\n".join(descriptions)


class MCPToolSelector:
    """
    Uses LLM to intelligently select the best MCP tool for a given query
    """
    
    def __init__(self, llm_client: LLMClient):
        self.llm_client = llm_client
        self.registry = MCPToolRegistry()
    
    def select_tool(self, user_query: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Select the most appropriate MCP tool based on user query
        
        Args:
            user_query: Natural language query from user
            context: Additional context (city, location, etc.)
        
        Returns:
            Dict with selected tool name, parameters, and confidence
        """
        context_info = ""
        if context:
            context_info = f"\nContext: {json.dumps(context, indent=2)}"
        
        prompt = f"""You are an intelligent tool selector for a Model Context Protocol (MCP) server.

Available MCP Tools:
{self.registry.get_tools_description_for_llm()}

User Query: "{user_query}"{context_info}

Your task:
1. Analyze the user's query and intent
2. Select the MOST APPROPRIATE tool from the available tools above
3. Extract or infer the required parameters from the query and context
4. Provide your confidence level (high/medium/low)

Respond in JSON format ONLY:
{{
    "tool_name": "selected_tool_name",
    "parameters": {{
        "param1": "value1",
        "param2": "value2"
    }},
    "confidence": "high|medium|low",
    "reasoning": "Brief explanation of why this tool was selected"
}}

Important:
- For city-based queries, use "get_weather_by_city"
- For ZIP code queries, use "get_weather_by_zip"
- For alerts/warnings, use "get_alerts" (requires coordinates)
- For air quality, use "get_air_quality" (requires coordinates)
- Extract city names, states, and other parameters from the query
- If coordinates are needed but not provided, estimate from city name in context

JSON Response:"""

        try:
            response = self.llm_client.generate_content(prompt)
            
            # Clean up response - remove markdown code blocks if present
            response = response.strip()
            if response.startswith("```json"):
                response = response[7:]
            if response.startswith("```"):
                response = response[3:]
            if response.endswith("```"):
                response = response[:-3]
            response = response.strip()
            
            # Parse JSON response
            selection = json.loads(response)
            
            # Validate tool exists
            if selection["tool_name"] not in self.registry.list_tool_names():
                return {
                    "error": f"Unknown tool: {selection['tool_name']}",
                    "available_tools": self.registry.list_tool_names()
                }
            
            return selection
            
        except json.JSONDecodeError as e:
            return {
                "error": "Failed to parse LLM response as JSON",
                "raw_response": response,
                "details": str(e)
            }
        except Exception as e:
            return {
                "error": "Tool selection failed",
                "details": str(e)
            }
    
    def select_multiple_tools(self, user_query: str, context: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """
        Select multiple tools if the query requires multiple operations
        """
        prompt = f"""You are an intelligent tool selector for a Model Context Protocol (MCP) server.

Available MCP Tools:
{self.registry.get_tools_description_for_llm()}

User Query: "{user_query}"
Context: {json.dumps(context) if context else "None"}

Analyze if this query requires MULTIPLE tools to answer completely.
For example:
- "Weather and air quality in Paris" → needs both get_weather_by_city AND get_air_quality
- "Show me weather alerts and current conditions" → needs both get_alerts AND get_weather_by_city

Respond with a JSON array of tool selections:
[
    {{
        "tool_name": "tool1",
        "parameters": {{}},
        "reasoning": "why this tool"
    }},
    {{
        "tool_name": "tool2",
        "parameters": {{}},
        "reasoning": "why this tool"
    }}
]

If only ONE tool is needed, return an array with a single element.

JSON Response:"""

        try:
            response = self.llm_client.generate_content(prompt)
            
            # Clean response
            response = response.strip()
            if response.startswith("```json"):
                response = response[7:]
            if response.startswith("```"):
                response = response[3:]
            if response.endswith("```"):
                response = response[:-3]
            response = response.strip()
            
            selections = json.loads(response)
            
            if not isinstance(selections, list):
                selections = [selections]
            
            return selections
            
        except Exception as e:
            return [{
                "error": "Multiple tool selection failed",
                "details": str(e)
            }]


def main():
    """Test the MCP tool selector"""
    print("🧪 Testing MCP Tool Selector\n")
    print("=" * 80)
    
    # Initialize LLM client
    llm_client = LLMClient(project_id="173701449015", secret_id="lfs-api")
    
    if not llm_client.initialize():
        print("❌ Failed to initialize LLM client")
        return
    
    # Create tool selector
    selector = MCPToolSelector(llm_client)
    
    # Test queries
    test_queries = [
        {"query": "What's the weather like in Paris?", "context": {"city": "Paris"}},
        {"query": "Show me weather for ZIP code 94040", "context": {}},
        {"query": "Are there any weather alerts in New York?", "context": {"city": "New York", "lat": 40.7128, "lon": -74.0060}},
        {"query": "What's the air quality in Tokyo?", "context": {"city": "Tokyo", "lat": 35.6762, "lon": 139.6503}},
        {"query": "Get latest news about climate change", "context": {}},
    ]
    
    for i, test in enumerate(test_queries, 1):
        print(f"\n📝 Test {i}:")
        print(f"Query: {test['query']}")
        print(f"Context: {test['context']}")
        print("-" * 80)
        
        result = selector.select_tool(test['query'], test['context'])
        print(f"Result:\n{json.dumps(result, indent=2)}")
        print("=" * 80)


if __name__ == "__main__":
    main()
