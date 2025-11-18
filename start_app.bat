@echo off
REM Simple batch script to start A2A Weather Agent servers

echo Starting A2A Weather Agent Application...
echo =============================================

REM Kill any existing Python processes to start fresh
echo Cleaning up existing processes...
taskkill /f /im python.exe 2>nul

REM Change to the application directory
cd /d "C:\Users\inanda\Downloads\A2A_agent_for_hackathon"

REM Start MCP server in background
echo Starting MCP server...
start /B cmd /c "cd mcp_server && python http_server.py --host 127.0.0.1 --port 8001"

REM Wait for MCP server to start
timeout /t 3 >nul

REM Start Streamlit app
echo Starting Streamlit application...
echo You can access the app at: http://localhost:8501
streamlit run app.py --server.port 8501

pause