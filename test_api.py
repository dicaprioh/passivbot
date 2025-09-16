import requests
import json

# 諛깊뀒?ㅽ듃 API ?뚯뒪??
url = "http://localhost:8003/backtest"
data = {
    "config_path": "test.json",
    "exchange": "okx", 
    "start_date": "2025-01-01",
    "end_date": "2025-01-10",
    "symbol": "BTC/USDT"
}

try:
    response = requests.post(url, json=data, timeout=10)
    print(f"Status Code: {response.status_code}")
    print("Response:")
    print(json.dumps(response.json(), indent=2, ensure_ascii=False))
except Exception as e:
    print(f"Error: {e}")

# ?곹깭 API ?뚯뒪??
print("\n--- Status API Test ---")
try:
    response = requests.get("http://localhost:8003/status")
    print(f"Status Code: {response.status_code}")
    print("Response:")
    print(json.dumps(response.json(), indent=2, ensure_ascii=False))
except Exception as e:
    print(f"Error: {e}")

# 諛깊뀒?ㅽ듃 寃곌낵 紐⑸줉 API ?뚯뒪??
print("\n--- Backtest Results API Test ---")
try:
    response = requests.get("http://localhost:8003/backtest/results")
    print(f"Status Code: {response.status_code}")
    print("Response:")
    print(json.dumps(response.json(), indent=2, ensure_ascii=False))
except Exception as e:
    print(f"Error: {e}")

