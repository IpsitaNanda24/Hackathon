"""
Streamlit UI for Multi-Agent Orchestrator
Tests Root Agent → A2A Weather/Air Quality Agents → MCP Server integration with LLM Polishing
"""

import streamlit as st
import sys
import uuid
from datetime import datetime
from adk_orchestrator import route_to_weather_agent

# Import the new Air Quality Agent
try:
    from a2a_air_quality_agent import AirQualityA2AApp
    AIR_QUALITY_AVAILABLE = True
except ImportError:
    AIR_QUALITY_AVAILABLE = False
    print("Warning: Air Quality Agent not available")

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

# Page configuration
st.set_page_config(
    page_title="Multi-Agent City Information System",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for white and blue professional theme
st.markdown("""
<style>
    /* Import professional font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    /* Global font and rendering */
    * {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
        -webkit-font-smoothing: antialiased;
        -moz-osx-font-smoothing: grayscale;
        text-rendering: optimizeLegibility;
    }
    
    /* Main background - clean white */
    .stApp {
        background: #ffffff;
    }
    
    /* Sidebar with white background */
    [data-testid="stSidebar"] {
        background: #ffffff;
        border-right: 1px solid #B3E5FC;
    }
    
    /* Headers with better typography */
    h1 {
        color: #1976D2 !important;
        font-weight: 700 !important;
        letter-spacing: -0.5px !important;
        text-shadow: 0 2px 4px rgba(25, 118, 210, 0.2);
    }
    
    h2 {
        color: #1976D2 !important;
        font-weight: 600 !important;
        letter-spacing: -0.3px !important;
    }
    
    h3 {
        color: #1976D2 !important;
        font-weight: 500 !important;
    }
    
    /* Enhanced Chat Styles */
    .chat-container {
        max-width: 100%;
        margin: 0 auto;
        padding: 0 10px;
    }
    
    .chat-message {
        margin-bottom: 25px;
        display: flex;
        align-items: flex-start;
        animation: fadeInUp 0.3s ease-out;
    }
    
    .chat-message.user {
        justify-content: flex-start;
    }
    
    .chat-message.bot {
        justify-content: flex-end;
    }
    
    .chat-bubble {
        max-width: 85%;
        padding: 20px;
        border-radius: 18px;
        box-shadow: 0 2px 12px rgba(0,0,0,0.08);
        line-height: 1.6;
        font-size: 15px;
        text-align: left;
        word-wrap: break-word;
        overflow-wrap: break-word;
    }
    
    .chat-bubble.user {
        background: linear-gradient(135deg, #E3F2FD 0%, #BBDEFB 100%);
        border: 1px solid #90CAF9;
        margin-right: 15px;
    }
    
    .chat-bubble.bot {
        background: linear-gradient(135deg, #F8F9FA 0%, #FFFFFF 100%);
        border: 1px solid #E0E0E0;
        margin-left: 15px;
    }
    
    .chat-avatar {
        width: 45px;
        height: 45px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 22px;
        flex-shrink: 0;
        box-shadow: 0 2px 8px rgba(0,0,0,0.15);
    }
    
    .chat-avatar.user {
        background: linear-gradient(135deg, #1976D2 0%, #1565C0 100%);
        color: white;
    }
    
    .chat-avatar.bot {
        background: linear-gradient(135deg, #2196F3 0%, #1976D2 100%);
        color: white;
    }
    
    .chat-meta {
        font-size: 12px;
        color: #666;
        margin-top: 5px;
        opacity: 0.8;
        font-weight: 400;
    }
    
    .agent-meta {
        font-size: 13px;
        color: #666;
        margin-bottom: 10px;
        font-weight: 500;
        opacity: 0.9;
    }
    
    .response-content {
        color: #2c3e50;
        background-color: #fff;
        padding: 15px;
        border-radius: 12px;
        border-left: 4px solid #2196F3;
        margin-bottom: 10px;
        box-shadow: 0 1px 4px rgba(0,0,0,0.05);
    }
    
    .response-content p {
        margin: 0;
        line-height: 1.6;
    }
    
    .alert-section {
        margin-top: 15px;
        padding: 15px;
        background: linear-gradient(135deg, #fff3e0 0%, #ffecb3 100%);
        border-radius: 12px;
        border-left: 4px solid #ff9800;
        box-shadow: 0 1px 4px rgba(0,0,0,0.1);
    }
    
    .news-section {
        margin-top: 15px;
        padding: 15px;
        background: linear-gradient(135deg, #e8f5e8 0%, #c8e6c9 100%);
        border-radius: 12px;
        border-left: 4px solid #4caf50;
        box-shadow: 0 1px 4px rgba(0,0,0,0.1);
    }
    
    .error-content {
        color: #d32f2f;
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

# Initialize input_method variable (will be set in col2)
if 'input_method' not in st.session_state:
    st.session_state.input_method = "📝 Natural Language Query"

with col1:
    # Input Method Selection
    st.markdown("""
    <div style='padding: 12px 0; margin-bottom: 20px;'>
        <h2 style='color: #1976D2; font-size: 24px; margin: 0;'>📋 Input Method</h2>
        <p style='color: #546e7a; font-size: 14px; margin: 8px 0 0 0;'>Choose how you want to query the weather system</p>
    </div>
    """, unsafe_allow_html=True)
    
    input_method = st.radio(
        "Select your preferred input method:",
        ["📝 Natural Language Query", "📮 ZIP Code Lookup"],
        key="input_method_selector_main",
        help="Natural Language: Ask questions in plain English | ZIP Code: Get weather by postal code"
    )
    
    # Store input method in session state and clear irrelevant data
    st.session_state.input_method = input_method
    
    # Clear session state when switching input methods
    if input_method == "📝 Natural Language Query":
        # Clear ZIP-related session state
        if 'zip_input' in st.session_state:
            del st.session_state['zip_input']
        if 'country_select_zip' in st.session_state:
            del st.session_state['country_select_zip']
    elif input_method == "📮 ZIP Code Lookup":
        # Clear query-related session state
        if 'query_input' in st.session_state:
            del st.session_state['query_input']
        if 'agent_select' in st.session_state:
            del st.session_state['agent_select']
    
    st.markdown("---")
    
    # Initialize variables
    submit_button = False
    submit_zip_button = False
    user_query = None
    city = None
    agent_type = "weather"
    zip_code = None
    country_code = None
    
    if input_method == "📝 Natural Language Query":
        # Query input - use selected sample as default if available
        default_query = st.session_state.get('selected_query', '')
        user_query = st.text_input(
            "Enter your query:",
            value=default_query,
            placeholder="e.g., What's the weather in Paris?",
            key="query_input"
        )
        
        # Agent type selection
        available_agents = ["Auto-detect", "weather", "air_quality"]
        if not AIR_QUALITY_AVAILABLE:
            available_agents = ["Auto-detect", "weather", "air_quality (not available)"]
            
        agent_type = st.selectbox(
            "Select Agent Type:",
            available_agents,
            key="agent_select",
            help="Weather: Get weather conditions, forecasts, alerts | Air Quality: Get AQI, pollutants, health recommendations"
        )
        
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
    with st.spinner("🔄 Processing your query..."):
        try:
            # For natural language queries, no city or country_code needed
            city = None
            country_code = None
            full_query = user_query
            
            # Route to appropriate agent
            if agent_type == "Auto-detect" or agent_type == "weather":
                # Enhanced keyword detection
                weather_keywords = ['weather', 'temperature', 'forecast', 'rain', 'snow', 
                                   'wind', 'humidity', 'alert']
                air_quality_keywords = ['air quality', 'aqi', 'pollution', 'pollutants', 'smog']
                
                is_weather_query = any(keyword in user_query.lower() for keyword in weather_keywords)
                is_air_quality_query = any(keyword in user_query.lower() for keyword in air_quality_keywords)
                
                # Check for combined weather + air quality queries
                if is_weather_query and is_air_quality_query and AIR_QUALITY_AVAILABLE:
                    # Route to enhanced air quality agent (which includes weather context)
                    from adk_orchestrator import route_to_air_quality_agent
                    response_data = route_to_air_quality_agent(full_query, st.session_state.selected_model)
                    
                    # Handle response
                    if isinstance(response_data, dict):
                        response_text = response_data.get('formatted_response', str(response_data))
                        agent_name = "🤖 Root Agent → Enhanced A2A Air Quality + Weather"
                        tool_used = "🛠️ Enhanced Air Quality Routing (with Weather Context & LLM Polish)"
                    else:
                        response_text = response_data
                        agent_name = "🤖 Root Agent → A2A Air Quality Agent"
                        tool_used = "🛠️ Air Quality MCP Tools"
                    
                    # Store in chat history
                    chat_entry = {
                        "query": user_query,
                        "city": city,
                        "intent": "air_quality_and_weather",
                        "agent": agent_name,
                        "tool_used": tool_used,
                        "response": response_text,
                        "alerts": None,
                        "news": None,
                        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    }
                    st.session_state.chat_history.append(chat_entry)
                    
                    # Display success
                    st.success("✅ Combined weather and air quality query processed with enhanced routing!")
                    
                elif is_weather_query or agent_type == "weather":
                    # Pure weather query - route to weather agent
                    response_data = route_to_weather_agent(full_query, st.session_state.selected_model)
                    
                    # Handle both old string format and new dict format
                    if isinstance(response_data, dict):
                        response_text = response_data.get('formatted_response', str(response_data))
                        alerts = response_data.get('alerts')
                        news = response_data.get('news')
                    else:
                        response_text = response_data
                        alerts = None
                        news = None
                    
                    # Store in chat history
                    chat_entry = {
                        "query": user_query,
                        "city": city,
                        "intent": "weather",
                        "agent": "🤖 Root Agent → A2A Weather Agent",
                        "tool_used": "🛠️ MCP Weather Tools (with LLM Polish)",
                        "response": response_text,
                        "alerts": alerts,
                        "news": news,
                        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    }
                    st.session_state.chat_history.append(chat_entry)
                    
                    # Display success
                    st.success("✅ Weather query processed successfully with LLM polishing!")
                
                elif is_air_quality_query and AIR_QUALITY_AVAILABLE:
                    # Pure air quality query - route to air quality agent
                    from adk_orchestrator import route_to_air_quality_agent
                    response_data = route_to_air_quality_agent(full_query, st.session_state.selected_model)
                    
                    # Handle response
                    if isinstance(response_data, dict):
                        response_text = response_data.get('formatted_response', str(response_data))
                        agent_name = "🤖 Root Agent → A2A Air Quality Agent"
                        tool_used = "🛠️ Air Quality MCP Tools (with LLM Polish)"
                    else:
                        response_text = response_data
                        agent_name = "🤖 A2A Air Quality Agent"
                        tool_used = "🛠️ Air Quality MCP Tools"
                    
                    # Store in chat history
                    chat_entry = {
                        "query": user_query,
                        "city": city,
                        "intent": "air_quality",
                        "agent": agent_name,
                        "tool_used": tool_used,
                        "response": response_text,
                        "alerts": None,
                        "news": None,
                        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    }
                    st.session_state.chat_history.append(chat_entry)
                    
                    # Display success
                    st.success("✅ Air quality query processed successfully with LLM polishing!")
                else:
                    st.warning("⚠️ Auto-detected as non-weather/air quality query. Please select specific agent type.")
            
            elif agent_type == "air_quality":
                # Route to Air Quality Agent with enhanced routing
                from adk_orchestrator import route_to_air_quality_agent
                response_data = route_to_air_quality_agent(full_query, st.session_state.selected_model)
                
                # Handle response
                if isinstance(response_data, dict):
                    response_text = response_data.get('formatted_response', str(response_data))
                    success = response_data.get('status') == 'success' if 'status' in response_data else True
                else:
                    response_text = response_data
                    success = True
                
                if success and response_text and "❌" not in response_text:
                    # Store in chat history
                    chat_entry = {
                        "query": user_query,
                        "city": city,
                        "intent": "air_quality",
                        "agent": "🤖 Root Agent → A2A Air Quality Agent",
                        "tool_used": "🛠️ Enhanced Air Quality Routing (with LLM Polish)",
                        "response": response_text,
                        "alerts": None,
                        "news": None,
                        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    }
                    st.session_state.chat_history.append(chat_entry)
                    
                    # Display success
                    st.success("✅ Air quality query processed successfully with enhanced routing!")
                else:
                    st.error(f"❌ Air quality query failed: {response_text}")
            
            else:
                st.info(f"ℹ️ {agent_type.capitalize()} agent not yet integrated.")
                
        except Exception as e:
            st.error(f"❌ Error processing query: {str(e)}")
            st.exception(e)

def refine_response_with_llm(response_text, query, agent_type="weather"):
    """
    Refine the agent response using LLM for better readability and formatting
    """
    try:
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
        
        # Create refinement prompt based on agent type
        if agent_type == "air_quality":
            refinement_prompt = f"""Refine this air quality response to make it more conversational and user-friendly.

Original Response: {response_text}

IMPORTANT: Return ONLY the refined response content. Do not include any explanations, code blocks, or meta-commentary. Just return the improved air quality information directly.

Make it:
- More conversational and friendly
- Well-organized with clear sections
- Easy to scan with bullet points
- Include relevant emojis (🌬️ for AQI, 🏭 for pollutants)
- Explain technical terms simply
- Keep all data but make it more accessible
- Add clear health recommendations"""
        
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
- Add helpful context for weather conditions"""
        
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
        
        # Extract historical trends info from trends agent response
        trends_agent_result = agents_results.get('historical_trends', {})
        if trends_agent_result.get('status') == 'success':
            historical_info = trends_agent_result.get('result', {}).get('response', 'Historical trends data processing...')
        else:
            historical_info = f"📊 Historical Weather Patterns:\n• Seasonal temperature variations\n• Historical precipitation data\n• Long-term climate trends\n\n📈 Air Quality Trends:\n• Monthly AQI averages\n• Pollution pattern analysis\n\n🔍 {trends_agent_result.get('response', 'Historical trends analysis pending')}"
        
        st.markdown(f"""
        <div style='background: white; padding: 15px; border-radius: 8px; margin-top: 10px; border: 1px solid #FFF3E0;'>
            <div style='white-space: pre-wrap; font-family: "Inter", sans-serif; margin: 0; font-size: 14px; line-height: 1.6;'>{historical_info}</div>
        </div>
        </div>
        """, unsafe_allow_html=True)
    
    # Add news section below if available
    news_agent_result = agents_results.get('news')
    if news_agent_result:
        st.markdown("---")
        st.markdown("""
        <div style='background: linear-gradient(135deg, #F3E5F5, #E1BEE7); padding: 20px; border-radius: 12px; 
                    border-left: 4px solid #9C27B0; margin-bottom: 20px; box-shadow: 0 2px 8px rgba(156, 39, 176, 0.1);'>
            <h3 style='color: #6A1B9A; margin: 0 0 15px 0; font-size: 20px;'>📰 Local News & Events</h3>
        """, unsafe_allow_html=True)
        
        news_info = news_agent_result.get('response', 'News data processing...')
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
            # Create downloadable data
            export_data = {
                "zip_code": zip_data['zip_code'],
                "country": zip_data['country'], 
                "location_name": location_name,
                "coordinates": coordinates,
                "timestamp": zip_data['timestamp'],
                "weather_info": weather_info,
                "air_quality_info": air_quality_info,
                "historical_info": historical_info,
                "news_info": news_agent_result.get('response') if news_agent_result else None,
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
    # Show chat in conversation style (most recent at bottom)
    for i, entry in enumerate(st.session_state.chat_history):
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
            
            # Handle news with clean Streamlit components  
            if entry.get('news'):
                st.info("📰 **Weather News & Updates**")
                for news_item in entry['news']:
                    st.info(f"📄 {news_item}")
        
        # Add separator between conversation pairs
        if i < len(st.session_state.chat_history) - 1:
            st.markdown("---")
            
elif 'zip_results' not in st.session_state:
    st.info("No conversation yet. Enter a natural language query above to get started!")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center'>
    <p>Multi-Agent Orchestrator System | A2A Protocol + Google ADK + MCP Server</p>
    <p><strong>Available Agents:</strong> Weather Agent (with LLM Polish) | Air Quality Agent | More Coming Soon</p>
</div>
""", unsafe_allow_html=True)
