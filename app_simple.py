"""
Streamlit UI for Multi-Agent Weather Intelligence System
Simple, stable version without performance optimizations
"""

import streamlit as st
import sys
import uuid
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from adk_orchestrator import route_to_weather_agent

# Simple page config
st.set_page_config(
    page_title="Multi-Agent Weather Intelligence",
    page_icon="🌤️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Simple CSS styling
st.markdown("""
<style>
    .stApp {
        background-color: #f8f9fa;
    }
    
    h1 {
        color: #1976D2 !important;
        text-align: center;
        margin-bottom: 30px;
    }
    
    .stTextInput > div > div > input {
        border-radius: 10px;
        border: 2px solid #E3F2FD;
        padding: 10px;
    }
    
    .stButton > button {
        background: linear-gradient(90deg, #2196F3, #64B5F6);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 8px 16px;
    }
</style>
""", unsafe_allow_html=True)

def generate_historical_data(location_name, coordinates):
    """Generate sample historical weather data for demonstration"""
    try:
        # Generate sample historical data for the past 7 days
        dates = pd.date_range(end=datetime.now(), periods=7)
        
        # Create sample data with realistic weather patterns
        base_temp = 22 + np.random.normal(0, 3, 7)  # Base temperature around 22°C
        temperatures = np.round(base_temp + np.random.normal(0, 2, 7), 1)
        
        # Precipitation with some rainy days
        precipitation = np.round(np.random.exponential(2, 7), 1)
        precipitation[precipitation > 10] = 0  # Most days are dry
        
        # Humidity between 40-80%
        humidity = np.round(40 + np.random.uniform(0, 40, 7), 1)
        
        # Wind speed
        wind_speed = np.round(5 + np.random.exponential(3, 7), 1)
        
        return pd.DataFrame({
            'date': dates,
            'temperature': temperatures,
            'precipitation': precipitation,
            'humidity': humidity,
            'wind_speed': wind_speed
        })
    except Exception as e:
        st.error(f"Error generating historical data: {str(e)}")
        return None

def create_weather_charts(df):
    """Create weather visualization charts"""
    try:
        if df is None or df.empty:
            return None, None
        
        # Temperature chart
        temp_fig = px.line(df, x='date', y='temperature', 
                          title='Temperature Trend (°C)',
                          color_discrete_sequence=['#2196F3'])
        temp_fig.update_layout(
            xaxis_title="Date",
            yaxis_title="Temperature (°C)",
            showlegend=False
        )
        
        # Precipitation chart
        precip_fig = px.bar(df, x='date', y='precipitation',
                           title='Precipitation (mm)',
                           color_discrete_sequence=['#64B5F6'])
        precip_fig.update_layout(
            xaxis_title="Date",
            yaxis_title="Precipitation (mm)",
            showlegend=False
        )
        
        return temp_fig, precip_fig
    except Exception as e:
        st.error(f"Error creating charts: {str(e)}")
        return None, None

def main():
    """Main application"""
    
    # Title and header
    st.title("🌤️ Multi-Agent Weather Intelligence System")
    st.markdown("---")
    
    # Model selection
    st.subheader("🤖 Select AI Model")
    selected_model = st.selectbox(
        "Choose your AI model:",
        ["gemini-2.0-flash-exp", "claude-3.5-sonnet", "gpt-4"],
        index=0
    )
    
    # Store in session state for consistency
    if 'selected_model' not in st.session_state:
        st.session_state.selected_model = selected_model
    else:
        st.session_state.selected_model = selected_model
    
    st.markdown("---")
    
    # Sidebar
    with st.sidebar:
        st.header("🔧 System Status")
        
        # Check agent availability
        try:
            from adk_orchestrator import route_to_air_quality_agent
            AIR_QUALITY_AVAILABLE = True
            st.success("✅ Air Quality Agent: Available")
        except ImportError:
            AIR_QUALITY_AVAILABLE = False
            st.warning("⚠️ Air Quality Agent: Unavailable")
        
        try:
            from adk_orchestrator import route_to_historical_trends_agent
            st.success("✅ Historical Trends Agent: Available")
        except ImportError:
            st.warning("⚠️ Historical Trends Agent: Unavailable")
        
        try:
            from adk_orchestrator import route_to_news_agent
            st.success("✅ News Agent: Available")
        except ImportError:
            st.warning("⚠️ News Agent: Unavailable")
        
        st.success("✅ Weather Agent: Available")
        
        st.markdown("---")
        st.markdown("**Selected Model:** " + st.session_state.selected_model)
    
    # Main interface
    st.subheader("💬 Ask me about weather, air quality, or climate trends!")
    
    # Query input
    user_query = st.text_input(
        "Enter your question:",
        placeholder="e.g., What's the weather like in Tokyo? How's the air quality in Delhi? Climate trends in New York?",
        key="main_query_input"
    )
    
    # Submit button
    if st.button("🚀 Submit Query", type="primary", use_container_width=True):
        if user_query.strip():
            with st.spinner("🔄 Processing your query..."):
                try:
                    # Full query with model context
                    full_query = f"[Model: {st.session_state.selected_model}] {user_query}"
                    
                    # Simple keyword-based routing
                    query_lower = user_query.lower()
                    
                    # Check query type
                    is_weather_query = any(keyword in query_lower for keyword in 
                                         ['weather', 'temperature', 'rain', 'sunny', 'cloudy', 'forecast', 'climate'])
                    
                    is_air_quality_query = any(keyword in query_lower for keyword in 
                                             ['air quality', 'pollution', 'aqi', 'smog', 'air'])
                    
                    is_historical_query = any(keyword in query_lower for keyword in 
                                            ['historical', 'history', 'trend', 'past', 'climate change', 'over time'])
                    
                    is_news_query = any(keyword in query_lower for keyword in 
                                      ['news', 'events', 'happening', 'recent', 'today'])
                    
                    # Route to appropriate agent
                    if is_historical_query:
                        # Route to Historical Trends Agent
                        st.info("🔍 **Detected**: Historical/Climate Trends Query → Routing to Historical Trends Agent")
                        from adk_orchestrator import route_to_historical_trends_agent
                        response_data = route_to_historical_trends_agent(full_query, st.session_state.selected_model)
                        
                    elif is_weather_query and is_air_quality_query and AIR_QUALITY_AVAILABLE:
                        # Combined weather + air quality query
                        st.info("🔍 **Detected**: Combined Weather & Air Quality Query → Enhanced Multi-Agent Routing")
                        from adk_orchestrator import route_to_air_quality_agent
                        response_data = route_to_air_quality_agent(full_query, st.session_state.selected_model)
                        
                    elif is_air_quality_query and AIR_QUALITY_AVAILABLE:
                        # Pure air quality query
                        st.info("🔍 **Detected**: Air Quality Query → Routing to Air Quality Agent")
                        from adk_orchestrator import route_to_air_quality_agent
                        response_data = route_to_air_quality_agent(full_query, st.session_state.selected_model)
                        
                    elif is_news_query:
                        # News/Events query
                        st.info("🔍 **Detected**: News/Events Query → Routing to News Agent")
                        from adk_orchestrator import route_to_news_agent
                        response_data = route_to_news_agent(full_query, st.session_state.selected_model)
                        
                    elif is_weather_query:
                        # Pure weather query
                        st.info("🔍 **Detected**: Weather Query → Routing to Weather Agent")
                        response_data = route_to_weather_agent(full_query, st.session_state.selected_model)
                        
                    else:
                        # Default to weather agent
                        st.info("🔍 **Default**: Routing to Weather Agent")
                        response_data = route_to_weather_agent(full_query, st.session_state.selected_model)
                    
                    # Display results
                    if response_data:
                        st.markdown("---")
                        st.subheader("📋 Response")
                        
                        if isinstance(response_data, dict):
                            if 'agent_used' in response_data:
                                st.info(f"**Agent Used**: {response_data['agent_used']}")
                            
                            if 'response' in response_data:
                                st.markdown(response_data['response'])
                            
                            # Display location info if available
                            if 'location_info' in response_data and response_data['location_info']:
                                location_info = response_data['location_info']
                                st.markdown("**📍 Location Details:**")
                                for key, value in location_info.items():
                                    if key not in ['coordinates']:
                                        st.text(f"{key.title()}: {value}")
                            
                            # Generate and display historical charts if it's a weather query
                            if is_weather_query and 'location_info' in response_data:
                                location_info = response_data['location_info']
                                location_name = location_info.get('city', 'Unknown Location')
                                coordinates = location_info.get('coordinates', None)
                                
                                if coordinates:
                                    st.markdown("---")
                                    st.subheader("📊 Historical Weather Data")
                                    
                                    # Generate sample historical data
                                    historical_data = generate_historical_data(location_name, coordinates)
                                    
                                    if historical_data is not None:
                                        # Create charts
                                        temp_fig, precip_fig = create_weather_charts(historical_data)
                                        
                                        if temp_fig and precip_fig:
                                            col1, col2 = st.columns(2)
                                            
                                            with col1:
                                                st.plotly_chart(temp_fig, use_container_width=True)
                                            
                                            with col2:
                                                st.plotly_chart(precip_fig, use_container_width=True)
                        else:
                            st.markdown(str(response_data))
                    else:
                        st.error("❌ No response received from the agent")
                        
                except Exception as e:
                    st.error(f"❌ Error processing query: {str(e)}")
                    st.error("Please try a simpler query or check your connection.")
        else:
            st.warning("⚠️ Please enter a query")
    
    # Footer
    st.markdown("---")
    st.markdown("**🔗 Multi-Agent Weather Intelligence System** | Powered by A2A Protocol & MCP")

if __name__ == "__main__":
    main()