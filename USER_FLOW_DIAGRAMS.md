# A2A Weather Agent - Visual User Flow Diagrams

## 🎨 User Interface Flow

### 📱 **Main Application Flow**

```mermaid
graph TD
    A[🏠 User Visits App] --> B[📱 Landing Page]
    B --> C{Choose Input Method}
    
    C -->|📮 ZIP Code| D[ZIP Input Section]
    C -->|📝 Natural Language| E[Chat Input Section]
    
    D --> F[Enter 5-digit ZIP]
    F --> G[🧹 Clear Chat History]
    G --> H[🎯 Multi-Agent Processing]
    
    E --> I[Type Natural Question]
    I --> J[🧹 Clear ZIP Results]
    J --> K[🧠 Intent Detection]
    
    H --> L[📊 Professional 3-Column Display]
    L --> M[🌤️ Weather | 🌬️ Air Quality | 📈 Trends]
    M --> N[📁 Export JSON Option]
    
    K --> O[🤖 Agent Routing]
    O --> P[🔄 Tool Execution]
    P --> Q[💎 LLM Enhancement]
    Q --> R[💬 Chat Display - Latest First]
    R --> S[📝 Conversation History]
    
    style A fill:#e1f5fe
    style B fill:#e8f5e8
    style L fill:#fff3e0
    style R fill:#f3e5f5
```

### 🔄 **Session State Management**

```mermaid
sequenceDiagram
    participant U as 👤 User
    participant UI as 📱 Streamlit UI
    participant S as 🗄️ Session State
    participant A as 🤖 Agents
    
    Note over U,A: ZIP Code Flow
    U->>UI: Click "📮 ZIP Code Lookup"
    UI->>S: Clear chat_history[]
    UI->>S: Set input_method = "zip"
    U->>UI: Enter ZIP "95131"
    UI->>A: Process ZIP request
    A-->>UI: Return structured data
    UI->>S: Store in zip_results
    UI->>U: Display 3-column layout
    
    Note over U,A: Natural Language Flow  
    U->>UI: Click "📝 Natural Language"
    UI->>S: Clear zip_results
    UI->>S: Set input_method = "natural"
    U->>UI: Type "weather in Paris"
    UI->>A: Process natural query
    A-->>UI: Return formatted response
    UI->>S: Add to chat_history[]
    UI->>U: Display in chat (latest first)
```

### 🤖 **Complete Multi-Agent Communication Flow**

```mermaid
graph TB
    U[👤 User Query] --> UI[📱 Streamlit UI]
    UI --> RO[🎯 ADK Root Orchestrator]
    
    RO --> |Intent: Weather| WA[🌤️ Weather Agent]
    RO --> |Intent: Air Quality| AQA[🌬️ Air Quality Agent]
    RO --> |Intent: Location| GA[📍 Geocoding Agent]
    RO --> |Intent: News| NA[📰 News Agent]
    RO --> |Intent: Trends| HTA[📊 Historical Trends Agent]
    
    subgraph "🤖 A2A Agent Layer"
        WA --> |Graph State Machine| WG[Weather Graph Flow]
        AQA --> |Graph State Machine| AG[Air Quality Graph Flow]
        GA --> |Coordinate Resolution| GG[Geocoding Graph Flow]
        NA --> |News Aggregation| NG[News Graph Flow]
        HTA --> |Analytics Processing| HG[Historical Graph Flow]
    end
    
    subgraph "🛠️ MCP Server Tools"
        WG --> MCP1[🌤️ Weather Tools]
        AG --> MCP2[🌬️ Air Quality Tools]
        GG --> MCP3[📍 Geocoding Tools]
        NG --> MCP4[📰 News Tools]
        HG --> MCP5[📊 BigQuery Tools]
    end
    
    subgraph "🌐 External APIs"
        MCP1 --> API1[🌤️ OpenWeatherMap]
        MCP2 --> API2[🌬️ Air Pollution API]
        MCP3 --> API3[📍 Google Geocoding]
        MCP4 --> API4[📰 Google News]
        MCP5 --> API5[📊 BigQuery]
    end
    
    API1 --> LLM[💎 Gemini 2.0 Flash]
    API2 --> LLM
    API3 --> LLM
    API4 --> LLM
    API5 --> LLM
    
    LLM --> RO
    RO --> |Aggregated Response| UI
    UI --> |Enhanced Display| U
    
    classDef user fill:#e3f2fd
    classDef orchestrator fill:#fff3e0
    classDef agent fill:#e8f5e8
    classDef mcp fill:#f3e5f5
    classDef api fill:#fce4ec
    classDef llm fill:#fff8e1
    
    class U,UI user
    class RO orchestrator
    class WA,AQA,GA,NA,HTA agent
    class MCP1,MCP2,MCP3,MCP4,MCP5 mcp
    class API1,API2,API3,API4,API5 api
    class LLM llm
```

## 🏗️ Technical Architecture

### 🐳 **Container Architecture**

```mermaid
graph TB
    subgraph "☁️ Google Cloud Run"
        subgraph "🐳 Docker Container"
            subgraph "📱 Streamlit App (Port 8080)"
                UI[User Interface]
                SM[Session Management]
                RR[Request Routing]
            end
            
            subgraph "🛠️ MCP Server (Port 8001)"
                HTTP[FastAPI Server]
                TOOLS[Tool Registry]
                API[External API Clients]
            end
            
            subgraph "🤖 Agent Layer"
                ROOT[Root Orchestrator]
                WEATHER[Weather Agent]
                AIR[Air Quality Agent]
                GEO[Geocoding Agent]
                NEWS[News Agent]
                HIST[Historical Agent]
            end
        end
        
        subgraph "🔐 Cloud Services"
            SM_SEC[Secret Manager]
            BUILD[Cloud Build]
            REG[Container Registry]
            LOG[Cloud Logging]
        end
    end
    
    subgraph "🌐 External APIs"
        OW[OpenWeatherMap]
        GC[Google Cloud AI]
        GN[Google News]
        BQ[BigQuery]
    end
    
    UI --> ROOT
    ROOT --> WEATHER
    ROOT --> AIR
    ROOT --> GEO
    ROOT --> NEWS
    ROOT --> HIST
    
    WEATHER --> HTTP
    AIR --> HTTP
    GEO --> HTTP
    NEWS --> HTTP
    HIST --> HTTP
    
    HTTP --> API
    API --> OW
    API --> GC
    API --> GN
    API --> BQ
    
    BUILD --> REG
    REG --> UI
    SM_SEC --> API
    
    style UI fill:#e3f2fd
    style HTTP fill:#f3e5f5
    style ROOT fill:#e8f5e8
    style OW fill:#fff3e0
```

### 📊 **Data Flow Architecture**

```mermaid
flowchart TD
    START[🚀 User Interaction] --> INPUT{Input Type?}
    
    INPUT -->|📮 ZIP Code| ZIP_FLOW[ZIP Processing Flow]
    INPUT -->|📝 Natural Language| NL_FLOW[Natural Language Flow]
    
    subgraph ZIP_FLOW ["📮 ZIP Code Processing"]
        ZIP1[Clear Chat History]
        ZIP2[Extract ZIP Code]
        ZIP3[Parallel Agent Calls]
        ZIP4[Geocoding → Coordinates]
        ZIP5[Weather + Air Quality + Historical]
        ZIP6[Aggregate Results]
        ZIP7[Professional 3-Column Display]
        
        ZIP1 --> ZIP2 --> ZIP3 --> ZIP4 --> ZIP5 --> ZIP6 --> ZIP7
    end
    
    subgraph NL_FLOW ["📝 Natural Language Processing"]
        NL1[Clear ZIP Results]
        NL2[Intent Detection]
        NL3[Location Extraction]
        NL4[Agent Selection]
        NL5[Tool Execution]
        NL6[LLM Enhancement]
        NL7[Chat Display - Latest First]
        
        NL1 --> NL2 --> NL3 --> NL4 --> NL5 --> NL6 --> NL7
    end
    
    ZIP7 --> EXPORT[📁 JSON Export]
    NL7 --> HISTORY[📚 Chat History]
    
    EXPORT --> END[✅ Complete]
    HISTORY --> END
    
    style START fill:#e3f2fd
    style ZIP_FLOW fill:#fff3e0
    style NL_FLOW fill:#f3e5f5
    style END fill:#e8f5e8
```

## 🔧 System Integration

### 🌐 **API Integration Flow**

```mermaid
sequenceDiagram
    participant U as 👤 User
    participant ST as 📱 Streamlit
    participant RA as 🎯 Root Agent
    participant SA as 🤖 Specialized Agent
    participant MCP as 🛠️ MCP Server
    participant API as 🌐 External API
    participant LLM as 💎 Gemini LLM
    
    U->>ST: Submit Query
    ST->>RA: Route Request
    RA->>SA: Delegate to Specialist
    SA->>MCP: Call MCP Tool
    MCP->>API: External API Call
    API-->>MCP: Raw Data Response
    MCP-->>SA: Formatted Response
    SA->>LLM: Polish Response
    LLM-->>SA: Enhanced Text
    SA-->>RA: Final Response
    RA-->>ST: Display Result
    ST-->>U: User Interface Update
    
    Note over U,LLM: Complete Request Cycle
    Note over MCP,API: MCP Protocol Abstraction
    Note over SA,LLM: AI Enhancement Layer
```

### 🔄 **State Management**

```mermaid
stateDiagram-v2
    [*] --> Idle
    
    Idle --> ZipInput : User selects ZIP mode
    Idle --> NaturalInput : User selects natural language
    
    state ZipInput {
        [*] --> ClearChat
        ClearChat --> ProcessZip
        ProcessZip --> DisplayStructured
        DisplayStructured --> [*]
    }
    
    state NaturalInput {
        [*] --> ClearZip
        ClearZip --> ProcessNL
        ProcessNL --> DisplayChat
        DisplayChat --> [*]
    }
    
    ZipInput --> Idle : Reset
    NaturalInput --> Idle : Reset
    
    note right of ZipInput
        Session State: zip_results
        UI: 3-column professional layout
        Chat: Hidden
    end note
    
    note left of NaturalInput
        Session State: chat_history[]
        UI: Conversational interface
        ZIP Results: Cleared
    end note
```

## 🎨 UI/UX Design Patterns

### 📱 **Responsive Layout**

```
🖥️ Desktop Layout (>768px)
┌─────────────────────────────────────────────────────────────┐
│ 🏢 Cisco + Google Cloud Header                              │
├─────────────────────────────────────────────────────────────┤
│ 📮 ZIP Code Lookup     │     📝 Natural Language Query     │
│ ┌─────────────────────┐ │   ┌─────────────────────────────┐ │
│ │ Enter ZIP Code      │ │   │ Ask anything about weather  │ │
│ │ [_____] [Submit]    │ │   │ [________________________] │ │
│ └─────────────────────┘ │   │ [🚀 Submit Query]           │ │
│                         │   └─────────────────────────────┘ │
├─────────────────────────────────────────────────────────────┤
│                    📊 Results Display                       │
└─────────────────────────────────────────────────────────────┘

📱 Mobile Layout (<768px)
┌─────────────────────┐
│ 🏢 Header           │
├─────────────────────┤
│ 📮 ZIP Lookup       │
│ [_____] [Submit]    │
├─────────────────────┤
│ 📝 Natural Language │
│ [________________]  │
│ [🚀 Submit Query]   │
├─────────────────────┤
│ 📊 Results          │
│ (Stacked Columns)   │
└─────────────────────┘
```

### 🎨 **Color Scheme & Branding**

```css
/* Professional Theme */
Primary Blue:   #1976D2 (Cisco Blue)
Secondary Blue: #E3F2FD (Light Blue)
Accent Orange:  #FF9800 (Google Orange)
Success Green:  #4CAF50
Warning Yellow: #FFC107
Error Red:      #F44336
Background:     #FAFAFA
Text Primary:   #212121
Text Secondary: #757575

/* Component Styling */
Chat Bubbles:   #E3F2FD with #1976D2 border
ZIP Results:    #F8F9FA with #2196F3 left border
Buttons:        Gradient (#1976D2 to #1565C0)
Cards:          White with subtle shadow
Headers:        #1976D2 with white text
```

---

## 📋 Implementation Checklist

### ✅ **Completed Features**

#### 🏗️ **Core Architecture**
- [x] Multi-agent orchestration with A2A protocol
- [x] MCP server integration with FastAPI
- [x] Docker containerization for Cloud Run
- [x] Professional Streamlit UI with branding

#### 💬 **Chat & UI Improvements**  
- [x] Latest chat messages appear first (`reversed()`)
- [x] Session state clearing on input method switch
- [x] HTML artifact cleaning in responses
- [x] Side-by-side input method selection

#### 🌬️ **Air Quality Integration**
- [x] OpenWeatherMap Air Pollution API integration
- [x] Formatted AQI responses with health recommendations
- [x] MCP tool availability in server health checks
- [x] Clean display without raw JSON artifacts

#### 📮 **ZIP Code Experience**
- [x] Professional 3-column structured display
- [x] No conversation interface for ZIP lookups
- [x] Multi-agent parallel processing
- [x] JSON export functionality

#### ☁️ **Cloud Deployment**
- [x] Google Cloud Run deployment
- [x] Auto-scaling configuration (0-10 instances)
- [x] Health monitoring and logging
- [x] CI/CD pipeline with Cloud Build

### 🚀 **Current Status**
**🟢 Production Ready**: All user requirements implemented and deployed

**🌐 Live URL**: https://a2a-weather-agent-173701449015.us-central1.run.app

**📊 Features**: Complete multi-agent system with professional UI, real-time data, and optimal user experience