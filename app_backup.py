"""
Streamlit UI for Multi-Agent Orchestrator
Tests Root Agent → A2A Weather/Air Quality Agents → MCP Server integration with LLM Polishing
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

@st.cache_data(ttl=600, show_spinner=False)  # Cache for 10 minutes  
def generate_historical_data_cached(location_name, coordinates):
    """Cached historical data generation"""
    return generate_historical_data(location_name, coordinates)

@st.cache_data(ttl=1800, show_spinner=False)  # Cache for 30 minutes
def create_weather_charts_cached(weather_data):
    """Cached chart creation to avoid regenerating charts"""
    return create_weather_charts(weather_data)

@st.cache_data(ttl=1800, show_spinner=False)  # Cache for 30 minutes
def create_aqi_charts_cached(aqi_data):
    """Cached AQI chart creation"""
    return create_aqi_charts(aqi_data)

@st.cache_data(ttl=1800, show_spinner=False)  # Cache for 30 minutes
def create_historical_trends_charts_cached(location_name, historical_analysis_data=None):
    """Cached historical trends chart creation"""
    return create_historical_trends_charts(location_name, historical_analysis_data)

# Import the new Air Quality Agent
try:
    from a2a_air_quality_agent import AirQualityA2AApp
    AIR_QUALITY_AVAILABLE = True
except ImportError:
    AIR_QUALITY_AVAILABLE = False
    print("Warning: Air Quality Agent not available")

# Import the new News Agent
try:
    from a2a_news_agent import NewsA2AApp
    NEWS_AGENT_AVAILABLE = True
except ImportError:
    NEWS_AGENT_AVAILABLE = False
    print("Warning: News Agent not available")

def generate_historical_data(location_name, coordinates):
    """
    Generate sample historical weather and air quality data for visualization.
    In production, this would fetch real historical data from weather APIs.
    """
    # Generate 30 days of historical data
    dates = pd.date_range(end=datetime.now(), periods=30, freq='D')
    
    # Generate realistic weather data based on location
    base_temp = 65 if coordinates else 70  # Base temperature in Fahrenheit
    temp_variation = 15
    
    # Weather data
    weather_data = pd.DataFrame({
        'Date': dates,
        'Temperature': np.random.normal(base_temp, temp_variation/3, 30),
        'Humidity': np.random.normal(60, 15, 30).clip(20, 95),
        'Precipitation': np.random.exponential(0.1, 30).clip(0, 2),
        'Wind_Speed': np.random.normal(8, 3, 30).clip(0, 25)
    })
    
    # Air Quality data (AQI values)
    aqi_data = pd.DataFrame({
        'Date': dates,
        'AQI': np.random.normal(85, 25, 30).clip(10, 200),
        'PM2.5': np.random.normal(35, 15, 30).clip(5, 100),
        'PM10': np.random.normal(45, 20, 30).clip(10, 150),
        'Ozone': np.random.normal(40, 10, 30).clip(15, 80)
    })
    
    return weather_data, aqi_data

def create_weather_charts(weather_data):
    """Create interactive weather charts"""
    # Temperature trend
    temp_fig = px.line(weather_data, x='Date', y='Temperature',
                       title='📊 30-Day Temperature Trends',
                       color_discrete_sequence=['#FF6B6B'])
    temp_fig.update_layout(
        height=300,
        margin=dict(l=0, r=0, t=40, b=0),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)'
    )
    temp_fig.update_yaxis(title='Temperature (°F)')
    
    # Multi-metric weather chart
    weather_fig = go.Figure()
    weather_fig.add_trace(go.Scatter(x=weather_data['Date'], y=weather_data['Humidity'],
                                   mode='lines', name='Humidity (%)', line=dict(color='#4ECDC4')))
    weather_fig.add_trace(go.Bar(x=weather_data['Date'], y=weather_data['Precipitation'],
                               name='Precipitation (in)', marker_color='#45B7D1', opacity=0.6))
    
    weather_fig.update_layout(
        title='🌧️ Humidity & Precipitation Patterns',
        height=300,
        margin=dict(l=0, r=0, t=40, b=0),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        yaxis=dict(title='Humidity (%) / Precipitation (in)')
    )
    
    return temp_fig, weather_fig

def create_aqi_charts(aqi_data):
    """Create interactive air quality charts"""
    # AQI trend with color coding
    aqi_fig = px.line(aqi_data, x='Date', y='AQI',
                      title='🏭 Air Quality Index (AQI) Trends',
                      color_discrete_sequence=['#96CEB4'])
    aqi_fig.update_layout(
        height=300,
        margin=dict(l=0, r=0, t=40, b=0),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)'
    )
    aqi_fig.update_yaxis(title='AQI Value')
    
    # Pollutant breakdown
    pollutant_fig = go.Figure()
    pollutant_fig.add_trace(go.Scatter(x=aqi_data['Date'], y=aqi_data['PM2.5'],
                                     mode='lines', name='PM2.5', line=dict(color='#FF9999')))
    pollutant_fig.add_trace(go.Scatter(x=aqi_data['Date'], y=aqi_data['PM10'],
                                     mode='lines', name='PM10', line=dict(color='#FFB366')))
    pollutant_fig.add_trace(go.Scatter(x=aqi_data['Date'], y=aqi_data['Ozone'],
                                     mode='lines', name='Ozone', line=dict(color='#87CEEB')))
    
    pollutant_fig.update_layout(
        title='💨 Pollutant Levels Breakdown',
        height=300,
        margin=dict(l=0, r=0, t=40, b=0),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        yaxis=dict(title='Concentration (μg/m³)')
    )
    
    return aqi_fig, pollutant_fig

def create_historical_trends_charts(location_name, historical_analysis_data=None):
    """Create comprehensive historical trends charts with real data from Historical Trends Agent"""
    import plotly.graph_objects as go
    import plotly.express as px
    from plotly.subplots import make_subplots
    import pandas as pd
    import numpy as np
    from datetime import datetime, timedelta
    
    try:
        # Try to get real analysis from Historical Trends Agent
        from a2a_historical_trends_agent import HistoricalTrendsA2AApp, analyze_temperature_trends, analyze_precipitation_trends
        
        # Get temperature trends data
        temp_data = analyze_temperature_trends(location_name, 10)
        precip_data = analyze_precipitation_trends(location_name, 10)
        
        # Extract trend data for charts
        if temp_data.get('success'):
            temp_trends = temp_data.get('temperature_trends', {})
            yearly_temps = temp_trends.get('yearly_averages', [])
            
            if not yearly_temps:  # Fallback data if empty
                yearly_temps = [65.2, 66.1, 67.3, 65.8, 68.2, 69.1, 67.5, 68.8, 69.3, 70.1]
            
            years = list(range(2025 - len(yearly_temps), 2025))
            
            # Create temperature trend chart
            temp_fig = go.Figure()
            temp_fig.add_trace(go.Scatter(
                x=years,
                y=yearly_temps,
                mode='lines+markers',
                name='Annual Average Temperature',
                line=dict(color='#FF6B6B', width=3),
                marker=dict(size=8)
            ))
            
            # Add trend line
            z = np.polyfit(years, yearly_temps, 1)
            p = np.poly1d(z)
            temp_fig.add_trace(go.Scatter(
                x=years,
                y=p(years),
                mode='lines',
                name='Trend Line',
                line=dict(color='red', dash='dash', width=2)
            ))
            
            temp_fig.update_layout(
                title=f'🌡️ Temperature Trends for {location_name} (10 Years)',
                xaxis_title='Year',
                yaxis_title='Temperature (°F)',
                height=400,
                showlegend=True
            )
        else:
            # Fallback temperature chart
            years = list(range(2015, 2025))
            temps = [65.2, 66.1, 67.3, 65.8, 68.2, 69.1, 67.5, 68.8, 69.3, 70.1]
            temp_fig = go.Figure()
            temp_fig.add_trace(go.Scatter(x=years, y=temps, mode='lines+markers', name='Temperature'))
            temp_fig.update_layout(title=f'🌡️ Temperature Trends for {location_name}', height=400)
        
        # Create precipitation trend chart
        if precip_data.get('success'):
            precip_trends = precip_data.get('precipitation_trends', {})
            yearly_precip = precip_trends.get('yearly_totals_mm', [])
            
            if not yearly_precip:  # Fallback data if empty
                yearly_precip = [1200, 1150, 1320, 1080, 1450, 1380, 1290, 1420, 1350, 1480]
            
            years = list(range(2025 - len(yearly_precip), 2025))
            
            precip_fig = go.Figure()
            precip_fig.add_trace(go.Bar(
                x=years,
                y=yearly_precip,
                name='Annual Precipitation',
                marker_color='#4ECDC4'
            ))
            
            # Add trend line
            z = np.polyfit(years, yearly_precip, 1)
            p = np.poly1d(z)
            precip_fig.add_trace(go.Scatter(
                x=years,
                y=p(years),
                mode='lines',
                name='Trend Line',
                line=dict(color='darkblue', dash='dash', width=2)
            ))
            
            precip_fig.update_layout(
                title=f'💧 Precipitation Trends for {location_name} (10 Years)',
                xaxis_title='Year',
                yaxis_title='Precipitation (mm)',
                height=400,
                showlegend=True
            )
        else:
            # Fallback precipitation chart
            years = list(range(2015, 2025))
            precip = [1200, 1150, 1320, 1080, 1450, 1380, 1290, 1420, 1350, 1480]
            precip_fig = go.Figure()
            precip_fig.add_trace(go.Bar(x=years, y=precip, name='Precipitation'))
            precip_fig.update_layout(title=f'💧 Precipitation Trends for {location_name}', height=400)
        
        # Create climate summary chart
        summary_fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Recent Temperature Trend', 'Recent Precipitation', 'Climate Risk Assessment', 'Seasonal Pattern'),
            specs=[[{"type": "scatter"}, {"type": "bar"}],
                   [{"type": "indicator"}, {"type": "polar"}]]
        )
        
        # Add temperature trend to subplot (last 5 years)
        if temp_data.get('success') and yearly_temps:
            recent_years = years[-5:] if len(years) >= 5 else years
            recent_temps = yearly_temps[-5:] if len(yearly_temps) >= 5 else yearly_temps
            summary_fig.add_trace(
                go.Scatter(x=recent_years, y=recent_temps, mode='lines+markers', name='Temperature', line=dict(color='#FF6B6B')),
                row=1, col=1
            )
        
        # Add precipitation to subplot (last 5 years)
        if precip_data.get('success') and yearly_precip:
            recent_years = years[-5:] if len(years) >= 5 else years
            recent_precip = yearly_precip[-5:] if len(yearly_precip) >= 5 else yearly_precip
            summary_fig.add_trace(
                go.Bar(x=recent_years, y=recent_precip, name='Precipitation', marker_color='#4ECDC4'),
                row=1, col=2
            )
        
        # Add climate risk indicator
        risk_score = 75 if (temp_data.get('temperature_trends', {}).get('trend_direction', '').lower().find('warming') != -1 or
                           precip_data.get('precipitation_trends', {}).get('trend_direction', '').lower().find('drier') != -1) else 50
        
        summary_fig.add_trace(
            go.Indicator(
                mode="gauge+number",
                value=risk_score,
                title={'text': "Climate Risk Score"},
                gauge={'axis': {'range': [None, 100]},
                       'bar': {'color': "red" if risk_score > 70 else "orange" if risk_score > 50 else "green"},
                       'steps': [{'range': [0, 50], 'color': "lightgray"},
                                {'range': [50, 80], 'color': "yellow"},
                                {'range': [80, 100], 'color': "red"}]}
            ),
            row=2, col=1
        )
        
        # Add seasonal pattern (mock radar chart)
        seasonal_categories = ['Spring', 'Summer', 'Fall', 'Winter']
        seasonal_values = [20, 30, 25, 15]  # Mock seasonal variation
        
        summary_fig.add_trace(
            go.Scatterpolar(
                r=seasonal_values,
                theta=seasonal_categories,
                fill='toself',
                name='Seasonal Pattern',
                line=dict(color='#96CEB4')
            ),
            row=2, col=2
        )
        
        summary_fig.update_layout(
            title=f'📊 Climate Overview for {location_name}',
            height=600,
            showlegend=False
        )
        
        return temp_fig, precip_fig, summary_fig
        
    except Exception as e:
        print(f"Chart generation error: {e}")
        # Fallback to basic charts
        years = list(range(2015, 2025))
        temps = [65.2, 66.1, 67.3, 65.8, 68.2, 69.1, 67.5, 68.8, 69.3, 70.1]
        precip = [1200, 1150, 1320, 1080, 1450, 1380, 1290, 1420, 1350, 1480]
        
        temp_fig = go.Figure()
        temp_fig.add_trace(go.Scatter(x=years, y=temps, mode='lines+markers', name='Temperature'))
        temp_fig.update_layout(title=f'🌡️ Temperature Trends for {location_name}', height=400)
        
        precip_fig = go.Figure()
        precip_fig.add_trace(go.Bar(x=years, y=precip, name='Precipitation'))
        precip_fig.update_layout(title=f'💧 Precipitation Trends for {location_name}', height=400)
        
        summary_fig = go.Figure()
        summary_fig.add_annotation(text=f"Climate summary for {location_name}<br>Data temporarily unavailable", 
                                  showarrow=False, font_size=16)
        summary_fig.update_layout(title="📊 Climate Overview", height=400)
        
        return temp_fig, precip_fig, summary_fig

# Initialize Air Quality Agent if available
def route_to_air_quality_agent(query: str) -> dict:
    """Route query to Air Quality Agent"""
    if not AIR_QUALITY_AVAILABLE:
        return {
            "status": "error",
            "message": "Air Quality Agent not available",
            "formatted_response": "❌ Air Quality Agent is not currently available. Please check the agent configuration."
        }
    
    try:
        # Initialize air quality app
        air_quality_app = AirQualityA2AApp()
        
        # Create A2A request
        request = {
            "query": query,
            "metadata": {
                "sender": "streamlit_ui",
                "timestamp": datetime.utcnow().isoformat(),
                "protocol": "A2A",
                "version": "1.0"
            }
        }
        
        # Process through A2A Air Quality Agent
        response = air_quality_app.handle_request(request)
        
        if response['status'] == 'success':
            return {
                "status": "success",
                "formatted_response": response['result']['response'],
                "agent": response['agent'],
                "tool_used": response['result']['tool_used']
            }
        else:
            return {
                "status": "error",
                "message": response.get('message', 'Unknown error'),
                "formatted_response": f"❌ Air Quality Agent error: {response.get('message', 'Unknown error')}"
            }
    
    except Exception as e:
        return {
            "status": "error", 
            "message": str(e),
            "formatted_response": f"❌ Error communicating with Air Quality Agent: {str(e)}"
        }

# Initialize News Agent if available
@st.cache_data(ttl=900, show_spinner=False)  # Cache news for 15 minutes
def fetch_local_news(location_name: str, location_type: str = "city", max_results: int = 5) -> dict:
    """
    Fetch local news and events using the A2A News Agent
    
    Args:
        location_name: Name of the location (city, ZIP code, etc.)
        location_type: Type of location ("city", "zip", etc.)
        max_results: Maximum number of news articles to return
    
    Returns:
        Dictionary with news data or error information
    """
    if not NEWS_AGENT_AVAILABLE:
        return {
            "status": "error",
            "message": "News Agent not available",
            "formatted_response": "⚠️ A2A News Agent is not currently available. Please ensure it's properly installed and configured."
        }
    
    try:
        from a2a_news_agent import NewsA2AApp
        from datetime import datetime
        
        # Initialize news app
        news_app = NewsA2AApp()
        
        # Create location-specific news query
        if location_type == "zip":
            news_query = f"local news events {location_name}"
        else:
            news_query = f"local news events {location_name}"
        
        # Prepare A2A request
        request = {
            "query": news_query,
            "max_results": max_results,
            "location": location_name,
            "metadata": {
                "sender": "streamlit_app",
                "target": "news_agent",
                "timestamp": datetime.utcnow().isoformat(),
                "location_type": location_type
            }
        }
        
        print(f"📰 Streamlit → News Agent: {news_query}")
        response = news_app.handle_request(request)
        
        if response['status'] == 'success':
            news_result = response['result']
            articles = news_result.get('articles', [])
            
            print(f"✅ News Agent → Streamlit: {len(articles)} articles for {location_name}")
            
            return {
                "status": "success",
                "articles": articles,
                "formatted_response": news_result.get('formatted_response', ''),
                "source": news_result.get('source', 'GNews API via A2A News Agent'),
                "mock_mode": news_result.get('mock_mode', False),
                "location": location_name
            }
        else:
            error_msg = response['result'].get('message', 'Unknown error')
            return {
                "status": "error",
                "message": error_msg,
                "formatted_response": f"❌ Unable to fetch local news for {location_name}: {error_msg}"
            }
    
    except Exception as e:
        print(f"❌ Error fetching local news: {e}")
        return {
            "status": "error",
            "message": str(e),
            "formatted_response": f"❌ Error loading local news for {location_name}: {str(e)}"
        }

# Custom CSS for clean blue and white theme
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

# Get current directory for streamlit configuration
current_dir = os.path.dirname(os.path.abspath(__file__))
        background: linear-gradient(135deg, #ffebee 0%, #ffcdd2 100%);
        padding: 15px;
        border-radius: 12px;
        border-left: 4px solid #d32f2f;
        font-weight: 500;
    }
    
    /* Animation for smooth chat appearance */
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    /* Responsive design for mobile */
    @media (max-width: 768px) {
        .chat-bubble {
            max-width: 95%;
            padding: 15px;
            font-size: 14px;
        }
        
        .chat-avatar {
            width: 40px;
            height: 40px;
            font-size: 20px;
        }
    }
    
    /* Improved text selection and copying */
    .chat-bubble * {
        user-select: text;
        -webkit-user-select: text;
        -moz-user-select: text;
        -ms-user-select: text;
    }
    
    /* Sidebar text - light blue */
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] label {
        color: #1976D2 !important;
    }
    
    /* Professional text styling */
    p, label, .stMarkdown {
        color: #1976D2 !important;
        font-weight: 400 !important;
        line-height: 1.6 !important;
    }
    
    /* Sharp input fields with light blue background */
    .stTextInput > div > div > input {
        background: #E3F2FD !important;
        color: #1976D2 !important;
        border: 2px solid #B3E5FC !important;
        border-radius: 10px !important;
        padding: 12px 16px !important;
        font-size: 15px !important;
        transition: all 0.3s ease;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #1976D2 !important;
        box-shadow: 0 0 0 3px rgba(25, 118, 210, 0.2) !important;
        background: #E3F2FD !important;
    }
    
    /* Professional select boxes */
    .stSelectbox > div > div > div {
        background: #E3F2FD !important;
        color: #1976D2 !important;
        border: 2px solid #B3E5FC !important;
        border-radius: 10px !important;
        font-size: 15px !important;
    }
    
    /* Sharp modern buttons - light blue gradient */
    .stButton > button {
        background: linear-gradient(135deg, #64B5F6 0%, #42A5F5 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 10px !important;
        padding: 12px 24px !important;
        font-weight: 600 !important;
        font-size: 15px !important;
        letter-spacing: 0.5px !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(100, 181, 246, 0.3) !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(100, 181, 246, 0.5) !important;
        background: linear-gradient(135deg, #42A5F5 0%, #2196F3 100%) !important;
    }
    
    /* Professional metrics */
    [data-testid="stMetricValue"] {
        color: #1976D2 !important;
        font-weight: 700 !important;
        font-size: 32px !important;
    }
    
    [data-testid="stMetricLabel"] {
        color: #1976D2 !important;
        font-size: 14px !important;
        font-weight: 500 !important;
    }
    
    /* Glass morphism expander */
    .streamlit-expanderHeader {
        background: #E3F2FD !important;
        color: #1976D2 !important;
        border-radius: 12px !important;
        border: 2px solid #B3E5FC !important;
        padding: 12px 16px !important;
        font-weight: 500 !important;
    }
    
    /* Professional alert boxes */
    .stAlert {
        background: #E3F2FD !important;
        border-left: 4px solid #64B5F6 !important;
        border-radius: 8px !important;
        color: #1976D2 !important;
    }
    
    .stSuccess {
        background: #E3F2FD !important;
        border-left: 4px solid #64B5F6 !important;
        color: #1976D2 !important;
    }
    
    .stInfo {
        background: #E3F2FD !important;
        border-left: 4px solid #64B5F6 !important;
        color: #1976D2 !important;
    }
    
    .stWarning {
        background: #E3F2FD !important;
        border-left: 4px solid #64B5F6 !important;
        color: #1976D2 !important;
    }
    
    .stError {
        background: #ffebee !important;
        border-left: 4px solid #f44336 !important;
        color: #c62828 !important;
    }
    
    /* Sharp containers - transparent, no boxes */
    [data-testid="stVerticalBlock"] > div {
        background: transparent !important;
        border-radius: 0 !important;
        padding: 0 !important;
        border: none !important;
        box-shadow: none !important;
    }
    
    /* Radio buttons enhancement */
    .stRadio > label {
        color: #37474f !important;
        font-weight: 500 !important;
        font-size: 16px !important;
    }
    
    .stRadio [role="radiogroup"] {
        gap: 12px !important;
    }
    
    /* Professional separators */
    hr {
        border: none !important;
        height: 1px !important;
        background: linear-gradient(90deg, transparent, #e0e0e0, transparent) !important;
        margin: 24px 0 !important;
    }
    
    /* Table styling for markdown tables */
    table {
        background: #ffffff !important;
        border-radius: 8px !important;
        border: 1px solid #e0e0e0 !important;
    }
    
    th {
        background: #e3f2fd !important;
        color: #1565c0 !important;
        font-weight: 600 !important;
        padding: 12px !important;
    }
    
    td {
        color: #37474f !important;
        padding: 10px 12px !important;
        border-bottom: 1px solid #f5f5f5 !important;
    }
    
    /* Image quality enhancement */
    img {
        image-rendering: -webkit-optimize-contrast;
        image-rendering: crisp-edges;
    }
    
    /* Spinner/loading enhancement */
    .stSpinner > div {
        border-color: #4285f4 !important;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []

# Professional header with logos - Enhanced visibility
st.markdown("""
<div style='background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%); 
            border-radius: 16px; 
            padding: 32px 24px; 
            margin-bottom: 32px;
            border: 3px solid #1976D2;
            box-shadow: 0 8px 24px rgba(25, 118, 210, 0.15);
            position: relative;
            overflow: hidden;'>
    <div style='position: absolute; top: 0; left: 0; right: 0; height: 4px; 
                background: linear-gradient(90deg, #1976D2 0%, #4285F4 50%, #1976D2 100%);'></div>
""", unsafe_allow_html=True)

col_logo1, col_title, col_logo2 = st.columns([1, 3, 1])

with col_logo1:
    st.image("logo/cisco.png", width=150)

with col_title:
    st.markdown("""
    <div style='text-align: center; padding-top: 10px;'>
        <h1 style='color: #1976D2; 
                   margin: 0; 
                   font-size: 36px; 
                   font-weight: 800;
                   letter-spacing: -0.5px;
                   text-shadow: 0 2px 4px rgba(25, 118, 210, 0.1);'>
            Cisco & <span style='color: #4285F4; font-weight: 700;'>Google</span> <span style='color: #1976D2;'>Cloud</span>
        </h1>
        <p style='color: #1976D2; 
                  margin: 12px 0 0 0; 
                  font-size: 18px; 
                  font-weight: 600;
                  letter-spacing: 2px;
                  text-transform: uppercase;'>
            🏆 AGENTIC AI HACKATHON 🏆
        </p>
        <div style='margin-top: 8px; padding: 8px 16px; background: #E3F2FD; 
                    border-radius: 20px; display: inline-block; border: 1px solid #B3E5FC;'>
            <span style='color: #1976D2; font-size: 14px; font-weight: 500;'>
                🚀 A2A Weather Agent Demo
            </span>
        </div>
    </div>
    """, unsafe_allow_html=True)

with col_logo2:
    st.image("logo/google cloud.png", width=150)

st.markdown("</div>", unsafe_allow_html=True)

# Title and description with professional styling
st.markdown("""
<div style='background: #ffffff; 
            border-radius: 12px; 
            padding: 20px;
            margin-bottom: 24px;
            border-left: 4px solid #4285f4;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);'>
    <h2 style='color: #1565c0; margin-top: 0; font-size: 28px;'>🌐 Location Intelligence</h2>
    <p style='color: #546e7a; line-height: 1.8; margin-bottom: 0;'>
        Enterprise-grade multi-agent system powered by <strong>Google Gemini AI, Google ADK, A2A and BigQuery</strong>
    </p>
</div>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    # Settings header
    st.markdown("""
    <div style='padding: 12px 0; margin-bottom: 20px;'>
        <h2 style='color: #37474f; font-size: 24px; margin: 0;'>⚙️ Settings</h2>
    </div>
    """, unsafe_allow_html=True)
    
    # Gemini Model Section
    st.markdown("""
    <div style='padding: 12px 0; margin-bottom: 12px;'>
        <h3 style='color: #37474f; font-size: 18px; margin: 0;'>🤖 Gemini Model</h3>
    </div>
    """, unsafe_allow_html=True)
    
    # Model selection dropdown
    if 'selected_model' not in st.session_state:
        st.session_state.selected_model = 'gemini-2.0-flash-exp'
    
    model_options = {
        "gemini-2.0-flash-exp": "Gemini 2.0 Flash (Experimental)",
        "gemini-1.5-flash-latest": "Gemini 1.5 Flash",
        "gemini-1.5-pro-latest": "Gemini 1.5 Pro"
    }
    
    selected_model = st.selectbox(
        "Select Model",
        list(model_options.keys()),
        format_func=lambda x: model_options[x],
        index=0,
        key="model_selector",
        help="Choose the Gemini model for response generation"
    )
    
    # Store selected model in session state
    st.session_state.selected_model = selected_model
    
    st.markdown("---")
    
    # Sample Queries Section
    st.markdown("""
    <div style='padding: 12px 0; margin-bottom: 12px;'>
        <h3 style='color: #1976D2; font-size: 18px; margin: 0;'>📝 Sample Queries</h3>
        <p style='color: #1976D2; font-size: 13px; margin: 4px 0 8px 0;'>Click any option below (clears chat for fresh start)</p>
    </div>
    """, unsafe_allow_html=True)
    
    sample_queries = [
        "What's the weather in Paris?",
        "Air quality in Los Angeles",
        "Check air pollution in Beijing",
        "New York air quality and weather",
        "What's the AQI in San Francisco?",
        "Air quality forecast for Chicago"
    ]
    
    # Display sample queries as clickable buttons
    for i, sample in enumerate(sample_queries):
        if st.button(
            sample,
            key=f"sample_query_{i}",
            use_container_width=True,
            help="Click to use this query (clears chat history for fresh start)"
        ):
            # Clear chat history when switching to a new query option
            st.session_state.chat_history = []
            st.session_state.selected_query = sample
            st.rerun()
    
    st.markdown("---")
    
    if st.button("🗑️ Clear Chat History", use_container_width=True):
        st.session_state.chat_history = []
        st.rerun()
    
    if st.button("🔄 Fix HTML Display", use_container_width=True):
        st.session_state.chat_history = []
        # Force a complete refresh
        st.cache_data.clear()
        st.rerun()
    
    # Emergency HTML fix for browser cache issues
    if st.button("🚨 EMERGENCY HTML FIX", use_container_width=True, type="primary"):
        # Force clear all HTML-related session state
        keys_to_clear = [key for key in st.session_state.keys() if 'html' in key.lower() or 'response' in key.lower()]
        for key in keys_to_clear:
            del st.session_state[key]
        
        # Reset conversation display state
        if 'chat_history' in st.session_state:
            # Keep data but force HTML regeneration
            st.session_state.chat_history = st.session_state.chat_history
        
        # Clear all caches
        st.cache_data.clear()
        st.cache_resource.clear()
        
        # Force browser to reload page
        st.rerun()
        st.success("HTML display reset! Page will reload...")
    
    # HTML Debug information
    if st.button("🔍 HTML DEBUG INFO", use_container_width=True):
        st.write("Debug Info:")
        st.write(f"Chat entries: {len(st.session_state.get('chat_history', []))}")
        
        if st.session_state.get('chat_history'):
            last_entry = st.session_state.chat_history[-1]
            response = last_entry.get('response', '')
            st.write(f"Last response type: {type(response)}")
            st.write(f"Last response length: {len(str(response))}")
            
            # Check if response contains HTML
            if '<div' in str(response):
                st.error("⚠️ FOUND HTML IN RESPONSE DATA - THIS IS THE ISSUE!")
                st.write("Response preview:")
                st.code(str(response)[:200] + "...")
            else:
                st.success("✅ Response data is clean text")
                st.write("Response preview:")
                st.code(str(response)[:200] + "...")

# Main content area
col1, col2 = st.columns([2, 1])

# Initialize input_method variable (will be set below)
if 'input_method' not in st.session_state:
    st.session_state.input_method = "🗣️ Natural Language Query"

with col1:
    # Custom CSS for enhanced radio button styling
    st.markdown("""
    <style>
    /* Radio button container styling */
    div[data-testid="stRadio"] {
        background: linear-gradient(90deg, #f0f8ff 0%, #e6f3ff 100%);
        padding: 20px;
        border-radius: 15px;
        border: 2px solid #4A90E2;
        margin: 10px 0;
    }

    /* Radio button labels */
    div[data-testid="stRadio"] label {
        font-weight: 600;
        font-size: 16px;
        color: #2C3E50;
        padding: 10px 15px;
        margin: 5px;
        border-radius: 8px;
        transition: all 0.3s ease;
        cursor: pointer;
    }

    /* Hover effects */
    div[data-testid="stRadio"] label:hover {
        background-color: rgba(74, 144, 226, 0.1);
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.1);
    }

    /* Selected radio button */
    div[data-testid="stRadio"] input[type="radio"]:checked + label {
        background: linear-gradient(45deg, #4A90E2, #357ABD);
        color: white;
        box-shadow: 0 6px 12px rgba(74, 144, 226, 0.3);
    }

    /* Input method help text */
    .stRadio [data-testid="stMarkdownContainer"] {
        font-size: 14px;
        color: #7F8C8D;
        margin-top: 8px;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Input Method Selection
    st.markdown("""
    <div style='padding: 12px 0; margin-bottom: 20px;'>
        <h2 style='color: #1976D2; font-size: 24px; margin: 0;'>🎯 Select Your Preferred Input Method</h2>
        <p style='color: #546e7a; font-size: 14px; margin: 8px 0 0 0;'>Choose how you want to interact with the A2A Weather Intelligence System</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Radio button for input method selection
    input_method = st.radio(
        "",  # No label since we have custom header
        options=[
            "🗣️ Natural Language Query", 
            "📮 ZIP Code Lookup"
        ],
        index=0 if st.session_state.get("input_method", "🗣️ Natural Language Query") == "🗣️ Natural Language Query" else 1,
        horizontal=True,
        help="Natural Language: Ask questions like 'What's the weather in Manhattan?' | ZIP Code: Enter specific ZIP codes like '10001'",
        key="input_method_radio"
    )
    
    # Update session state based on selection
    if input_method != st.session_state.get("input_method"):
        st.session_state.input_method = input_method
        
        # Clear relevant session data when switching modes
        if input_method == "🗣️ Natural Language Query":
            # Clear ZIP-related session state
            keys_to_clear = ['zip_input', 'country_select_zip', 'zip_results']
            for key in keys_to_clear:
                if key in st.session_state:
                    del st.session_state[key]
        else:  # ZIP Code Lookup
            # Clear query-related session state
            keys_to_clear = ['query_input', 'agent_select', 'chat_history']
            for key in keys_to_clear:
                if key in st.session_state:
                    if key == 'chat_history':
                        st.session_state[key] = []
                    else:
                        del st.session_state[key]
        
        st.rerun()  # Refresh to update UI
    
    # Display current selection with status
    if input_method == "🗣️ Natural Language Query":
        st.info("🗣️ **Current Mode**: Natural Language Query - Perfect for conversational weather queries")
    else:
        st.info("📮 **Current Mode**: ZIP Code Lookup - Comprehensive analysis with 6-agent coordination")
    
    st.markdown("---")
    
    # Initialize variables
    submit_button = False
    submit_zip_button = False
    user_query = None
    city = None
    agent_type = "weather"
    zip_code = None
    country_code = None
    
    if input_method == "🗣️ Natural Language Query":
        # Query input - use selected sample as default if available
        default_query = st.session_state.get('selected_query', '')
        user_query = st.text_input(
            "Enter your query:",
            value=default_query,
            placeholder="e.g., What's the weather in Paris?",
            key="query_input"
        )
        
        # Agent type selection - simplified to Auto-detect only for better UX
        agent_type = "Auto-detect"  # Always use auto-detect for better user experience
        
        # Submit button
        submit_button = st.button("🚀 Submit Query", type="primary", use_container_width=True, key="submit_query")
    
    elif input_method == "📮 ZIP Code Lookup":  # Only show ZIP code section when explicitly selected
        st.markdown("### 📮 Enter ZIP Code for Weather & Air Quality")
        st.markdown("This will automatically identify the city and coordinates, then display both weather and air quality information.")
        
        # ZIP code input
        zip_code = st.text_input(
            "ZIP Code:",
            placeholder="e.g., 10001, 90210, 60601",
            key="zip_input",
            max_chars=5
        )
        
        # Country code selection (optional)
        country_code = st.selectbox(
            "Country Code (optional):",
            ["US", "GB", "CA", "AU", "DE", "FR", "IT", "ES", "JP", "IN", "CN", "BR", "MX", "NL", "SE", "NO", "DK", "FI"],
            index=0,
            key="country_select_zip",
            help="Default is US for ZIP codes"
        )
        
        # Submit button for ZIP
        submit_zip_button = st.button("📝 Submit", type="primary", use_container_width=True, key="submit_zip")

with col2:
    st.header("📈 Query Statistics")
    
    total_queries = len(st.session_state.chat_history)
    weather_queries = sum(1 for msg in st.session_state.chat_history if 'weather' in msg.get('intent', ''))
    air_quality_queries = sum(1 for msg in st.session_state.chat_history if 'air_quality' in msg.get('intent', ''))
    
    col_stat1, col_stat2, col_stat3 = st.columns(3)
    with col_stat1:
        st.metric("Total Queries", total_queries)
    with col_stat2:
        st.metric("Weather Queries", weather_queries)
    with col_stat3:
        st.metric("Air Quality Queries", air_quality_queries)

# Process ZIP code query
if submit_zip_button and zip_code:
    with st.spinner("🔄 Processing comprehensive ZIP code analysis..."):
        try:
            # Create a query that will trigger comprehensive multi-agent workflow
            if country_code:
                country_input = country_code.lower()
            else:
                country_input = "us"
            
            # Clear previous ZIP results for clean display
            if 'zip_results' in st.session_state:
                del st.session_state.zip_results
            
            # Route to comprehensive ZIP orchestration
            from adk_orchestrator import route_comprehensive_zip_analysis
            response_data = route_comprehensive_zip_analysis(zip_code, country_input, st.session_state.selected_model)
            
            # Store comprehensive ZIP results
            st.session_state.zip_results = {
                "zip_code": zip_code,
                "country": country_code if country_code else 'US',
                "response_data": response_data,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            # Success message
            st.success("✅ Comprehensive multi-agent ZIP code analysis complete! See results below.")
                
        except Exception as e:
            st.error(f"❌ Error processing ZIP code: {str(e)}")
            st.exception(e)

# Process query
if submit_button and user_query:
    with st.spinner("🔄 Analyzing your query and routing to the best agent..."):
        try:
            # For natural language queries, no city or country_code needed initially
            city = None
            country_code = None
            full_query = user_query
            
            # Enhanced intelligent agent detection with keyword analysis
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
            
            # Determine primary intent and route accordingly
            response_data = None
            agent_name = ""
            tool_used = ""
            intent = ""
            
            elif is_historical_query:
                # Route to Historical Trends Agent
                st.info("🔍 **Detected**: Historical/Climate Trends Query → Routing to Historical Trends Agent")
                from adk_orchestrator import route_to_historical_trends_agent
                response_data = route_to_historical_trends_agent(full_query, selected_model)
                
                if isinstance(response_data, dict):
                    response_text = response_data.get('formatted_response', str(response_data))
                    agent_name = "🤖 Root Agent → A2A Historical Trends Agent"
                    tool_used = "🛠️ Historical Climate Analysis (with AI insights)"
                    intent = "historical_trends"
                else:
                    response_text = str(response_data)
                    agent_name = "🤖 A2A Historical Trends Agent"
                    tool_used = "🛠️ Climate Data Analysis"
                    intent = "historical_trends"
                
            elif is_weather_query and is_air_quality_query and AIR_QUALITY_AVAILABLE:
                # Combined weather + air quality query
                st.info("🔍 **Detected**: Combined Weather & Air Quality Query → Enhanced Multi-Agent Routing")
                from adk_orchestrator import route_to_air_quality_agent
                response_data = route_to_air_quality_agent(full_query, selected_model)
                
                if isinstance(response_data, dict):
                    response_text = response_data.get('formatted_response', str(response_data))
                    agent_name = "🤖 Root Agent → Enhanced A2A Air Quality + Weather"
                    tool_used = "🛠️ Enhanced Air Quality Routing (with Weather Context & LLM Polish)"
                    intent = "air_quality_and_weather"
                else:
                    response_text = str(response_data)
                    agent_name = "🤖 Root Agent → A2A Air Quality Agent"
                    tool_used = "🛠️ Air Quality MCP Tools"
                    intent = "air_quality_and_weather"
                    
            elif is_weather_query:
                # Pure weather query
                st.info("🔍 **Detected**: Weather Query → Routing to Weather Agent")
                response_data = route_to_weather_agent(full_query, selected_model)
                
                if isinstance(response_data, dict):
                    response_text = response_data.get('formatted_response', str(response_data))
                    alerts = response_data.get('alerts')
                    news = response_data.get('news')
                    agent_name = "🤖 Root Agent → A2A Weather Agent"
                    tool_used = "🛠️ MCP Weather Tools (with LLM Polish)"
                    intent = "weather"
                else:
                    response_text = str(response_data)
                    alerts = None
                    news = None
                    agent_name = "🤖 A2A Weather Agent"
                    tool_used = "🛠️ Weather Data Retrieval"
                    intent = "weather"
                    
            elif is_air_quality_query and AIR_QUALITY_AVAILABLE:
                # Pure air quality query
                st.info("🔍 **Detected**: Air Quality Query → Routing to Air Quality Agent")
                response_data = cached_route_to_air_quality_agent(full_query, st.session_state.selected_model)
                
                if isinstance(response_data, dict):
                    response_text = response_data.get('formatted_response', str(response_data))
                    agent_name = "🤖 Root Agent → A2A Air Quality Agent"
                    tool_used = "🛠️ Air Quality MCP Tools (with LLM Polish)"
                    intent = "air_quality"
                else:
                    response_text = str(response_data)
                    agent_name = "🤖 A2A Air Quality Agent"
                    tool_used = "🛠️ Air Quality MCP Tools"
                    intent = "air_quality"
                    
            elif is_news_query:
                # News/Events query
                st.info("🔍 **Detected**: News/Events Query → Routing to News Agent")
                response_data = cached_route_to_news_agent(full_query, st.session_state.selected_model)
                
                if isinstance(response_data, dict):
                    response_text = response_data.get('formatted_response', str(response_data))
                    agent_name = "🤖 Root Agent → GNews Agent"
                    tool_used = "🛠️ News Search & Analysis"
                    intent = "news"
                else:
                    response_text = str(response_data)
                    agent_name = "🤖 GNews Agent"
                    tool_used = "🛠️ Local News Retrieval"
                    intent = "news"
                    
            else:
                # Fallback - try weather agent as default for unclassified queries
                st.info("🔍 **Detected**: General Query → Trying Weather Agent as default")
                response_data = cached_route_to_weather_agent(full_query, st.session_state.selected_model)
                
                if isinstance(response_data, dict):
                    response_text = response_data.get('formatted_response', str(response_data))
                    agent_name = "🤖 Root Agent → A2A Weather Agent (Fallback)"
                    tool_used = "🛠️ General Query Processing"
                    intent = "general"
                else:
                    response_text = str(response_data)
                    agent_name = "🤖 A2A Weather Agent (Fallback)"
                    tool_used = "🛠️ General Processing"
                    intent = "general"
            
            # Ensure we have a valid response
            if response_text and "❌" not in response_text:
                # Store in chat history
                chat_entry = {
                    "query": user_query,
                    "city": city,
                    "intent": intent,
                    "agent": agent_name,
                    "tool_used": tool_used,
                    "response": response_text,
                    "alerts": response_data.get('alerts') if isinstance(response_data, dict) else None,
                    "news": response_data.get('news') if isinstance(response_data, dict) else None,
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
                st.session_state.chat_history.append(chat_entry)
                
                # Display success with agent info
                st.success(f"✅ Query processed successfully! Agent used: {agent_name}")
            else:
                st.error("❌ Unable to process your query. Please try rephrasing or check your input.")
                
        except Exception as e:
            st.error(f"❌ Error processing query: {str(e)}")
            print(f"Query processing error: {e}")  # For debugging

@st.cache_data(ttl=1800, show_spinner=False)  # Cache for 30 minutes
def refine_response_with_llm(response_text, query, agent_type="weather"):
    """
    Refine the agent response using LLM for better readability and formatting
    """
    try:
        # IMPORTANT: Skip LLM refinement if response contains news content
        # to preserve news headlines and formatting
        if '📰' in response_text or 'LATEST WEATHER NEWS' in response_text or 'GNews API' in response_text:
            print("DEBUG: Skipping LLM refinement to preserve news content")
            return response_text
            
        import os
        import google.generativeai as genai
        
        # Get API key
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
            return response_text  # Return original if no API key
        
        # Configure Gemini
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.0-flash-exp')
        
        # Clean the response text first to handle JSON/HTML artifacts
        cleaned_response = response_text
        
        # Remove HTML tags and clean up JSON artifacts
        import re
        cleaned_response = re.sub(r'<[^>]+>', '', cleaned_response)  # Remove HTML tags
        cleaned_response = re.sub(r'\{[^}]*"success"[^}]*\}', '', cleaned_response)  # Remove JSON metadata
        cleaned_response = re.sub(r'Air Quality Data \(MCP Server\):[^\n]*\n', '', cleaned_response)  # Remove raw data headers
        cleaned_response = cleaned_response.replace('</div>', '').strip()  # Remove stray HTML
        
        # Create refinement prompt based on agent type
        if agent_type == "air_quality":
            refinement_prompt = f"""Transform this air quality information into a clean, user-friendly format.

Content to improve: {cleaned_response}

Create a well-structured air quality report with:
🌬️ **AIR QUALITY STATUS**
- Current AQI level with clear description
- Location information

🔬 **POLLUTANT ANALYSIS** 
- Key pollutants with simple explanations
- What the numbers mean for health

💡 **HEALTH RECOMMENDATIONS**
- Practical advice for current conditions
- Special guidance for sensitive groups

📍 **DATA SOURCE**
- Brief note about data origin

IMPORTANT: Return ONLY the formatted air quality report. No explanations, code blocks, or meta-commentary."""
        
        else:  # weather agent
            refinement_prompt = f"""Refine this weather response to make it more conversational and user-friendly.

Original Response: {response_text}

IMPORTANT: Return ONLY the refined response content. Do not include any explanations, code blocks, or meta-commentary. Just return the improved weather information directly.

Make it:
- More conversational and friendly
- Well-organized with clear sections
- Easy to scan with bullet points
- Include weather emojis (☀️, 🌡️, 💨, 🌧️)
- Highlight any alerts or important info
- Keep all data but make it more accessible
- Add helpful context for weather conditions
- **CRITICAL: If the response contains news headlines with 📰 emojis, preserve them EXACTLY as they appear. Do not remove, modify, or reformat any news content.**
- **PRESERVE: All news articles, sources, and attribution lines (like "Data from MCP Weather Server → GNews API")**"""
        
        # Get refined response
        response = model.generate_content(refinement_prompt)
        refined_text = response.text.strip()
        
        # Clean up any markdown artifacts
        refined_text = refined_text.replace('```markdown', '').replace('```', '').strip()
        
        # Remove any meta-commentary that might have been included
        lines = refined_text.split('\n')
        cleaned_lines = []
        for line in lines:
            # Skip lines that look like explanations or meta-commentary
            if not (line.strip().startswith('Key improvements') or 
                   line.strip().startswith('This refined response') or
                   line.strip().startswith('Improvements made:') or
                   'improvements and explanations:' in line.lower()):
                cleaned_lines.append(line)
        
        refined_text = '\n'.join(cleaned_lines).strip()
        
        # Ensure the refined response is substantially better than original
        if len(refined_text) > 50 and refined_text != response_text:
            return refined_text
        else:
            return response_text
            
    except Exception as e:
        print(f"LLM refinement failed: {str(e)}")
        return response_text  # Return original on error

# Display structured ZIP code results if available
if 'zip_results' in st.session_state:
    zip_data = st.session_state.zip_results
    
    # ZIP Code Header
    st.markdown("---")
    st.markdown(f"""
    <div style='text-align: center; padding: 20px; background: linear-gradient(135deg, #1976D2, #1565C0); 
                border-radius: 12px; margin-bottom: 30px; color: white; box-shadow: 0 4px 12px rgba(25, 118, 210, 0.3);'>
        <h2 style='margin: 0; font-size: 28px;'>📍 ZIP Code Analysis: {zip_data['zip_code']}</h2>
        <p style='margin: 5px 0 0 0; opacity: 0.9; font-size: 16px;'>
            {zip_data['country']} • Generated on {zip_data['timestamp']}
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Parse the multi-agent response data
    response_data = zip_data.get('response_data', {})
    agents_results = response_data.get('results', {})
    location_name = response_data.get('location_name', f"ZIP {zip_data['zip_code']}")
    coordinates = response_data.get('coordinates')
    
    # Create three columns for the sections
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col1:
        st.markdown("""
        <div style='background: linear-gradient(135deg, #E3F2FD, #BBDEFB); padding: 20px; border-radius: 12px; 
                    border-left: 4px solid #2196F3; margin-bottom: 20px; box-shadow: 0 2px 8px rgba(33, 150, 243, 0.1);'>
            <h3 style='color: #1565C0; margin: 0 0 15px 0; font-size: 20px;'>🌤️ Weather Information</h3>
        """, unsafe_allow_html=True)
        
        # Extract weather info from weather agent response
        weather_agent_result = agents_results.get('weather', {})
        if weather_agent_result.get('status') == 'success':
            weather_info = weather_agent_result.get('result', {}).get('response', 'Weather data processing...')
        else:
            weather_info = f"❌ Weather data unavailable\n{weather_agent_result.get('result', {}).get('response', 'Error retrieving weather')}"
        
        st.markdown(f"""
        <div style='background: white; padding: 15px; border-radius: 8px; margin-top: 10px; border: 1px solid #E3F2FD;'>
            <div style='white-space: pre-wrap; font-family: "Inter", sans-serif; margin: 0; font-size: 14px; line-height: 1.6;'>{weather_info}</div>
        </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div style='background: linear-gradient(135deg, #E8F5E8, #C8E6C9); padding: 20px; border-radius: 12px; 
                    border-left: 4px solid #4CAF50; margin-bottom: 20px; box-shadow: 0 2px 8px rgba(76, 175, 80, 0.1);'>
            <h3 style='color: #2E7D32; margin: 0 0 15px 0; font-size: 20px;'>🌬️ Air Quality</h3>
        """, unsafe_allow_html=True)
        
        # Extract air quality info from air quality agent response
        air_quality_agent_result = agents_results.get('air_quality', {})
        if air_quality_agent_result.get('status') == 'success':
            air_quality_info = air_quality_agent_result.get('result', {}).get('response', 'Air quality data processing...')
        else:
            air_quality_info = f"❌ Air quality data unavailable\n{air_quality_agent_result.get('response', 'Error retrieving air quality data')}"
        
        st.markdown(f"""
        <div style='background: white; padding: 15px; border-radius: 8px; margin-top: 10px; border: 1px solid #E8F5E8;'>
            <div style='white-space: pre-wrap; font-family: "Inter", sans-serif; margin: 0; font-size: 14px; line-height: 1.6;'>{air_quality_info}</div>
        </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div style='background: linear-gradient(135deg, #FFF3E0, #FFCC02); padding: 20px; border-radius: 12px; 
                    border-left: 4px solid #FF9800; margin-bottom: 20px; box-shadow: 0 2px 8px rgba(255, 152, 0, 0.1);'>
            <h3 style='color: #E65100; margin: 0 0 15px 0; font-size: 20px;'>📈 Historical Trends</h3>
        """, unsafe_allow_html=True)
        
        # Enhanced Historical Trends with A2A Agent Integration and Charts
        st.markdown("""
            <div style='background: linear-gradient(135deg, #FFF3E0 0%, #FFE0B2 100%); padding: 20px; border-radius: 10px; 
                    border-left: 4px solid #FF9800; margin-bottom: 20px; box-shadow: 0 2px 8px rgba(255, 152, 0, 0.1);'>
        """, unsafe_allow_html=True)
        
        # Get comprehensive analysis from Historical Trends Agent
        trends_agent_result = agents_results.get('historical_trends', {})
        
        # Generate and Display Interactive Charts
        try:
            # Generate basic historical data for charts
            weather_data, aqi_data = generate_historical_data_cached(location_name, coordinates)
            
            # Create enhanced historical trends charts with A2A data integration
            temp_fig, precip_fig, summary_fig = create_historical_trends_charts_cached(location_name)
            
            # Display charts
            st.markdown("### 📊 Interactive Historical Trends")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.plotly_chart(temp_fig, use_container_width=True)
                # Weather metrics
                avg_temp = weather_data['Temperature'].mean()
                max_temp = weather_data['Temperature'].max()
                min_temp = weather_data['Temperature'].min()
                st.metric("Average Temperature", f"{avg_temp:.1f}°F", 
                         delta=f"Range: {min_temp:.1f}°F to {max_temp:.1f}°F")
            
            with col2:
                st.plotly_chart(precip_fig, use_container_width=True)
                # Precipitation metrics
                total_precip = weather_data['Precipitation'].sum()
                avg_precip = weather_data['Precipitation'].mean()
                st.metric("Total Precipitation", f"{total_precip:.2f} inches", 
                         delta=f"Daily avg: {avg_precip:.3f} inches")
            
            # Display comprehensive summary chart
            st.plotly_chart(summary_fig, use_container_width=True)
            
            # Air quality summary
            col3, col4 = st.columns(2)
            with col3:
                avg_aqi = aqi_data['AQI'].mean()
                max_aqi = aqi_data['AQI'].max()
                aqi_status = "Good" if avg_aqi <= 50 else "Moderate" if avg_aqi <= 100 else "Unhealthy"
                st.metric("Average AQI", f"{avg_aqi:.0f}", delta=f"Status: {aqi_status}")
            
            with col4:
                pm25_avg = aqi_data['PM2.5'].mean()
                st.metric("Average PM2.5", f"{pm25_avg:.1f} μg/m³")
            
            # Try to get enhanced analysis from A2A Historical Trends Agent
            try:
                from a2a_historical_trends_agent import HistoricalTrendsA2AApp, analyze_temperature_trends, analyze_precipitation_trends
                
                st.markdown("### 🔬 Advanced Climate Insights")
                
                # Get temperature analysis
                temp_analysis = analyze_temperature_trends(location_name, 10)
                if temp_analysis.get('success'):
                    temp_insights = temp_analysis.get('summary', 'Temperature analysis completed.')
                    st.info(f"🌡️ **Temperature Trends**: {temp_insights}")
                
                # Get precipitation analysis
                precip_analysis = analyze_precipitation_trends(location_name, 10)
                if precip_analysis.get('success'):
                    precip_insights = precip_analysis.get('summary', 'Precipitation analysis completed.')
                    st.info(f"💧 **Precipitation Patterns**: {precip_insights}")
                
                # Additional comprehensive analysis
                trends_app = HistoricalTrendsA2AApp()
                comprehensive_request = {
                    "query": f"Provide detailed climate change insights and projections for {location_name}",
                    "metadata": {"sender": "streamlit_app", "timestamp": "2025-11-17T00:00:00Z"}
                }
                comprehensive_response = trends_app.handle_request(comprehensive_request)
                
                if comprehensive_response.get('status') == 'success':
                    comprehensive_data = comprehensive_response.get('result', {}).get('response', '')
                    if comprehensive_data and len(comprehensive_data) > 100:
                        st.markdown("""
                        <div style='background: #FFF8E1; padding: 15px; border-radius: 8px; margin: 15px 0; border-left: 4px solid #FFA726;'>
                            <h5 style='color: #F57C00; margin-top: 0;'>� Enhanced Climate Projections</h5>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        st.markdown(f"""
                        <div style='background: white; padding: 15px; border-radius: 8px; margin-top: 10px; border: 1px solid #FFF8E1;'>
                            <div style='white-space: pre-wrap; font-family: "Inter", sans-serif; margin: 0; font-size: 14px; line-height: 1.6;'>{comprehensive_data}</div>
                        </div>
                        """, unsafe_allow_html=True)
                        
            except Exception as e:
                st.warning(f"Advanced climate analysis temporarily unavailable: {str(e)}")
        
        except Exception as e:
            st.error(f"Error generating historical trends charts: {str(e)}")
            
            # Fallback display
            st.info("📊 Historical trends visualization is being prepared. Please try again in a moment.")
        
        st.markdown("</div>", unsafe_allow_html=True)
    
    # Enhanced Local News & Events section with GNews Agent
    st.markdown("---")
    st.markdown("""
    <div style='background: linear-gradient(135deg, #F3E5F5, #E1BEE7); padding: 20px; border-radius: 12px; 
                border-left: 4px solid #9C27B0; margin-bottom: 20px; box-shadow: 0 2px 8px rgba(156, 39, 176, 0.1);'>
        <h3 style='color: #6A1B9A; margin: 0 0 15px 0; font-size: 20px;'>📰 Local News & Events</h3>
    """, unsafe_allow_html=True)
    
    # Get location-specific news using GNews Agent
    with st.spinner("📰 Fetching local news and events..."):
        # Determine location for news query
        if coordinates and location_name:
            location_context = location_name
            location_type = "zip" if zip_data.get('zip_code') else "city"
        elif zip_data.get('zip_code'):
            location_context = f"ZIP {zip_data['zip_code']}"
            location_type = "zip"
        else:
            location_context = location_name or "general area"
            location_type = "city"
        
        # Fetch local news
        news_result = fetch_local_news(location_context, location_type, max_results=5)
        
        if news_result['status'] == 'success':
            articles = news_result.get('articles', [])
            formatted_response = news_result.get('formatted_response', '')
            
            if articles and len(articles) > 0:
                # Add location context to the news
                location_note = f"**📍 Showing local news for: {location_context}**\n\n"
                news_info = location_note + formatted_response
                
                # Add source attribution
                source_info = news_result.get('source', 'GNews API via A2A News Agent')
                mock_mode = news_result.get('mock_mode', False)
                
                if mock_mode:
                    news_info += f"\n\n*⚠️ Demo mode: Showing sample news data. Connect to MCP server for real local news from {source_info}*"
                else:
                    news_info += f"\n\n*📡 Real-time local news from {source_info}*"
                    
            else:
                news_info = f"**📍 Location: {location_context}**\n\n🔍 No local news found for this area. Try checking major news sources directly or expand your search to nearby cities."
        
        else:
            # Error from news fetch
            news_info = news_result.get('formatted_response', f"❌ Unable to fetch local news for {location_context}")
    
    # Display the news content
    st.markdown(f"""
    <div style='background: white; padding: 15px; border-radius: 8px; margin-top: 10px; border: 1px solid #F3E5F5;'>
        <div style='white-space: pre-wrap; font-family: "Inter", sans-serif; margin: 0; font-size: 14px; line-height: 1.6;'>{news_info}</div>
    </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Show agent workflow summary  
    if response_data.get('status') == 'success':
        st.markdown("---")
        st.info(f"""
        🤖 **Multi-Agent Workflow Completed**
        
        **Location:** {location_name}  
        **Coordinates:** {f"{coordinates['latitude']:.4f}, {coordinates['longitude']:.4f}" if coordinates else "Not resolved"}
        **Agents Used:** {', '.join(response_data.get('agents_used', []))}
        **Processing Time:** {response_data.get('timestamp', 'Unknown')}
        
        **Workflow:** Root Agent → Weather + Geocoding → Coordinates to News + Air Quality + Historical Trends → LLM Formatting
        """)
    
    # Add action buttons for ZIP code results
    st.markdown("---")
    col_btn1, col_btn2, col_btn3, col_btn4 = st.columns(4)
    
    with col_btn1:
        if st.button("🔄 Refresh Data", use_container_width=True):
            # Re-run the ZIP code query
            st.rerun()
    
    with col_btn2:
        if st.button("📊 View Raw Response", use_container_width=True):
            with st.expander("Raw Multi-Agent Response Data"):
                st.json(response_data)
    
    with col_btn3:
        if st.button("🗑️ Clear ZIP Results", use_container_width=True):
            del st.session_state.zip_results
            st.rerun()
    
    with col_btn4:
        if st.button("💾 Export Data", use_container_width=True):
            # Create downloadable data - gather info from all sections
            weather_agent_result = agents_results.get('weather', {})
            if weather_agent_result.get('status') == 'success':
                weather_info = weather_agent_result.get('result', {}).get('response', 'Weather data processing...')
            else:
                weather_info = f"❌ Weather data unavailable\n{weather_agent_result.get('result', {}).get('response', 'Error retrieving weather')}"
            
            air_quality_agent_result = agents_results.get('air_quality', {})
            if air_quality_agent_result.get('status') == 'success':
                air_quality_info = air_quality_agent_result.get('result', {}).get('response', 'Air quality data processing...')
            else:
                air_quality_info = f"❌ Air quality data unavailable\n{air_quality_agent_result.get('response', 'Error retrieving air quality data')}"
            
            trends_agent_result = agents_results.get('historical_trends', {})
            if trends_agent_result.get('status') == 'success':
                historical_info = trends_agent_result.get('result', {}).get('response', 'Historical trends data processing...')
            else:
                historical_info = f"📊 Historical trends analysis pending"
            
            # Get news info from fetch_local_news results
            try:
                news_result = fetch_local_news(location_name, "city" if not zip_data.get('zip_code') else "zip", 5)
                if news_result.get('status') == 'success':
                    news_info = f"📰 Local News Summary:\n{len(news_result.get('articles', []))} articles found"
                    for i, article in enumerate(news_result.get('articles', [])[:3], 1):
                        news_info += f"\n{i}. {article.get('title', 'No title')}"
                else:
                    news_info = "📰 Local news data unavailable"
            except:
                news_info = "📰 Local news data unavailable"
            
            export_data = {
                "zip_code": zip_data['zip_code'],
                "country": zip_data['country'], 
                "location_name": location_name,
                "coordinates": coordinates,
                "timestamp": zip_data['timestamp'],
                "weather_info": weather_info,
                "air_quality_info": air_quality_info,
                "historical_info": historical_info,
                "news_info": news_info,
                "agents_used": response_data.get('agents_used', []),
                "raw_multi_agent_response": response_data
            }
            import json
            json_data = json.dumps(export_data, indent=2)
            st.download_button(
                label="Download JSON",
                data=json_data,
                file_name=f"weather_analysis_{zip_data['zip_code']}.json",
                mime="application/json"
            )

# Display conversation history only if ZIP results are NOT being displayed
if 'zip_results' not in st.session_state and st.session_state.chat_history:
    # Show chat in conversation style (most recent at top)
    for i, entry in enumerate(reversed(st.session_state.chat_history)):
        # User query (left side with user icon)
        st.markdown(f"""
        <div style='display: flex; align-items: flex-start; margin-bottom: 25px;'>
            <div style='background-color: #1976D2; color: white; border-radius: 50%; width: 45px; height: 45px; 
                        display: flex; align-items: center; justify-content: center; margin-right: 15px; flex-shrink: 0;
                        box-shadow: 0 2px 8px rgba(25, 118, 210, 0.3);'>
                <span style='font-size: 22px;'>👤</span>
            </div>
            <div style='background-color: #E3F2FD; padding: 18px; border-radius: 18px; max-width: 75%; 
                        border: 1px solid #BBDEFB; box-shadow: 0 2px 8px rgba(0,0,0,0.1);
                        font-family: "Inter", sans-serif; line-height: 1.5;'>
                <strong style='color: #1976D2; font-weight: 600;'>{entry.get('query', 'User Query')}</strong>
                <div style='margin-top: 5px; font-size: 12px; color: #666; opacity: 0.8;'>
                    📍 {entry.get('city', 'Location')} • 🕒 {entry.get('timestamp', 'N/A')}
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Bot response - SIMPLIFIED APPROACH TO FIX HTML RENDERING
        response_text = entry.get('response', '')
        if isinstance(response_text, dict):
            response_text = response_text.get('formatted_response', str(response_text))
        
        # Refine response with LLM for better readability
        agent_intent = entry.get('intent', 'weather')
        agent_type = "air_quality" if "air" in agent_intent.lower() else "weather"
        refined_response = refine_response_with_llm(response_text, entry.get('query', ''), agent_type)
        
        # Use columns for proper layout - AVOIDS HTML RENDERING ISSUES
        col1, col2 = st.columns([1, 4])
        with col2:
            # Agent info
            st.markdown(f"🤖 **{entry.get('agent', 'Agent')}** • 🛠️ {entry.get('tool_used', 'Tool')}")
            
            # Response content in a nice container
            if "Error:" in str(refined_response) or "❌" in str(refined_response):
                st.error(refined_response)
            else:
                # Clean response display using Streamlit's markdown
                st.markdown(f"""
                <div style='background-color: #f8f9fa; padding: 20px; border-radius: 10px; border-left: 4px solid #2196F3; margin: 10px 0;'>
                    {refined_response}
                </div>
                """, unsafe_allow_html=True)
            
            # Handle alerts with clean Streamlit components
            if entry.get('alerts'):
                st.warning("⚠️ **Weather Alerts**")
                for alert in entry['alerts']:
                    st.warning(f"🚨 {alert}")
        
        # Add separator between conversation pairs (except after the last one in reversed order)
        if i < len(st.session_state.chat_history) - 1:
            st.markdown("---")
            
elif 'zip_results' not in st.session_state:
    st.info("No conversation yet. Enter a natural language query above to get started!")

# Display news in separate Weather News Agent section if available
# Collect all news from chat history
all_news = []
if st.session_state.chat_history:
    for entry in st.session_state.chat_history:
        if entry.get('news'):
            for news_item in entry['news']:
                if isinstance(news_item, str) and news_item.strip():
                    all_news.append(news_item.strip())

# Display consolidated weather news section if we have any news
if all_news and 'zip_results' not in st.session_state:
    st.markdown("---")
    st.markdown("### 🤖 Weather News Agent")
    
    st.markdown("""
    <div style='background: linear-gradient(135deg, #F3E5F5, #E1BEE7); padding: 25px; border-radius: 15px; 
                border-left: 5px solid #9C27B0; margin: 20px 0; box-shadow: 0 4px 12px rgba(156, 39, 176, 0.15);'>
        <h3 style='color: #6A1B9A; margin: 0 0 20px 0; font-size: 24px; font-weight: 600;'>🤖 Weather News Agent</h3>
    """, unsafe_allow_html=True)
    
    # Format and display news items
    news_content = ""
    for i, news_item in enumerate(all_news, 1):
        # Add numbering and formatting to news items
        if not news_item.startswith(('1.', '2.', '3.', '4.', '5.')):
            news_content += f"{i}. {news_item}\n\n"
        else:
            news_content += f"{news_item}\n\n"
    
    st.markdown(f"""
    <div style='background: white; padding: 20px; border-radius: 10px; margin-top: 15px; 
                border: 1px solid #F3E5F5; box-shadow: 0 2px 6px rgba(0,0,0,0.05);'>
        <div style='white-space: pre-wrap; font-family: "Inter", sans-serif; margin: 0; 
                    font-size: 15px; line-height: 1.7; color: #333;'>{news_content}</div>
    </div>
    </div>
    """, unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center'>
    <p>Multi-Agent Orchestrator System | A2A Protocol + Google ADK + MCP Server</p>
    <p><strong>Available Agents:</strong> Weather Agent (with LLM Polish) | Air Quality Agent | More Coming Soon</p>
</div>
""", unsafe_allow_html=True)
