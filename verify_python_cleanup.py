#!/usr/bin/env python3
"""
Python 3.12 ??젣 ???쒖뒪???뚯뒪??
"""

import subprocess
import requests
import json
import sys
import os

def check_python_versions():
    """?꾩옱 ?쒖뒪?쒖쓽 Python 踰꾩쟾???뺤씤"""
    print("?뵇 Python 踰꾩쟾 ?뺤씤...")
    
    # 1. conda Python ?뺤씤
    try:
        result = subprocess.run([
            "C:/Users/dicap/anaconda3/python.exe", 
            "-c", 
            "import sys; print(f'Conda Python: {sys.version}'); print(f'Path: {sys.executable}')"
        ], capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            print("??Conda Python 3.13:")
            print(result.stdout)
        else:
            print("??Conda Python 臾몄젣:")
            print(result.stderr)
    except Exception as e:
        print(f"??Conda Python ?뺤씤 ?ㅽ뙣: {e}")
    
    # 2. ?쒖뒪??湲곕낯 Python ?뺤씤
    try:
        result = subprocess.run([
            "python", "--version"
        ], capture_output=True, text=True, timeout=5)
        
        if result.returncode == 0:
            print(f"?쒖뒪??湲곕낯 Python: {result.stdout.strip()}")
        else:
            print("?쒖뒪??湲곕낯 Python ?놁쓬 (?뺤긽)")
    except Exception as e:
        print("?쒖뒪??湲곕낯 Python ?놁쓬 (?뺤긽)")

def test_bot_start():
    """遊??쒖옉 ?뚯뒪??""
    print("\n?? 遊??쒖옉 ?뚯뒪??..")
    
    try:
        # API瑜??듯빐 遊??쒖옉
        start_data = {"config_path": "ui/uploaded_config.json"}
        response = requests.post(
            'http://127.0.0.1:8002/start', 
            json=start_data,
            timeout=15
        )
        
        result = response.json()
        print(f"?쒖옉 ?묐떟: {json.dumps(result, indent=2)}")
        
        if result.get('status') == 'started':
            print("??遊??쒖옉 ?깃났!")
            return True
        else:
            print(f"??遊??쒖옉 ?ㅽ뙣: {result.get('message', 'Unknown error')}")
            return False
            
    except Exception as e:
        print(f"??遊??쒖옉 ?뚯뒪???ㅽ뙣: {e}")
        return False

def check_logs():
    """理쒖떊 濡쒓렇 ?뺤씤"""
    print("\n?뱥 理쒖떊 濡쒓렇 ?뺤씤...")
    
    try:
        log_path = "C:/Users/dicap/Github/passivbot/logs/bot_stderr_stdout.log"
        
        # 留덉?留?10以??쎄린
        with open(log_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            recent_lines = lines[-10:]
            
        print("理쒓렐 濡쒓렇:")
        for line in recent_lines:
            print(line.strip())
            
        # Python 3.12 寃쎈줈媛 ???댁긽 ?섑??섏? ?딅뒗吏 ?뺤씤
        log_content = ''.join(lines[-50:])  # 留덉?留?50以?
        if "Python312" in log_content:
            print("?좑툘 寃쎄퀬: 濡쒓렇???ъ쟾??Python 3.12 寃쎈줈媛 ?덉뒿?덈떎!")
            return False
        else:
            print("??Python 3.12 寃쎈줈媛 濡쒓렇?먯꽌 ?쒓굅?섏뿀?듬땲??")
            return True
            
    except Exception as e:
        print(f"??濡쒓렇 ?뺤씤 ?ㅽ뙣: {e}")
        return False

def main():
    print("?뵩 Python 3.12 ??젣 ???쒖뒪??寃利?)
    print("=" * 50)
    
    # 1. Python 踰꾩쟾 ?뺤씤
    check_python_versions()
    
    # 2. 濡쒓렇 ?뺤씤
    logs_clean = check_logs()
    
    # 3. 遊??쒖옉 ?뚯뒪??
    bot_success = test_bot_start()
    
    # 4. 寃곌낵 ?붿빟
    print("\n?뱤 寃利?寃곌낵:")
    print(f"濡쒓렇 ?뺣━: {'?? if logs_clean else '??}")
    print(f"遊??쒖옉: {'?? if bot_success else '??}")
    
    if logs_clean and bot_success:
        print("\n?럦 Python 3.12 ??젣媛 ?깃났?곸쑝濡??꾨즺?섏뿀?듬땲??")
        print("?댁젣 conda Python 3.13留??ъ슜?⑸땲??")
    else:
        print("\n?좑툘 ?쇰? 臾몄젣媛 ?⑥븘?덉뒿?덈떎. 異붽? ?뺤씤???꾩슂?⑸땲??")

if __name__ == "__main__":
    main()

