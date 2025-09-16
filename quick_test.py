import requests
import json

# Test API status
try:
    response = requests.get('http://127.0.0.1:8002/status', timeout=5)
    print("Status check successful!")
    print(json.dumps(response.json(), indent=2))
except Exception as e:
    print(f"Status check failed: {e}")

# Start bot
try:
    start_data = {"config_path": "ui/uploaded_config.json"}
    response = requests.post('http://127.0.0.1:8002/start', json=start_data, timeout=10)
    print("\nBot start response:")
    print(json.dumps(response.json(), indent=2))
except Exception as e:
    print(f"Bot start failed: {e}")

