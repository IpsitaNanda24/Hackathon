"""
Simple test to isolate the natural language query issue
"""
import os
import traceback

def test_simple_query():
    print("=== Testing Natural Language Query ===")
    
    # Test query
    test_query = "What's the weather in Paris?"
    print(f"Testing: '{test_query}'")
    
    try:
        # Import and test the weather agent directly
        print("\n1. Testing A2A Weather Agent directly...")
        from a2a_weather_agent import WeatherA2AApp
        
        weather_app = WeatherA2AApp()
        
        # Create simple request
        request = {
            "query": test_query,
            "metadata": {
                "sender": "test_script",
                "target": "weather_agent",
                "timestamp": "2025-11-17T00:00:00Z"
            }
        }
        
        response = weather_app.handle_request(request)
        print(f"Weather agent response type: {type(response)}")
        print(f"Response keys: {list(response.keys()) if isinstance(response, dict) else 'Not a dict'}")
        
        if isinstance(response, dict) and response.get('status') == 'success':
            print("✅ Weather agent working correctly")
            result = response.get('result', {})
            if isinstance(result, dict) and 'response' in result:
                print(f"Response length: {len(result['response'])}")
                print(f"Response preview: {result['response'][:200]}...")
            else:
                print(f"Unexpected result format: {result}")
        else:
            print(f"❌ Weather agent failed: {response}")
            
    except Exception as e:
        print(f"❌ Weather agent test failed: {e}")
        print(traceback.format_exc())
    
    try:
        # Test the orchestrator
        print("\n2. Testing orchestrator route_to_weather_agent...")
        from adk_orchestrator import route_to_weather_agent
        
        response = route_to_weather_agent(test_query)
        print(f"Orchestrator response type: {type(response)}")
        
        if isinstance(response, dict):
            print(f"Response keys: {list(response.keys())}")
            if 'formatted_response' in response:
                print(f"Formatted response length: {len(response['formatted_response'])}")
                print("✅ Orchestrator working correctly")
            else:
                print("❌ No formatted_response in orchestrator result")
        else:
            print(f"❌ Orchestrator returned non-dict: {response}")
            
    except Exception as e:
        print(f"❌ Orchestrator test failed: {e}")
        print(traceback.format_exc())

if __name__ == "__main__":
    test_simple_query()