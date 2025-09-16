#!/usr/bin/env python3
"""
以묐났 ?쒕퉬???뺣━ 諛??⑥씪 ?몄뒪?댁뒪 ?ㅽ뻾 ?ㅽ겕由쏀듃
"""

import psutil
import subprocess
import time
import requests
import os

def kill_all_streamlit():
    """紐⑤뱺 Streamlit ?꾨줈?몄뒪 醫낅즺"""
    killed = []
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            if proc.info['cmdline']:
                cmdline = ' '.join(proc.info['cmdline'])
                if 'streamlit' in cmdline.lower() or 'streamlit_app.py' in cmdline:
                    proc.terminate()
                    killed.append(proc.info['pid'])
                    print(f"??Streamlit ?꾨줈?몄뒪 醫낅즺: PID {proc.info['pid']}")
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return killed

def kill_port_processes(ports):
    """?뱀젙 ?ы듃?ㅼ쓣 ?ъ슜?섎뒗 ?꾨줈?몄뒪 醫낅즺"""
    killed = []
    for port in ports:
        for conn in psutil.net_connections(kind='inet'):
            if conn.laddr.port == port and conn.status == 'LISTEN':
                try:
                    proc = psutil.Process(conn.pid)
                    proc.terminate()
                    killed.append(conn.pid)
                    print(f"???ы듃 {port} ?꾨줈?몄뒪 醫낅즺: PID {conn.pid}")
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
    return killed

def check_port_status(port):
    """?ы듃 ?곹깭 ?뺤씤"""
    for conn in psutil.net_connections(kind='inet'):
        if conn.laddr.port == port and conn.status == 'LISTEN':
            return conn.pid
    return None

def start_single_streamlit():
    """?⑥씪 Streamlit ?몄뒪?댁뒪 ?쒖옉"""
    print("?? Streamlit UI ?쒖옉 以?(?ы듃 8504)...")
    cmd = [
        "C:/Users/dicap/anaconda3/python.exe", "-m", "streamlit", "run",
        "ui/streamlit_app.py", "--server.port", "8504", 
        "--server.headless", "true"
    ]
    
    try:
        subprocess.Popen(cmd, cwd="C:/Users/dicap/Github/passivbot")
        return True
    except Exception as e:
        print(f"??Streamlit ?쒖옉 ?ㅽ뙣: {e}")
        return False

def start_api_server():
    """API ?쒕쾭 ?쒖옉"""
    print("?? API ?쒕쾭 ?쒖옉 以?(?ы듃 8005)...")
    cmd = [
        "C:/Users/dicap/anaconda3/python.exe", "-m", "uvicorn",
        "api.server:app", "--host", "0.0.0.0", "--port", "8005"
    ]
    
    try:
        subprocess.Popen(cmd, cwd="C:/Users/dicap/Github/passivbot")
        return True
    except Exception as e:
        print(f"??API ?쒕쾭 ?쒖옉 ?ㅽ뙣: {e}")
        return False

def main():
    print("=" * 50)
    print("?㏏ 以묐났 ?쒕퉬???뺣━ 諛??⑥씪 ?몄뒪?댁뒪 ?ㅽ뻾")
    print("=" * 50)
    
    # 1. 紐⑤뱺 Streamlit ?꾨줈?몄뒪 醫낅즺
    print("\n?뱧 1?④퀎: Streamlit ?꾨줈?몄뒪 ?뺣━")
    killed_streamlit = kill_all_streamlit()
    
    # 2. 以묐났 ?ы듃 ?ъ슜 ?꾨줈?몄뒪 醫낅즺
    print("\n?뱧 2?④퀎: ?ы듃 異⑸룎 ?꾨줈?몄뒪 ?뺣━")
    conflict_ports = [8501, 8502, 8503, 8505]
    killed_ports = kill_port_processes(conflict_ports)
    
    # 3. ?湲?
    print("\n?뱧 3?④퀎: ?꾨줈?몄뒪 ?뺣━ ?湲?..")
    time.sleep(3)
    
    # 4. ?꾩옱 ?ы듃 ?곹깭 ?뺤씤
    print("\n?뱧 4?④퀎: ?ы듃 ?곹깭 ?뺤씤")
    for port in range(8501, 8506):
        pid = check_port_status(port)
        if pid:
            print(f"?좑툘  ?ы듃 {port}: ?ъ슜 以?(PID {pid})")
        else:
            print(f"???ы듃 {port}: ?ъ슜 媛??)
    
    # 5. API ?쒕쾭 ?쒖옉 (?ы듃 8005)
    print("\n?뱧 5?④퀎: API ?쒕쾭 ?쒖옉")
    api_started = start_api_server()
    
    # 6. Streamlit ?쒖옉 (?ы듃 8504留?
    print("\n?뱧 6?④퀎: Streamlit UI ?쒖옉")
    streamlit_started = start_single_streamlit()
    
    # 7. ?쒖옉 ?湲?諛??뺤씤
    print("\n?뱧 7?④퀎: ?쒕퉬???쒖옉 ?뺤씤")
    time.sleep(5)
    
    # 理쒖쥌 ?곹깭 ?뺤씤
    print("\n" + "=" * 50)
    print("?렞 理쒖쥌 ?쒕퉬???곹깭")
    print("=" * 50)
    
    for port in [8005, 8504]:
        pid = check_port_status(port)
        if pid:
            print(f"???ы듃 {port}: ?ㅽ뻾 以?(PID {pid})")
        else:
            print(f"???ы듃 {port}: ?ㅽ뻾?섏? ?딆쓬")
    
    # 以묐났 ?ы듃 ?뺤씤
    duplicate_ports = []
    for port in [8501, 8502, 8503, 8505]:
        pid = check_port_status(port)
        if pid:
            duplicate_ports.append(port)
    
    if duplicate_ports:
        print(f"?좑툘  以묐났 ?ы듃 諛쒓껄: {duplicate_ports}")
    else:
        print("??以묐났 ?ы듃 ?놁쓬 - 由ъ냼??理쒖쟻???꾨즺!")
    
    print("\n?뙋 ?묒냽 URL:")
    print("   - API ?쒕쾭: http://localhost:8005")
    print("   - Streamlit UI: http://localhost:8504")

if __name__ == "__main__":
    main()

