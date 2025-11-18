# Cisco Google Agentic AI - A2A Weather Intelligence System

## 🌟 Overview

The A2A (Agent-to-Agent) Weather Intelligence System is a cutting-edge multi-agent platform that provides comprehensive weather information, air quality analysis, and environmental insights through natural language processing and intelligent agent orchestration.

## 🚀 Live Demo

**🌐 Cloud Run Deployment**: [https://a2a-weather-agent-ouhdbtcsnq-uc.a.run.app](https://a2a-weather-agent-ouhdbtcsnq-uc.a.run.app)

## ✨ Key Features

### 🤖 Multi-Agent Architecture
- **Weather Agent**: Real-time weather data and forecasts
- **Air Quality Agent**: Environmental monitoring and health insights
- **Geocoding Agent**: Location intelligence and coordinate resolution
- **News Agent**: Weather-related news and alerts
- **Historical Trends Agent**: Long-term weather pattern analysis

### 🧠 Natural Language Processing
- Conversational weather queries
- Intent extraction and routing
- Context-aware responses
- Multi-parameter analysis

### 🎨 Modern UI/UX
- Professional gradient interface
- Radio button navigation
- Real-time data visualization
- Mobile-responsive design

### 🌍 Comprehensive Coverage
- Global weather data
- ZIP code analysis
- City-based searches
- Coordinate-based queries
- Historical weather trends

## 🏗️ Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Streamlit UI  │◄──►│   Orchestrator   │◄──►│   MCP Server    │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                              │
                              ▼
                    ┌──────────────────┐
                    │   A2A Protocol   │
                    └──────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        ▼                     ▼                     ▼
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│Weather Agent│    │Air Quality  │    │Geocoding    │
│             │    │Agent        │    │Agent        │
└─────────────┘    └─────────────┘    └─────────────┘
        │                     │                     │
        ▼                     ▼                     ▼
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│News Agent   │    │Historical   │    │External APIs│
│             │    │Trends Agent │    │             │
└─────────────┘    └─────────────┘    └─────────────┘
```

## 🛠️ Technology Stack

### Backend
- **Python 3.11+**
- **FastAPI** - High-performance API framework
- **Streamlit** - Interactive web interface
- **Google Cloud Platform** - Cloud infrastructure
- **Model Context Protocol (MCP)** - Agent communication

### AI & ML
- **Google Gemini** - Advanced language model
- **Natural Language Processing** - Query understanding
- **Intent Recognition** - Smart routing

### APIs & Data Sources
- **OpenWeather API** - Weather data
- **Google BigQuery** - Historical data
- **News APIs** - Real-time updates
- **Geocoding Services** - Location intelligence

## 🚀 Quick Start

### Local Development

1. **Clone the repository**
```bash
git clone https://github.com/inanda/cisco_google_Agentic_AI.git
cd cisco_google_Agentic_AI
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Set up environment variables**
```bash
cp .env.example .env
# Edit .env with your API keys
```

4. **Start the MCP server**
```bash
python -m mcp_server.http_server --port 8002
```

5. **Run the application**
```bash
streamlit run app.py --server.port 8501
```

### Cloud Deployment

Deploy to Google Cloud Run:
```bash
gcloud builds submit --config cloudbuild.yaml .
```

## 📡 API Usage

### Natural Language Queries
```python
# Examples of supported queries:
"What's the weather in San Francisco?"
"Air quality in 95131"
"Weather forecast for Paris, France"
"Show me historical weather trends for New York"
```

### Radio Button Interface
- Quick access to common queries
- Pre-configured location searches
- Instant results display

## 🔧 Configuration

### Environment Variables
```
GOOGLE_API_KEY=your_google_api_key
OPENWEATHER_API_KEY=your_openweather_key
GNEWS_API_KEY=your_news_api_key
MCP_SERVER_URL=http://localhost:8001
```

### MCP Server Settings
- **Port**: 8001 (default) or 8002
- **Host**: 127.0.0.1 (local) or 0.0.0.0 (cloud)
- **Timeout**: 900 seconds for complex queries

## 🧪 Testing

Run the test suite:
```bash
python -m pytest tests/
```

Performance testing:
```bash
python test_performance.py
```

## 📊 Performance Features

- **Caching**: 10-minute TTL for API responses
- **Concurrent Processing**: Multi-agent parallel execution
- **Resource Optimization**: Efficient memory and CPU usage
- **Error Handling**: Graceful fallback mechanisms

## 🌍 Global Coverage

### Supported Locations
- **Cities**: Global coverage with local weather
- **ZIP Codes**: US postal code analysis
- **Coordinates**: Lat/long precision queries
- **Regions**: State and country-level data

### Data Sources
- Real-time weather conditions
- 5-day forecasts
- Historical climate data
- Air quality indices
- Weather-related news

## 🔐 Security & Privacy

- API key management through Google Secret Manager
- HTTPS encryption for all communications
- No personal data storage
- Secure Cloud Run deployment

## 📚 Documentation

- [Architecture Guide](COMPLETE_ARCHITECTURE.md)
- [API Documentation](pages/3_📚_API_Docs.py)
- [Deployment Guide](CLOUDRUN_DEPLOYMENT.md)
- [User Flow Diagrams](USER_FLOW_DIAGRAMS.md)

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is part of the Cisco Google Hackathon initiative and follows open-source principles.

## 🏆 Hackathon Details

### Team
- **Project**: A2A Weather Intelligence System
- **Technology Partner**: Cisco & Google Cloud
- **Focus**: Agentic AI and Multi-Agent Systems

### Key Achievements
- ✅ Successful Cloud Run deployment
- ✅ Natural language processing integration
- ✅ Multi-agent orchestration
- ✅ Real-time data visualization
- ✅ Global weather coverage

## 🆘 Support

For issues, questions, or contributions:
- Open an issue on GitHub
- Check the documentation
- Review the troubleshooting guides

---

**Built with ❤️ using Google Cloud Platform and cutting-edge AI technologies**