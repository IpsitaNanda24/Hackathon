#!/usr/bin/env python3
"""
Fixed MCP Server Startup Script
Starts the A2A Weather Intelligence MCP Server with proper error handling
"""

import sys
import os
import uvicorn
import signal
import time

# Add mcp_server to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
mcp_server_dir = os.path.join(current_dir, 'mcp_server')
if mcp_server_dir not in sys.path:
    sys.path.insert(0, mcp_server_dir)

def signal_handler(sig, frame):
    """Handle Ctrl+C gracefully"""
    print('\n✋ MCP Server stopped by user')
    sys.exit(0)

def main():
    """Start the MCP server"""
    signal.signal(signal.SIGINT, signal_handler)
    
    print('🚀 A2A Weather Intelligence MCP Server')
    print('=' * 50)
    print('   Host: 127.0.0.1:8001')
    print('   Health Check: http://127.0.0.1:8001/health')
    print('   Tools Endpoint: http://127.0.0.1:8001/tools')
    print('   Documentation: http://127.0.0.1:8001/docs')
    print('   A2A Protocol: Ready')
    print('   Press Ctrl+C to stop')
    print('=' * 50)
    
    try:
        # Import the FastAPI app
        from http_server import app
        
        # Configure uvicorn
        config = uvicorn.Config(
            app=app,
            host='127.0.0.1',
            port=8001,
            log_level='warning',
            access_log=False,
            reload=False
        )
        
        # Start the server
        server = uvicorn.Server(config)
        print('🟢 Server starting...')
        server.run()
        
    except ImportError as e:
        print(f'❌ Import Error: {e}')
        print('Make sure you are in the correct directory and all dependencies are installed.')
        sys.exit(1)
        
    except OSError as e:
        if "Address already in use" in str(e):
            print('❌ Port 8001 is already in use!')
            print('Run: taskkill /f /im python.exe to kill existing processes')
        else:
            print(f'❌ OS Error: {e}')
        sys.exit(1)
        
    except Exception as e:
        print(f'❌ Server Error: {e}')
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()