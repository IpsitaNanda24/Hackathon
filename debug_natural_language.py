"""
Quick debug script to test natural language query processing
"""
import sys
import os

# Test 1: Check if all imports are working
print("Testing imports...")

try:
    from adk_orchestrator import route_to_weather_agent
    print("✅ route_to_weather_agent imported successfully")
except Exception as e:
    print(f"❌ route_to_weather_agent import failed: {e}")

try:
    from a2a_weather_agent import WeatherA2AApp
    print("✅ WeatherA2AApp imported successfully")
except Exception as e:
    print(f"❌ WeatherA2AApp import failed: {e}")

# Test 2: Check environment variables
print("\nTesting environment...")

google_api_key = os.getenv('GOOGLE_API_KEY')
if google_api_key:
    print(f"✅ GOOGLE_API_KEY found (length: {len(google_api_key)})")
else:
    print("❌ GOOGLE_API_KEY not found in environment")

# Test 3: Try a simple query
print("\nTesting simple weather query...")

try:
    test_query = "What's the weather in Paris?"
    print(f"Testing query: '{test_query}'")
    
    from adk_orchestrator import route_to_weather_agent
    response = route_to_weather_agent(test_query)
    
    print(f"Response type: {type(response)}")
    if isinstance(response, dict):
        print(f"Response keys: {list(response.keys())}")
        if 'formatted_response' in response:
            print(f"Formatted response length: {len(response['formatted_response'])}")
            print(f"Formatted response preview: {response['formatted_response'][:200]}...")
        else:
            print("❌ No 'formatted_response' in response")
    else:
        print(f"Response (string): {str(response)[:200]}...")
    
except Exception as e:
    print(f"❌ Query test failed: {e}")
    import traceback
    print(f"Full error: {traceback.format_exc()}")

# Test 4: Check MCP server connection
print("\nTesting MCP server connection...")

try:
    import requests
    mcp_url = "http://localhost:8001"
    response = requests.get(f"{mcp_url}/health", timeout=5)
    if response.status_code == 200:
        print("✅ MCP server is responding")
    else:
        print(f"❌ MCP server responded with status {response.status_code}")
except Exception as e:
    print(f"❌ MCP server connection failed: {e}")

print("\nDebug test completed!")