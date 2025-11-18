# A2A Weather Agent System Architecture Flow Diagram

```
                            🌤️ A2A WEATHER AGENT SYSTEM FLOW 🌤️
                                                                
    👤 User Query                                               
         │                                                      
         ▼                                                      
┌─────────────────────────┐                                     
│   Streamlit Interface   │ 🖥️ Web UI (Port 8080)             
│   - Natural Language    │                                     
│   - ZIP Code Lookup     │                                     
│   - Agent Selection     │                                     
└─────────────────────────┘                                     
         │                                                      
         ▼                                                      
┌─────────────────────────┐                                     
│     Root Agent          │ 🤖 ADK Orchestrator                
│   - Query Analysis      │                                     
│   - Intent Detection    │                                     
│   - Agent Routing       │                                     
└─────────────────────────┘                                     
         │                                                      
         ▼                                                      
┌─────────────────────────┐                                     
│ route_to_weather_agent  │ 🔄 Routing Function                
│   - Query Preprocessing │                                     
│   - Model Selection     │                                     
│   - Request Formatting  │                                     
└─────────────────────────┘                                     
         │                                                      
         ▼                                                      
┌─────────────────────────┐                                     
│   A2A Weather Agent     │ 🌍 Multi-Agent System              
│   (Graph-based)         │                                     
│                         │ Components:                        
│ ┌─────────────────────┐ │ • Weather Data Retrieval          
│ │   Weather Node      │ │ • Location Geocoding               
│ │   Geocoding Node    │ │ • BigQuery Integration            
│ │   BigQuery Node     │ │ • Response Formatting             
│ │   Format Node       │ │ • LLM Enhancement                 
│ └─────────────────────┘ │                                     
└─────────────────────────┘                                     
         │                                                      
         ▼                                                      
┌─────────────────────────┐                                     
│   MCP HTTP Server       │ 🛠️ Tool Provider (Port 8001)      
│   - FastAPI Backend     │                                     
│   - Tool Endpoints      │                                     
│   - Health Monitoring   │                                     
└─────────────────────────┘                                     
         │                                                      
         ▼                                                      
┌─────────────────────────┐                                     
│   MCP Weather Tools     │ ⚙️ Core Tools                     
│   - get_weather_data    │                                     
│   - get_coordinates     │                                     
│   - query_storm_events  │                                     
│   - get_air_quality     │                                     
└─────────────────────────┘                                     
         │                                                      
         ▼                                                      
┌─────────────────────────┐                                     
│   External APIs         │ 🌐 Data Sources                   
│   - OpenWeather API     │                                     
│   - Google BigQuery     │                                     
│   - Geocoding Services  │                                     
│   - Air Quality APIs    │                                     
└─────────────────────────┘                                     
         │                                                      
         ▼                                                      
┌─────────────────────────┐                                     
│   Raw Weather Data      │ 📊 Data Processing                
│   - Temperature         │                                     
│   - Humidity            │                                     
│   - Wind Speed          │                                     
│   - Precipitation       │                                     
│   - Air Quality Index   │                                     
└─────────────────────────┘                                     
         │                                                      
         ▼                                                      
┌─────────────────────────┐                                     
│  LLM Enhancement        │ 🧠 Google Gemini AI               
│  - Response Polishing   │                                     
│  - Context Addition     │                                     
│  - Format Optimization  │                                     
│  - User-Friendly Text   │                                     
└─────────────────────────┘                                     
         │                                                      
         ▼                                                      
┌─────────────────────────┐                                     
│  Formatted Response     │ ✨ Final Output                   
│  - Rich Text Format     │                                     
│  - Weather Alerts       │                                     
│  - Recommendations      │                                     
│  - Visual Elements      │                                     
└─────────────────────────┘                                     
         │                                                      
         ▼                                                      
    👤 User Receives Result                                      
       - Streamlit Display                                     
       - Interactive Charts                                    
       - Real-time Updates                                     
                                                               
════════════════════════════════════════════════════════════════
                    🏗️ TECHNICAL ARCHITECTURE                  
════════════════════════════════════════════════════════════════

DEPLOYMENT LAYERS:
┌─────────────────────────────────────────────────────────────┐
│                   Google Cloud Run                          │
│  ┌─────────────────┐  ┌─────────────────┐                  │
│  │  Streamlit App  │  │  MCP Server     │                  │
│  │  (Port 8080)    │  │  (Port 8001)    │                  │
│  │  2 CPU, 2GB RAM │  │  FastAPI        │                  │
│  │  Min 1 Instance │  │  Tool Provider  │                  │
│  └─────────────────┘  └─────────────────┘                  │
└─────────────────────────────────────────────────────────────┘

PROTOCOL STACK:
┌─────────────────────────────────────────────────────────────┐
│  A2A Protocol (Agent-to-Agent Communication)                │
├─────────────────────────────────────────────────────────────┤
│  MCP Protocol (Model Context Protocol)                      │
├─────────────────────────────────────────────────────────────┤
│  HTTP/HTTPS (RESTful APIs)                                   │
├─────────────────────────────────────────────────────────────┤
│  Google Cloud Infrastructure                                │
└─────────────────────────────────────────────────────────────┘

DATA FLOW OPTIMIZATION:
1. 🔄 Request Caching (5-15 minutes TTL)
2. ⚡ Lazy Loading of Heavy Imports
3. 🗜️ Response Compression (GZip)
4. 🚀 CPU Boost for Cold Starts
5. 📊 Performance Monitoring
6. 🔧 Auto-scaling (1-8 instances)

SECURITY LAYERS:
🔐 Secret Manager (API Keys)
🛡️ IAM Service Accounts
🔒 HTTPS Encryption
🌐 CORS Protection
👤 Non-root Container User
```

## Multi-Agent Workflow Details

### Primary Agents Available:

1. **🌤️ Weather Agent**
   - Current conditions
   - Forecasts
   - Weather alerts
   - Historical data

2. **🌬️ Air Quality Agent**  
   - AQI monitoring
   - Pollutant breakdown
   - Health recommendations
   - Real-time data

3. **📰 News Agent**
   - Local weather news
   - Event updates
   - Breaking weather alerts
   - Community impact

4. **📈 Historical Trends Agent**
   - Climate analysis
   - Long-term patterns
   - Seasonal trends
   - Predictive insights

5. **🌍 Geocoding Agent**
   - Location resolution
   - Coordinate conversion
   - ZIP code lookup
   - Regional mapping

### System Performance Characteristics:

- **Response Time**: < 3 seconds (optimized)
- **Concurrency**: 30 requests/instance  
- **Scalability**: 1-8 auto-scaling instances
- **Availability**: 99.9% uptime target
- **Caching**: Multi-layer (5-15 min TTL)
- **Security**: Enterprise-grade encryption

### Integration Points:

```
External APIs → MCP Tools → A2A Agents → Root Orchestrator → Streamlit UI
      ↓              ↓           ↓              ↓              ↓
 OpenWeather    Weather Tools  Multi-Agent   Query Router   User Interface
 Google APIs    BigQuery Tools  Processing   LLM Polish    Interactive Display
 GNews API      Geocoding APIs  Coordination Response      Real-time Updates
```

### Performance Optimizations Applied:

✅ **Container Optimizations**
- Multi-stage Docker builds
- Optimized Python package installation
- Non-root security model
- Health check monitoring

✅ **Cloud Run Optimizations** 
- CPU boost enabled
- Generation 2 runtime
- Minimum instance warmup
- Optimized memory allocation

✅ **Application Optimizations**
- Function-level caching
- Lazy import loading  
- Response compression
- Database query optimization

✅ **Network Optimizations**
- Connection pooling
- Request batching
- CDN-ready responses
- CORS optimization