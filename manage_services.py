#!/usr/bin/env python3
"""
Passivbot ?쒕퉬??愿由??ㅽ겕由쏀듃
- 湲곗〈 ?쒕쾭 ?뺤씤 諛?以묐났 諛⑹?
- ?덉쟾???쒕쾭 ?ъ떆??
- ?ы듃 ?곹깭 ?뺤씤
"""

import requests
import subprocess
import time
import sys
import psutil

class ServiceManager:
    def __init__(self):
        self.api_port = 8003
        self.streamlit_port = 8502
        self.api_url = f"http://127.0.0.1:{self.api_port}"
        self.streamlit_url = f"http://localhost:{self.streamlit_port}"
    
    def check_port(self, port):
        """?ы듃媛 ?ъ슜 以묒씤吏 ?뺤씤"""
        for conn in psutil.net_connections():
            if conn.laddr.port == port:
                return True
        return False
    
    def check_api_server(self):
        """API ?쒕쾭 ?곹깭 ?뺤씤"""
        try:
            response = requests.get(f"{self.api_url}/status", timeout=5)
            if response.status_code == 200:
                return True, "API ?쒕쾭 ?뺤긽 ?댁쁺 以?
        except:
            pass
        return False, "API ?쒕쾭 ?곌껐 ?ㅽ뙣"
    
    def check_streamlit(self):
        """Streamlit ?쒕쾭 ?곹깭 ?뺤씤"""
        try:
            response = requests.get(self.streamlit_url, timeout=5)
            if response.status_code == 200:
                return True, "Streamlit ?쒕쾭 ?뺤긽 ?댁쁺 以?
        except:
            pass
        return False, "Streamlit ?쒕쾭 ?곌껐 ?ㅽ뙣"
    
    def get_running_processes(self):
        """?ㅽ뻾 以묒씤 Python ?꾨줈?몄뒪 ?뺤씤"""
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
            try:
                if proc.info['name'] == 'python.exe':
                    cmdline = ' '.join(proc.info['cmdline'])
                    if 'uvicorn' in cmdline or 'streamlit' in cmdline:
                        processes.append({
                            'pid': proc.info['pid'],
                            'cmd': cmdline
                        })
            except:
                continue
        return processes
    
    def status(self):
        """?꾩껜 ?쒕퉬???곹깭 ?뺤씤"""
        print("?뵇 Passivbot ?쒕퉬???곹깭 ?뺤씤")
        print("=" * 50)
        
        # API ?쒕쾭 ?뺤씤
        api_running, api_msg = self.check_api_server()
        print(f"API ?쒕쾭 (?ы듃 {self.api_port}): {'?? if api_running else '??} {api_msg}")
        
        # Streamlit ?뺤씤
        streamlit_running, streamlit_msg = self.check_streamlit()
        print(f"Streamlit (?ы듃 {self.streamlit_port}): {'?? if streamlit_running else '??} {streamlit_msg}")
        
        # ?ㅽ뻾 以묒씤 ?꾨줈?몄뒪
        processes = self.get_running_processes()
        if processes:
            print("\n?뵩 ?ㅽ뻾 以묒씤 愿???꾨줈?몄뒪:")
            for proc in processes:
                print(f"  PID {proc['pid']}: {proc['cmd'][:80]}...")
        
        return api_running, streamlit_running
    
    def start_api_server(self, force=False):
        """API ?쒕쾭 ?쒖옉 (以묐났 諛⑹?)"""
        api_running, _ = self.check_api_server()
        
        if api_running and not force:
            print(f"??API ?쒕쾭媛 ?대? ?ы듃 {self.api_port}?먯꽌 ?ㅽ뻾 以묒엯?덈떎.")
            return True
        
        if self.check_port(self.api_port):
            if not force:
                print(f"?좑툘 ?ы듃 {self.api_port}媛 ?대? ?ъ슜 以묒엯?덈떎.")
                return False
            else:
                print(f"?봽 媛뺤젣 ?ъ떆?? ?ы듃 {self.api_port} ?뺣━ 以?..")
                self.stop_process_on_port(self.api_port)
                time.sleep(2)
        
        print(f"?? API ?쒕쾭 ?쒖옉 以?.. (?ы듃 {self.api_port})")
        cmd = [
            "C:/Users/dicap/anaconda3/python.exe",
            "-m", "uvicorn", "api.server:app",
            "--host", "127.0.0.1",
            "--port", str(self.api_port)
        ]
        
        try:
            subprocess.Popen(cmd, cwd="C:/Users/dicap/Github/passivbot")
            time.sleep(3)  # ?쒕쾭 ?쒖옉 ?湲?
            
            api_running, msg = self.check_api_server()
            if api_running:
                print("??API ?쒕쾭媛 ?깃났?곸쑝濡??쒖옉?섏뿀?듬땲??")
                return True
            else:
                print("??API ?쒕쾭 ?쒖옉 ?ㅽ뙣")
                return False
        except Exception as e:
            print(f"??API ?쒕쾭 ?쒖옉 ?ㅻ쪟: {e}")
            return False
    
    def start_streamlit(self, force=False):
        """Streamlit ?쒖옉 (以묐났 諛⑹?)"""
        streamlit_running, _ = self.check_streamlit()
        
        if streamlit_running and not force:
            print(f"??Streamlit???대? ?ы듃 {self.streamlit_port}?먯꽌 ?ㅽ뻾 以묒엯?덈떎.")
            return True
        
        if self.check_port(self.streamlit_port):
            if not force:
                print(f"?좑툘 ?ы듃 {self.streamlit_port}媛 ?대? ?ъ슜 以묒엯?덈떎.")
                return False
            else:
                print(f"?봽 媛뺤젣 ?ъ떆?? ?ы듃 {self.streamlit_port} ?뺣━ 以?..")
                self.stop_process_on_port(self.streamlit_port)
                time.sleep(2)
        
        print(f"?? Streamlit ?쒖옉 以?.. (?ы듃 {self.streamlit_port})")
        cmd = [
            "C:/Users/dicap/anaconda3/python.exe",
            "-m", "streamlit", "run", "ui/streamlit_app.py",
            "--server.port", str(self.streamlit_port),
            "--server.headless", "true"
        ]
        
        try:
            subprocess.Popen(cmd, cwd="C:/Users/dicap/Github/passivbot")
            time.sleep(3)  # ?쒕쾭 ?쒖옉 ?湲?
            
            streamlit_running, msg = self.check_streamlit()
            if streamlit_running:
                print("??Streamlit???깃났?곸쑝濡??쒖옉?섏뿀?듬땲??")
                print(f"?벑 釉뚮씪?곗??먯꽌 ?묒냽: {self.streamlit_url}")
                return True
            else:
                print("??Streamlit ?쒖옉 ?ㅽ뙣")
                return False
        except Exception as e:
            print(f"??Streamlit ?쒖옉 ?ㅻ쪟: {e}")
            return False
    
    def stop_process_on_port(self, port):
        """?뱀젙 ?ы듃???꾨줈?몄뒪 醫낅즺"""
        for conn in psutil.net_connections():
            if conn.laddr.port == port:
                try:
                    proc = psutil.Process(conn.pid)
                    proc.terminate()
                    print(f"?썞 ?ы듃 {port}???꾨줈?몄뒪 {conn.pid} 醫낅즺")
                except:
                    pass
    
    def restart_all(self):
        """紐⑤뱺 ?쒕퉬???ъ떆??""
        print("?봽 紐⑤뱺 ?쒕퉬???ъ떆??以?..")
        
        # 湲곗〈 ?쒕퉬??以묒?
        self.stop_process_on_port(self.api_port)
        self.stop_process_on_port(self.streamlit_port)
        time.sleep(3)
        
        # ?덈줈 ?쒖옉
        api_ok = self.start_api_server(force=True)
        streamlit_ok = self.start_streamlit(force=True)
        
        if api_ok and streamlit_ok:
            print("??紐⑤뱺 ?쒕퉬?ㅺ? ?깃났?곸쑝濡??ъ떆?묐릺?덉뒿?덈떎!")
        else:
            print("?좑툘 ?쇰? ?쒕퉬???ъ떆?묒뿉 ?ㅽ뙣?덉뒿?덈떎.")
        
        return api_ok, streamlit_ok

def main():
    manager = ServiceManager()
    
    if len(sys.argv) < 2:
        print("?ъ슜踰? python manage_services.py [status|start-api|start-streamlit|restart]")
        return
    
    command = sys.argv[1]
    
    if command == "status":
        manager.status()
    elif command == "start-api":
        manager.start_api_server()
    elif command == "start-streamlit":
        manager.start_streamlit()
    elif command == "restart":
        manager.restart_all()
    else:
        print("?????녿뒗 紐낅졊?댁엯?덈떎.")

if __name__ == "__main__":
    main()

