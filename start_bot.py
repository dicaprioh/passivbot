#!/usr/bin/env python3
import requests
import json
import sys

def start_bot(config_path=None):
    # Default config if not provided
    if not config_path:
        config_path = "configs/optimized_config.json"
    
    try:
        # Check status first
        print("Checking API status...")
        status_response = requests.get('http://127.0.0.1:8003/status', timeout=5)
        print(f"Status: {status_response.json()}")
        
        # Start bot
        print(f"\nStarting bot with config: {config_path}")
        start_data = {"config_path": config_path}
        start_response = requests.post(
            'http://127.0.0.1:8003/start', 
            json=start_data,
            timeout=10
        )
        print(f"Start response: {start_response.json()}")
        
        # Check status after start
        print("\nChecking status after start...")
        status_response = requests.get('http://127.0.0.1:8003/status', timeout=5)
        print(f"Final status: {json.dumps(status_response.json(), indent=2)}")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    config_path = sys.argv[1] if len(sys.argv) > 1 else None
    start_bot(config_path)

