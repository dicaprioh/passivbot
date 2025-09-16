import requests
import json
import time

def test_modified_api():
    print("?뵩 ?섏젙??API ?쒕쾭 ?뚯뒪???쒖옉...")
    
    try:
        # 1. ?곹깭 ?뺤씤
        print("1截뤴깵 API ?곹깭 ?뺤씤...")
        response = requests.get('http://127.0.0.1:8002/status', timeout=5)
        status = response.json()
        print(f"?꾩옱 ?곹깭: {status.get('status')}")
        print(f"API ?ㅼ젙: {status.get('api_configured')}")
        print(f"?뚯뒪??紐⑤뱶: {status.get('test_mode')}")
        
        # 2. ?꾨━?뚮씪?댄듃 泥댄겕
        print("\n2截뤴깵 ?꾨━?뚮씪?댄듃 泥댄겕...")
        preflight_data = {"config_path": "ui/uploaded_config.json"}
        response = requests.post('http://127.0.0.1:8002/preflight', json=preflight_data, timeout=5)
        preflight = response.json()
        print(f"?꾨━?뚮씪?댄듃 寃곌낵: {preflight}")
        
        # 3. 遊??쒖옉 (?섏젙??conda ?섍꼍 ?ъ슜)
        print("\n3截뤴깵 遊??쒖옉 (?섏젙???섍꼍)...")
        start_data = {"config_path": "ui/uploaded_config.json"}
        response = requests.post('http://127.0.0.1:8002/start', json=start_data, timeout=15)
        start_result = response.json()
        print(f"?쒖옉 寃곌낵: {start_result}")
        
        if start_result.get('status') == 'started':
            print("??遊??쒖옉 ?깃났!")
            print(f"PID: {start_result.get('pid')}")
            
            # 4. ?좎떆 ?湲????곹깭 ?ы솗??
            print("\n4截뤴깵 5珥????곹깭 ?ы솗??..")
            time.sleep(5)
            
            response = requests.get('http://127.0.0.1:8002/status', timeout=5)
            final_status = response.json()
            print(f"理쒖쥌 ?곹깭: {json.dumps(final_status, indent=2)}")
            
            return True
        else:
            print(f"??遊??쒖옉 ?ㅽ뙣: {start_result}")
            return False
            
    except Exception as e:
        print(f"???뚯뒪???ㅽ뙣: {e}")
        return False

if __name__ == "__main__":
    success = test_modified_api()
    if success:
        print("\n?럦 ?섏젙???쒖뒪?쒖씠 ?뺤긽 ?묐룞?⑸땲??")
    else:
        print("\n?좑툘 異붽? ?섏젙???꾩슂?⑸땲??")

