# Streamlit Configuration for Performance Optimization

import streamlit as st

def configure_streamlit_performance():
    """Configure Streamlit for better performance"""
    # Set page config with optimized settings
    st.set_page_config(
        page_title="A2A Weather Agent",
        page_icon="🌤️",
        layout="wide",
        initial_sidebar_state="auto",
        menu_items=None
    )
    
    # Streamlit runtime config for better performance
    if hasattr(st, "_config"):
        # Disable some unnecessary features for performance
        st._config.set_option('client.showErrorDetails', False)
        st._config.set_option('client.toolbarMode', 'minimal')
        st._config.set_option('runner.magicEnabled', False)
        st._config.set_option('deprecation.showPyplotGlobalUse', False)

def get_cached_orchestrator():
    """Get cached orchestrator instance"""
    @st.cache_resource(show_spinner=False)
    def _create_orchestrator():
        from adk_orchestrator import ADKWeatherOrchestrator
        return ADKWeatherOrchestrator()
    
    return _create_orchestrator()

@st.cache_data(ttl=300, show_spinner=False)  # Cache for 5 minutes
def cached_weather_query(query: str, model: str):
    """Cache weather query responses for 5 minutes"""
    from adk_orchestrator import route_to_weather_agent
    return route_to_weather_agent(query, model)

@st.cache_data(ttl=300, show_spinner=False)  # Cache for 5 minutes  
def cached_air_quality_query(query: str, model: str):
    """Cache air quality query responses for 5 minutes"""
    from adk_orchestrator import route_to_air_quality_agent
    return route_to_air_quality_agent(query, model)

@st.cache_data(ttl=600, show_spinner=False)  # Cache for 10 minutes
def cached_historical_query(query: str, model: str):
    """Cache historical trend queries for 10 minutes"""
    from adk_orchestrator import route_to_historical_trends_agent
    return route_to_historical_trends_agent(query, model)

@st.cache_data(ttl=900, show_spinner=False)  # Cache for 15 minutes
def cached_zip_analysis(zip_code: str, country: str, model: str):
    """Cache comprehensive ZIP analysis for 15 minutes"""
    from adk_orchestrator import route_comprehensive_zip_analysis
    return route_comprehensive_zip_analysis(zip_code, country, model)