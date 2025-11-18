import requests

try:
    response = requests.get('http://127.0.0.1:8002/')
    print('✅ Server is responding!')
    print(f'Status: {response.status_code}')
    data = response.json()
    print(f'Server name: {data["name"]}')
    print(f'Version: {data["version"]}') 
    print(f'Geocoding tools available: {"geocoding" in data.get("tool_categories", {})}')
    print(f'Geocoding tools: {data.get("tool_categories", {}).get("geocoding", [])}')
    
    # Test a geocoding tool
    print('\n🧪 Testing geocode_city tool...')
    geo_response = requests.post('http://127.0.0.1:8002/call_tool', json={
        "tool": "geocode_city", 
        "arguments": {"city": "San Francisco", "state": "CA"}
    })
    
    if geo_response.status_code == 200:
        geo_data = geo_response.json()
        print(f'Geocoding result: {geo_data}')
    else:
        print(f'Geocoding failed: {geo_response.status_code}')
        
except Exception as e:
    print(f'❌ Server not responding: {e}')