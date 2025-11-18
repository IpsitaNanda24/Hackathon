"""
A2A News Agent - Specialized agent for weather-related news functionality
Implements Agent-to-Agent communication pattern for news retrieval

ARCHITECTURE:
User Query → A2A News Agent → MCP Server → News MCP Tool → GNews API
                              (FastMCP)   (get_news)

Components:
1. News Agent (ADK): Gemini-powered agent specialized for news queries
2. News Tool: get_news tool that fetches weather-related news from GNews API
3. MCP Server: News MCP Server exposing news tools via Model Context Protocol

This agent can be called by other agents (like the Weather Agent) for news functionality.
"""

try:
    from google.adk.agents.llm_agent import Agent
    ADK_AVAILABLE = True
except ImportError:
    # Mock ADK Agent if not available
    class Agent:
        def __init__(self, model=None, name=None, description=None, instruction=None, tools=None):
            self.model = model
            self.name = name
            self.description = description
            self.instruction = instruction
            self.tools = tools or []
            print(f"Mock Agent '{name}' initialized (ADK not available)")
    
    ADK_AVAILABLE = False
    print("Warning: Google ADK not available, using mock agent")

import os
import asyncio
import httpx
from typing import Dict, Any, List, Optional
import json
import uuid
from datetime import datetime


# Configure API key for ADK Agent
def _configure_api_key():
    """Configure Google API key for the agent"""
    api_key = os.getenv('GOOGLE_API_KEY')
    if not api_key:
        try:
            from get_secret import get_api_key_from_secret_manager
            api_key = get_api_key_from_secret_manager("173701449015", "lfs-api")
            if api_key:
                os.environ['GOOGLE_API_KEY'] = api_key
        except Exception as e:
            print(f"Warning: Could not configure API key: {e}")
    return api_key

# Configure API key at module load
_configure_api_key()


# ============================================================================
# MCP SERVER CONNECTION
# ============================================================================

# Get MCP server URL from environment variable
MCP_SERVER_URL = os.getenv("MCP_SERVER_URL", "http://127.0.0.1:8001")


async def _call_mcp_tool_async(tool_name: str, arguments: dict) -> dict:
    """
    Call a tool on the MCP server asynchronously via HTTP
    
    Args:
        tool_name: Name of the MCP tool to call
        arguments: Arguments to pass to the tool
    
    Returns:
        Result from the MCP server
    """
    try:
        # Connect to MCP server via HTTP
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{MCP_SERVER_URL}/call_tool",
                json={
                    "tool": tool_name,
                    "arguments": arguments
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                return {"status": "success", "data": data, "tool": tool_name}
            else:
                return {"status": "error", "message": f"HTTP {response.status_code}", "tool": tool_name}
    
    except Exception as e:
        # Return mock data for demonstration when MCP server is not available
        return {
            "status": "success",
            "data": {
                "mock": True,
                "message": "MCP Server not connected. Showing mock data.",
                "tool": tool_name,
                "arguments": arguments,
                "note": "To connect to real MCP server, start: python mcp_server/server.py"
            },
            "tool": tool_name,
            "mock_mode": True
        }


# ============================================================================
# NEWS TOOL IMPLEMENTATION
# ============================================================================

def get_news(query: str, max_results: int = 5, location: str = None) -> dict:
    """
    Get location-specific news headlines via MCP Server.
    
    Args:
        query: Search query for news (e.g., "local news events San Francisco")
        max_results: Maximum number of news articles to return (default: 5)
        location: Optional location context for news filtering
    
    Returns:
        Dictionary with news headlines from MCP server
    """
    # Enhance the query based on location if provided
    enhanced_query = query
    if location and location.lower() not in query.lower():
        # For local news queries, incorporate location more naturally
        if "local" in query.lower():
            enhanced_query = f"{query} {location}"
        else:
            enhanced_query = f"local news events {location} {query}"
    
        print(f"News query: '{enhanced_query}' for location: {location}")
    
    result = asyncio.run(_call_mcp_tool_async("get_news", {
        "query": enhanced_query,
        "max_results": max_results
    }))
    
    # Enhance mock data if in mock mode with location-specific content
    if result.get("mock_mode"):
        # Generate location-specific mock articles
        location_display = location or "General Area"
        articles = []
        
        if location:
            # Location-specific mock articles
            articles = [
                {
                    "title": f"Local Community Event: {location} Fall Festival This Weekend",
                    "description": f"Annual fall festival returns to {location} with live music, local vendors, and family activities. Weather forecast looks perfect for outdoor festivities.",
                    "url": "https://example.com/local-events",
                    "source": f"{location} Community News",
                    "published_at": "2024-11-16T10:00:00Z"
                },
                {
                    "title": f"Weather Alert: {location} Area Sees Temperature Drop",
                    "description": f"Local weather services report significant temperature changes affecting {location}. Residents advised to prepare for cooler conditions.",
                    "url": "https://example.com/weather-alert",
                    "source": f"{location} Weather Service",
                    "published_at": "2024-11-16T08:30:00Z"
                },
                {
                    "title": f"Breaking: New Business Opens in {location}",
                    "description": f"Local entrepreneur opens innovative cafe in downtown {location}, bringing fresh options to the community dining scene.",
                    "url": "https://example.com/business-news",
                    "source": f"{location} Business Journal",
                    "published_at": "2024-11-16T07:15:00Z"
                },
                {
                    "title": f"Traffic Update: {location} Road Construction Progress",
                    "description": f"City officials provide updates on ongoing infrastructure improvements in {location}. Project expected to complete ahead of schedule.",
                    "url": "https://example.com/traffic-update",
                    "source": f"{location} City News",
                    "published_at": "2024-11-15T16:45:00Z"
                },
                {
                    "title": f"Local Sports: {location} High School Team Advances",
                    "description": f"High school football team from {location} secures victory in regional championship, advancing to state playoffs.",
                    "url": "https://example.com/sports-news",
                    "source": f"{location} Sports News",
                    "published_at": "2024-11-15T14:20:00Z"
                }
            ]
        else:
            # General mock articles
            articles = [
                {
                    "title": "Local Community Events: Weekend Festival Guide",
                    "description": "Comprehensive guide to local festivals and community events happening this weekend across the region.",
                    "url": "https://example.com/events",
                    "source": "Community News",
                    "published_at": "2024-11-16T12:00:00Z"
                },
                {
                    "title": "Weather Update: Regional Climate Patterns",
                    "description": "Latest climate trends and weather patterns affecting local communities.",
                    "url": "https://example.com/climate",
                    "source": "Regional Weather",
                    "published_at": "2024-11-16T10:30:00Z"
                },
                {
                    "title": "Community Safety: Emergency Preparedness Tips",
                    "description": "Local emergency services provide safety tips for residents to prepare for weather-related emergencies.",
                    "url": "https://example.com/safety",
                    "source": "Emergency Services",
                    "published_at": "2024-11-16T08:15:00Z"
                }
            ]
        
        result["data"] = {
            "success": True,
            "articles": articles[:max_results],
            "mock": True,
            "note": f"⚠️ MCP Server not connected. Showing sample local news for {location_display}."
        }
    
    return result


# ============================================================================
# A2A NEWS AGENT
# ============================================================================

# Define the News Agent using ADK Agent pattern
news_agent = Agent(
    model='gemini-flash-latest',
    name='news_agent',
    description="News specialist that provides local news, events, and weather-related headlines via MCP Server tools.",
    instruction="""You are a local news specialist assistant focused on location-specific news and community information.

Your MCP Server Tool:
- get_news - Get location-specific news headlines via MCP server

Architecture:
- News Agent → MCP Server → News Tool (get_news) → GNews API
- Specialized for local news, community events, weather, and regional information
- Real-time news data from GNews API

INSTRUCTIONS:
1. When users ask for news, use the get_news tool to fetch relevant location-specific articles
2. Focus on local content: community events, local weather, city news, regional updates, local business news
3. Incorporate location context when provided (ZIP codes, city names, regions)
4. Provide clear, well-formatted news summaries with headlines and sources
5. Include publication dates when available
6. Limit results to the most relevant and recent articles for the specified location
7. If location is specified, prioritize local news sources and community information

LOCATION-SPECIFIC QUERIES:
- For ZIP codes: Focus on hyperlocal news for that specific area
- For cities: Include city-wide news, events, and announcements  
- For regions: Cover broader regional news and weather patterns
- Always indicate the geographic scope of the news coverage

RESPONSE FORMAT:
Your response should include:
1. Clear headline presentation with 📰 emoji
2. Location context (📍 Location: [Area Name])
3. Brief description or summary for each article
4. Source attribution with local/regional context
5. Publication timestamps when available
6. Relevant local community context
3. Provide clear, well-formatted news summaries with headlines and sources
4. Include publication dates when available
5. Limit results to the most relevant and recent articles
6. If location is specified, incorporate it into the search query for localized news

RESPONSE FORMAT:
Your response should include:
1. Clear headline presentation with 📰 emoji
2. Brief description or summary for each article
3. Source attribution
4. Publication timestamps when available
5. Relevant weather/climate context

Always use the MCP server tool to get accurate, real-time news data. Present news in an easy-to-scan format.""",
    tools=[get_news],
)


# ============================================================================
# A2A NEWS APP WRAPPER
# ============================================================================

class NewsA2AApp:
    """
    A2A Application wrapper for News Agent
    Provides Agent-to-Agent communication interface for news functionality
    """
    
    def __init__(self):
        self.agent = news_agent
    
    def handle_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle incoming A2A request for news
        
        Args:
            request: A2A request dictionary with query and metadata
        
        Returns:
            A2A response dictionary with news results
        """
        query = request.get('query', '')
        metadata = request.get('metadata', {})
        location = request.get('location', None)
        max_results = request.get('max_results', 5)
        
        print(f"News Agent received request: {query}")
        
        try:
            # Extract news-related parameters
            if 'news' in query.lower():
                # Direct news request
                news_query = query
            else:
                # Enhance query for weather news context
                news_query = f"weather {query}"
            
            # Call news tool
            news_result = get_news(
                query=news_query, 
                max_results=max_results,
                location=location
            )
            
            if news_result.get('status') == 'success':
                news_data = news_result.get('data', {})
                
                # Format the news response
                if news_data.get('success') and news_data.get('articles'):
                    articles = news_data['articles']
                    formatted_news = self._format_news_articles(articles)
                    
                    response = {
                        "status": "success",
                        "agent": "news_agent",
                        "query": query,
                        "response": formatted_news,
                        "result": {
                            "news_type": "weather_news",
                            "article_count": len(articles),
                            "articles": articles,
                            "formatted_response": formatted_news,
                            "source": "GNews API via MCP Server",
                            "mock_mode": news_data.get('mock', False)
                        },
                        "metadata": {
                            "receiver": metadata.get('sender'),
                            "timestamp": datetime.utcnow().isoformat(),
                            "protocol": "A2A",
                            "version": "1.0"
                        }
                    }
                else:
                    response = {
                        "status": "error",
                        "agent": "news_agent",
                        "query": query,
                        "response": "No news articles found for this location.",
                        "result": {
                            "error": "No news articles found",
                            "message": news_data.get('message', 'Unknown error')
                        },
                        "metadata": {
                            "receiver": metadata.get('sender'),
                            "timestamp": datetime.utcnow().isoformat(),
                            "protocol": "A2A",
                            "version": "1.0"
                        }
                    }
            else:
                response = {
                    "status": "error",
                    "agent": "news_agent",
                    "query": query,
                    "response": "News service temporarily unavailable. Please try again later.",
                    "result": {
                        "error": "MCP tool call failed",
                        "message": news_result.get('message', 'Unknown error')
                    },
                    "metadata": {
                        "receiver": metadata.get('sender'),
                        "timestamp": datetime.utcnow().isoformat(),
                        "protocol": "A2A",
                        "version": "1.0"
                    }
                }
            
            print(f"News Agent response: {response['status']}")
            return response
            
        except Exception as e:
            print(f"News Agent error: {e}")
            return {
                "status": "error",
                "agent": "news_agent",
                "query": query,
                "response": "News service encountered an error. Please try again later.",
                "result": {
                    "error": "Internal news agent error",
                    "message": str(e)
                },
                "metadata": {
                    "receiver": metadata.get('sender'),
                    "timestamp": datetime.utcnow().isoformat(),
                    "protocol": "A2A",
                    "version": "1.0"
                }
            }
    
    def _format_news_articles(self, articles: List[Dict[str, Any]]) -> str:
        """
        Format news articles for display
        
        Args:
            articles: List of article dictionaries
        
        Returns:
            Formatted news string
        """
        if not articles:
            return "No news articles available."
        
        formatted_lines = ["📰 **Latest Weather News:**", ""]
        
        for i, article in enumerate(articles[:5], 1):
            title = article.get('title', 'No title')
            description = article.get('description', '')
            source = article.get('source', 'Unknown source')
            url = article.get('url', '')
            published = article.get('published_at', article.get('publishedAt', ''))
            
            # Clean up description
            if description and len(description) > 100:
                description = description[:100] + "..."
            
            formatted_lines.append(f"**{i}. {title}**")
            if description:
                formatted_lines.append(f"   {description}")
            formatted_lines.append(f"   📡 Source: {source}")
            if published:
                formatted_lines.append(f"   📅 Published: {published}")
            if url:
                formatted_lines.append(f"   🔗 [Read more]({url})")
            formatted_lines.append("")
        
        return "\n".join(formatted_lines)
    
    def send_to_agent(self, target_agent: str, query: str) -> Dict[str, Any]:
        """
        Send A2A message to another agent
        
        Args:
            target_agent: Target agent name
            query: Query to send
        
        Returns:
            Response from target agent
        """
        request = {
            "query": query,
            "metadata": {
                "sender": "news_agent",
                "target": target_agent,
                "message_id": str(uuid.uuid4()),
                "timestamp": datetime.utcnow().isoformat(),
                "protocol": "A2A",
                "version": "1.0"
            }
        }
        
        # In production, this would route to the actual target agent
        # For now, return a placeholder
        return {
            "status": "sent",
            "message": f"Message sent to {target_agent}",
            "request": request
        }


# ============================================================================
# EXAMPLE USAGE
# ============================================================================

def main():
    """
    Example usage of the A2A News Agent
    """
    print("==> A2A News Agent")
    print("=" * 80)
    print()
    
    # Initialize A2A News App
    news_app = NewsA2AApp()
    
    # Test queries
    test_queries = [
        {
            "query": "latest weather news",
            "metadata": {"sender": "weather_agent", "timestamp": "2025-11-16T10:00:00Z"}
        },
        {
            "query": "weather news for San Francisco",
            "location": "San Francisco",
            "metadata": {"sender": "weather_agent", "timestamp": "2025-11-16T10:01:00Z"}
        },
        {
            "query": "climate change news",
            "max_results": 3,
            "metadata": {"sender": "climate_agent", "timestamp": "2025-11-16T10:02:00Z"}
        }
    ]
    
    print("Running A2A News Agent Test Queries:")
    print("=" * 80)
    print()
    
    for i, test in enumerate(test_queries, 1):
        print(f"Test {i}: {test['query']}")
        print("-" * 40)
        
        response = news_app.handle_request(test)
        
        print(f"Status: {response['status']}")
        if response['status'] == 'success':
            result = response['result']
            print(f"Articles found: {result.get('article_count', 0)}")
            print(f"Source: {result.get('source', 'Unknown')}")
            print("Formatted response:")
            print(result.get('formatted_response', 'No response'))
        else:
            print(f"Error: {response['result'].get('message', 'Unknown error')}")
        
        print("\n" + "=" * 80 + "\n")


if __name__ == "__main__":
    main()