"""
Test the exact Streamlit query processing flow
"""
import sys
import traceback
from datetime import datetime

def simulate_streamlit_flow():
    print("=== Simulating Streamlit Natural Language Flow ===")
    
    # Test with the same parameters as Streamlit
    user_query = "What's the weather in Paris?"
    selected_model = 'gemini-2.0-flash-exp'
    
    print(f"Query: '{user_query}'")
    print(f"Model: {selected_model}")
    
    try:
        # Step 1: Analyze query content (same as Streamlit)
        weather_keywords = ['weather', 'temperature', 'temp', 'forecast', 'rain', 'snow', 
                           'wind', 'humidity', 'alert', 'sunny', 'cloudy', 'storm', 'precipitation',
                           'hot', 'cold', 'warm', 'cool', 'degrees', 'fahrenheit', 'celsius']
        
        air_quality_keywords = ['air quality', 'aqi', 'pollution', 'pollutants', 'smog', 'pm2.5', 'pm10',
                               'ozone', 'no2', 'carbon monoxide', 'air pollution', 'toxic', 'emissions']
        
        historical_keywords = ['historical', 'trends', 'past', 'history', 'previous', 'last year', 
                              'climate change', 'over time', 'patterns', 'seasonal', 'monthly', 'yearly',
                              'decades', 'long term', 'climate trends', 'warming', 'cooling', 'analysis']
        
        news_keywords = ['news', 'events', 'local news', 'happening', 'recent', 'latest', 'breaking']
        
        # Analyze query content
        query_lower = user_query.lower()
        is_weather_query = any(keyword in query_lower for keyword in weather_keywords)
        is_air_quality_query = any(keyword in query_lower for keyword in air_quality_keywords)
        is_historical_query = any(keyword in query_lower for keyword in historical_keywords)
        is_news_query = any(keyword in query_lower for keyword in news_keywords)
        
        print(f"\nQuery analysis:")
        print(f"  is_weather_query: {is_weather_query}")
        print(f"  is_air_quality_query: {is_air_quality_query}")
        print(f"  is_historical_query: {is_historical_query}")
        print(f"  is_news_query: {is_news_query}")
        
        # Step 2: Route to correct agent (simplified version)
        if is_weather_query:
            print("\nRouting to Weather Agent...")
            from adk_orchestrator import route_to_weather_agent
            response_data = route_to_weather_agent(user_query, selected_model)
            
            print(f"Response data type: {type(response_data)}")
            print(f"Response data keys: {list(response_data.keys()) if isinstance(response_data, dict) else 'Not a dict'}")
            
            if isinstance(response_data, dict):
                response_text = response_data.get('formatted_response', str(response_data))
                agent_name = "🤖 Root Agent → A2A Weather Agent"
                tool_used = "🛠️ MCP Weather Tools (with LLM Polish)"
                intent = "weather"
                
                print(f"response_text length: {len(response_text)}")
                print(f"response_text preview: {response_text[:200]}...")
                
            else:
                response_text = str(response_data)
                agent_name = "🤖 A2A Weather Agent"
                tool_used = "🛠️ Weather Data Retrieval"
                intent = "weather"
                print(f"Non-dict response: {response_text[:200]}...")
        
        # Step 3: Validate response (same logic as Streamlit)
        print(f"\nValidating response...")
        print(f"response_text exists: {bool(response_text)}")
        print(f"Contains error: {'❌' in response_text}")
        
        if response_text and "❌" not in response_text:
            print("✅ Response validation passed!")
            
            # Create chat entry like Streamlit does
            chat_entry = {
                "query": user_query,
                "city": None,
                "intent": intent,
                "agent": agent_name,
                "tool_used": tool_used,
                "response": response_text,
                "alerts": response_data.get('alerts') if isinstance(response_data, dict) else None,
                "news": response_data.get('news') if isinstance(response_data, dict) else None,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            print(f"Chat entry created successfully!")
            print(f"Chat entry keys: {list(chat_entry.keys())}")
            return True, chat_entry
        else:
            print(f"❌ Response validation failed!")
            print(f"response_text: {response_text[:100]}...")
            return False, None
            
    except Exception as e:
        print(f"❌ Error in simulated flow: {e}")
        print(traceback.format_exc())
        return False, None

if __name__ == "__main__":
    success, entry = simulate_streamlit_flow()
    if success:
        print(f"\n✅ SIMULATION SUCCESSFUL - Natural language processing is working!")
    else:
        print(f"\n❌ SIMULATION FAILED - Issue found in flow")