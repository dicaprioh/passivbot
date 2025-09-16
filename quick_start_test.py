import requests
import json

# 媛꾨떒??遊??쒖옉 ?뚯뒪??
try:
    print("遊??쒖옉 ?쒕룄...")
    start_data = {"config_path": "ui/uploaded_config.json"}
    response = requests.post('http://127.0.0.1:8002/start', json=start_data, timeout=10)
    result = response.json()
    print(f"寃곌낵: {json.dumps(result, indent=2)}")
except Exception as e:
    print(f"?ㅻ쪟: {e}")

