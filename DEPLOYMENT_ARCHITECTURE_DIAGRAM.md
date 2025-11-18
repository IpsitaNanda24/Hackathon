# 🚀 A2A Weather Intelligence - Deployment Architecture

## ☁️ **Google Cloud Run Production Deployment**

```mermaid
graph TB
    subgraph "🌍 GLOBAL TRAFFIC"
        Users[👥 Global Users<br/>Web Browser Access]
        LoadBalancer[⚖️ Google Load Balancer<br/>HTTPS Termination]
    end
    
    subgraph "🇺🇸 US-CENTRAL1 REGION"
        subgraph "🚀 CLOUD RUN SERVICE"
            direction TB
            Service[🌤️ a2a-weather-agent<br/>Production Service]
            
            subgraph "📦 CONTAINER INSTANCES"
                direction LR
                Instance1[🔵 Instance 1<br/>2GB RAM • 1 vCPU<br/>Active]
                Instance2[🟡 Instance 2<br/>2GB RAM • 1 vCPU<br/>Standby]
                Instance3[⚪ Instance 3<br/>2GB RAM • 1 vCPU<br/>Auto-scale]
                Instance4[⚪ Instance 4<br/>2GB RAM • 1 vCPU<br/>Auto-scale]
            end
            
            Scaler[📊 Auto-scaler<br/>1-4 instances<br/>CPU & Request based]
        end
        
        subgraph "🔐 SECURITY LAYER"
            IAM[🛡️ IAM Service Account<br/>Least Privilege Access]
            SecretManager[🔑 Secret Manager<br/>API Keys & Credentials]
            SSL[🔒 TLS 1.3 Encryption<br/>End-to-end Security]
        end
        
        subgraph "📊 MONITORING & LOGGING"
            CloudMonitoring[📈 Cloud Monitoring<br/>Metrics & Alerts]
            CloudLogging[📝 Cloud Logging<br/>Structured Logs]
            HealthCheck[💓 Health Checks<br/>Auto-recovery]
        end
    end
    
    subgraph "🌐 EXTERNAL INTEGRATIONS"
        OpenWeather[🌡️ OpenWeather API<br/>Weather Data]
        BigQuery[📊 Google BigQuery<br/>NOAA Storm Events]
        MapsAPI[🗺️ Google Maps API<br/>Geocoding Service]
        NewsAPI[📰 GNews API<br/>Local News Feed]
        AirQuality[🌬️ Air Quality APIs<br/>Environmental Data]
    end
    
    subgraph "🛠️ CI/CD PIPELINE"
        GitHub[📁 GitHub Repository<br/>Source Code]
        CloudBuild[🔨 Cloud Build<br/>Automated Builds]
        Registry[📦 Container Registry<br/>Docker Images]
        Deploy[🚀 Automated Deployment<br/>Zero-downtime Updates]
    end
    
    %% Traffic Flow
    Users --> LoadBalancer
    LoadBalancer --> Service
    Service --> Instance1
    Service --> Instance2
    Scaler --> Instance3
    Scaler --> Instance4
    
    %% Security Integration
    Service --> IAM
    Service --> SecretManager
    LoadBalancer --> SSL
    
    %% Monitoring Integration
    Service --> CloudMonitoring
    Service --> CloudLogging
    Service --> HealthCheck
    
    %% External API Access
    Instance1 --> OpenWeather
    Instance1 --> BigQuery
    Instance1 --> MapsAPI
    Instance1 --> NewsAPI
    Instance1 --> AirQuality
    
    Instance2 --> OpenWeather
    Instance2 --> BigQuery
    Instance2 --> MapsAPI
    Instance2 --> NewsAPI
    Instance2 --> AirQuality
    
    %% CI/CD Flow
    GitHub --> CloudBuild
    CloudBuild --> Registry
    Registry --> Deploy
    Deploy --> Service
    
    %% Styling
    classDef user fill:#E3F2FD,stroke:#1976D2,stroke-width:3px
    classDef cloudrun fill:#4285F4,stroke:#1A73E8,stroke-width:2px,color:#fff
    classDef security fill:#EA4335,stroke:#D93025,stroke-width:2px,color:#fff
    classDef monitoring fill:#FBBC04,stroke:#F9AB00,stroke-width:2px
    classDef external fill:#34A853,stroke:#2E7D32,stroke-width:2px,color:#fff
    classDef cicd fill:#9C27B0,stroke:#7B1FA2,stroke-width:2px,color:#fff
    
    class Users,LoadBalancer user
    class Service,Instance1,Instance2,Instance3,Instance4,Scaler cloudrun
    class IAM,SecretManager,SSL security
    class CloudMonitoring,CloudLogging,HealthCheck monitoring
    class OpenWeather,BigQuery,MapsAPI,NewsAPI,AirQuality external
    class GitHub,CloudBuild,Registry,Deploy cicd
```

## 🏗️ **Container Architecture**

```mermaid
graph LR
    subgraph "🐳 DOCKER CONTAINER"
        subgraph "🎯 APPLICATION LAYER"
            Streamlit[🖥️ Streamlit App<br/>Port 8080<br/>Main UI]
            MCP[🛠️ MCP Server<br/>Port 8001<br/>API Layer]
        end
        
        subgraph "🤖 AGENT LAYER"
            Root[🎯 Root Orchestrator<br/>Master Coordinator]
            Weather[🌤️ Weather Agent<br/>Forecast Analysis]
            AirQ[🌬️ Air Quality Agent<br/>Health Monitoring]
            News[📰 News Agent<br/>Event Discovery]
            Historical[📈 Historical Agent<br/>Climate Trends]
            Geo[🗺️ Geocoding Agent<br/>Location Services]
        end
        
        subgraph "📚 DEPENDENCIES"
            Python[🐍 Python 3.11<br/>Runtime Environment]
            Packages[📦 pip packages<br/>requirements.txt]
            Config[⚙️ Environment Config<br/>Production Settings]
        end
        
        subgraph "🔒 SECURITY"
            NonRoot[👤 Non-root User<br/>Security Hardening]
            Secrets[🔑 Secret Mounting<br/>Runtime Injection]
        end
    end
    
    Streamlit --> Root
    Root --> Weather
    Root --> AirQ
    Root --> News
    Root --> Historical
    Root --> Geo
    Weather --> MCP
    AirQ --> MCP
    News --> MCP
    Historical --> MCP
    Geo --> MCP
    
    Python --> Streamlit
    Python --> MCP
    Packages --> Python
    Config --> Streamlit
    Config --> MCP
    NonRoot --> Python
    Secrets --> Config
```

## 📊 **Production Configuration**

### 🚀 **Cloud Run Settings**
```yaml
Service: a2a-weather-agent
Region: us-central1
Image: gcr.io/qwiklabs-gcp-02-1041c31cc2e9/a2a-weather-agent:latest

Resources:
  Memory: 2GB per instance
  CPU: 1 vCPU with CPU boost
  Timeout: 900 seconds
  Concurrency: 30 requests/instance

Scaling:
  Min instances: 1 (warm)
  Max instances: 4
  Target CPU: 70%
  Target requests: 25/instance

Security:
  Allow unauthenticated: true
  Service account: Least privilege
  Execution environment: gen2
```

### 🔧 **Environment Variables**
```bash
GOOGLE_CLOUD_PROJECT=qwiklabs-gcp-02-1041c31cc2e9
GOOGLE_CLOUD_LOCATION=us-central1
MODEL_NAME=gemini-2.0-flash-exp
MCP_SERVER_URL=http://localhost:8001
ENVIRONMENT=production
PYTHONUNBUFFERED=1
PYTHONDONTWRITEBYTECODE=1
```

### 🛡️ **Security Configuration**
- **IAM**: Service account with minimal required permissions
- **TLS**: 1.3 encryption for all traffic
- **Secrets**: API keys stored in Google Secret Manager
- **Container**: Non-root user execution
- **Network**: VPC firewall rules for external API access

### 📈 **Monitoring Setup**
- **Health Checks**: HTTP probes every 30 seconds
- **Metrics**: CPU, memory, request latency, error rates
- **Alerts**: Performance degradation notifications
- **Logging**: Structured JSON logs with trace correlation

## 🔄 **Deployment Pipeline**

```mermaid
sequenceDiagram
    participant Dev as 👨‍💻 Developer
    participant Git as 📁 GitHub
    participant CB as 🔨 Cloud Build
    participant CR as 📦 Container Registry
    participant CS as 🚀 Cloud Run Service
    participant Users as 👥 Users
    
    Dev->>Git: git push to main
    Git->>CB: Trigger build webhook
    CB->>CB: Docker build multi-stage
    CB->>CR: Push container image
    CB->>CS: Deploy to Cloud Run
    CS->>CS: Blue-green deployment
    CS->>Users: New version live
    
    Note over CB: Build time: ~3 minutes
    Note over CS: Zero-downtime deployment
    Note over Users: Immediate availability
```

### ⚡ **Performance Optimizations**
- **Multi-stage Docker build** for minimal image size
- **Connection pooling** for external API calls
- **Intelligent caching** with Redis compatibility
- **GZip compression** for response payloads
- **HTTP/2** support for multiplexed connections

### 💰 **Cost Optimization**
- **Request-based pricing** with Cloud Run
- **Automatic scaling to zero** when no traffic
- **Shared external API quotas** across instances
- **Optimized resource allocation** (2GB/1vCPU)

---
**🌐 Live Production URL**: https://a2a-weather-agent-173701449015.us-central1.run.app

*Enterprise-grade deployment with 99.9% uptime SLA*