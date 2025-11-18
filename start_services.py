#!/usr/bin/env python3
"""
Multi-service startup script for Cloud Run
Starts both MCP server and Streamlit app in the same process
Falls back to Streamlit-only mode if MCP server fails
"""
import os
import sys
import time
import signal
import subprocess
import threading
import requests
from typing import Optional

class ServiceManager:
    def __init__(self):
        self.mcp_process: Optional[subprocess.Popen] = None
        self.streamlit_process: Optional[subprocess.Popen] = None
        self.shutdown_requested = False
        self.mcp_enabled = True
        
        # Set base directory - works for both local and Docker
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.mcp_dir = os.path.join(self.base_dir, 'mcp_server')
        
        # In Docker, paths will be /app/... 
        # Locally, paths will be the actual working directory
        if not os.path.exists(self.mcp_dir):
            # Fallback for different directory structures
            self.mcp_dir = os.path.join(os.getcwd(), 'mcp_server')
            
        print(f"🗂️ Base directory: {self.base_dir}")
        print(f"🗂️ MCP directory: {self.mcp_dir}")
        
    def wait_for_mcp_health(self, timeout=15) -> bool:
        """Wait for MCP server to be healthy and responding"""
        print("🔍 Waiting for MCP server to be ready...")
        for i in range(timeout):
            try:
                response = requests.get('http://localhost:8001/health', timeout=1)
                if response.status_code == 200:
                    print("✅ MCP server is healthy and responding")
                    return True
            except Exception:
                pass  # Server not ready yet
            
            if self.mcp_process and self.mcp_process.poll() is not None:
                print("❌ MCP server process died during health check")
                return False
                
            time.sleep(1)
            if i % 5 == 4:  # Print progress every 5 seconds
                print(f"⏳ Still waiting for MCP server... ({i+1}/{timeout}s)")
        
        print(f"❌ MCP server failed health check after {timeout}s")
        return False
    
    def start_mcp_server(self) -> bool:
        """Start the MCP server and wait for it to be ready"""
        print("📡 Starting MCP server on port 8001...")
        try:
            # Change to mcp_server directory
            if not os.path.exists(self.mcp_dir):
                print(f"❌ MCP server directory not found: {self.mcp_dir}")
                return False
                
            print(f"📁 Changing to MCP directory: {self.mcp_dir}")
            os.chdir(self.mcp_dir)
            
            # Start MCP server with proper error capturing
            self.mcp_process = subprocess.Popen([
                sys.executable, 'http_server.py', 
                '--host', '0.0.0.0', 
                '--port', '8001'
            ], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, 
               bufsize=1, universal_newlines=True)
            
            print("⏳ Waiting for MCP server process to initialize...")
            # Give the process a moment to start
            time.sleep(2)
            
            # Check if process died immediately
            if self.mcp_process.poll() is not None:
                stdout, _ = self.mcp_process.communicate()
                print(f"❌ MCP server died during startup:")
                print(f"OUTPUT: {stdout}")
                return False
            
            # Start monitoring thread before health check
            def monitor_mcp():
                try:
                    for line in iter(self.mcp_process.stdout.readline, ''):
                        if line.strip():
                            print(f"MCP: {line.strip()}")
                except Exception as e:
                    print(f"MCP monitoring error: {e}")
            
            monitor_thread = threading.Thread(target=monitor_mcp, daemon=True)
            monitor_thread.start()
            
            # Wait for server to be healthy and responding
            if self.wait_for_mcp_health():
                print("✅ MCP server is fully ready")
                return True
            else:
                print("❌ MCP server failed to become healthy")
                if self.mcp_process and self.mcp_process.poll() is None:
                    self.mcp_process.terminate()
                return False
                
        except Exception as e:
            print(f"❌ Error starting MCP server: {e}")
            return False
    
    def start_streamlit_app(self) -> bool:
        """Start the Streamlit app"""
        print("🌐 Starting Streamlit app...")
        try:
            # Change back to base directory
            print(f"📁 Changing to base directory: {self.base_dir}")
            os.chdir(self.base_dir)
            
            # Set environment variables
            env_vars = {
                'MCP_SERVER_URL': 'http://localhost:8001' if self.mcp_enabled else 'disabled',
                'STREAMLIT_SERVER_HEADLESS': 'true',
                'STREAMLIT_BROWSER_GATHER_USAGE_STATS': 'false'
            }
            
            for key, value in env_vars.items():
                os.environ[key] = value
            
            port = os.getenv('PORT', '8080')
            
            # Start Streamlit app with performance optimizations
            self.streamlit_process = subprocess.Popen([
                sys.executable, '-m', 'streamlit', 'run', 'app.py',
                '--server.port', port,
                '--server.address', '0.0.0.0',
                '--server.headless', 'true',
                '--server.fileWatcherType', 'none',
                '--server.maxUploadSize', '200',
                '--server.enableStaticServing', 'false',
                '--server.enableCORS', 'false',
                '--browser.gatherUsageStats', 'false',
                '--logger.level', 'warning',
                '--client.caching', 'true',
                '--client.displayEnabled', 'false'
            ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            
            print(f"✅ Streamlit app started on port {port}")
            if not self.mcp_enabled:
                print("⚠️ Running in mock mode (MCP server disabled)")
            return True
            
        except Exception as e:
            print(f"❌ Error starting Streamlit app: {e}")
            return False
    
    def wait_for_shutdown(self):
        """Wait for either process to exit or shutdown signal"""
        try:
            while not self.shutdown_requested:
                # Check if MCP server is still running (if enabled)
                if self.mcp_enabled and self.mcp_process and self.mcp_process.poll() is not None:
                    print("❌ MCP server process died, continuing in mock mode")
                    self.mcp_enabled = False
                    
                # Check if Streamlit app is still running  
                if self.streamlit_process and self.streamlit_process.poll() is not None:
                    print("❌ Streamlit app process died")
                    break
                    
                time.sleep(2)
                
        except KeyboardInterrupt:
            print("🛑 Shutdown requested")
            self.shutdown_requested = True
    
    def shutdown(self):
        """Clean shutdown of all services"""
        print("🔄 Shutting down services...")
        
        if self.streamlit_process:
            print("🛑 Stopping Streamlit app...")
            self.streamlit_process.terminate()
            try:
                self.streamlit_process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.streamlit_process.kill()
        
        if self.mcp_process:
            print("🛑 Stopping MCP server...")
            self.mcp_process.terminate()
            try:
                self.mcp_process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.mcp_process.kill()
                
        print("✅ All services stopped")

def signal_handler(signum, frame):
    """Handle shutdown signals"""
    print(f"🛑 Received signal {signum}")
    manager.shutdown_requested = True

if __name__ == "__main__":
    # Create service manager
    manager = ServiceManager()
    
    # Set up signal handlers
    signal.signal(signal.SIGTERM, signal_handler)
    signal.signal(signal.SIGINT, signal_handler)
    
    print("🚀 Starting A2A Weather Agent services...")
    print("📋 Startup sequence: MCP Server → Health Check → Streamlit App")
    
    # STEP 1: Start MCP server and wait for it to be fully ready
    print("\n=== STEP 1: Starting MCP Server ===")
    if not manager.start_mcp_server():
        print("❌ MCP server failed to start, continuing in mock mode...")
        manager.mcp_enabled = False
    else:
        print("✅ MCP server is ready and accepting requests")
    
    # STEP 2: Start Streamlit app (after MCP server is ready)
    print("\n=== STEP 2: Starting Streamlit App ===")
    if not manager.start_streamlit_app():
        print("❌ Failed to start Streamlit app")
        manager.shutdown()
        sys.exit(1)
    
    print("\n✅ All services started successfully!")
    print("🔗 Access the application through Cloud Run URL")
    
    if manager.mcp_enabled:
        print("🤖 Full agent mode: MCP server + Streamlit")
        print("📡 MCP server: http://localhost:8001")
    else:
        print("🎭 Mock agent mode: Streamlit only with simulated data")
    
    port = os.getenv('PORT', '8080')
    print(f"🌐 Streamlit app: http://localhost:{port}")
    
    # Wait for shutdown or process death
    try:
        manager.wait_for_shutdown()
    finally:
        manager.shutdown()