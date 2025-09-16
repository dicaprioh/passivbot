#!/usr/bin/env python3
"""
Passivbot Service Manager - 以묐났 ?쒕퉬???ㅽ뻾 諛⑹? 諛??듯빀 愿由?
"""

import os
import psutil
import requests
import subprocess
import json
import time
import signal
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import argparse

# ?ㅼ젙 愿由ъ옄 ?꾪룷??
try:
    from src.settings_manager import SystemSettings
except ImportError:
    # ?꾩떆 湲곕낯 ?ㅼ젙 ?대옒??
    class SystemSettings:
        def get_health_check_interval(self): return 300  # 5遺?= 300珥?
        def get_health_check_interval_minutes(self): return 5
        def is_health_check_enabled(self): return True
        def get(self, key, default=None): return default

class ServiceManager:
    def __init__(self, project_root: str = None):
        self.project_root = project_root or self._find_project_root()
        self.settings = SystemSettings()
        self.last_health_check = 0  # 留덉?留??ъ뒪泥댄겕 ?쒓컙
        self.services_config = {
            "api_server": {
                "name": "API Server",
                "script": "api/server.py",
                "ports": [8003],
                "health_endpoint": "/status",
                "process_name": "server.py"
            },
            "backtest_server": {
                "name": "Backtest Server",
                "script": "api/backtest_server.py", 
                "ports": [8003],
                "health_endpoint": "/health",
                "process_name": "backtest_server.py"
            },
            "streamlit": {
                "name": "Streamlit UI",
                "script": "ui/streamlit_app.py",
                "ports": [8504],  # ?⑥씪 ?ы듃濡??쒗븳
                "health_endpoint": None,
                "process_name": "streamlit",
                "command_template": "streamlit run {script} --server.port {port} --server.headless true"
            },
            "trading_bot": {
                "name": "Trading Bot",
                "script": "start_bot.py",
                "ports": [],
                "health_endpoint": None,
                "process_name": "start_bot.py"
            }
        }
        self.conda_python = "C:/Users/dicap/anaconda3/python.exe"
        self.status_file = os.path.join(self.project_root, "service_status.json")
        
    def _find_project_root(self) -> str:
        """?꾨줈?앺듃 猷⑦듃 ?붾젆?좊━ 李얘린"""
        current = Path(__file__).resolve()
        while current.parent != current:
            if (current / "src" / "backtest.py").exists():
                return str(current)
            current = current.parent
        return os.getcwd()

    def get_process_by_cmdline(self, search_terms: List[str]) -> List[psutil.Process]:
        """紐낅졊以??몄닔瑜?湲곕컲?쇰줈 ?꾨줈?몄뒪 李얘린"""
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
            try:
                if proc.info['cmdline']:
                    cmdline = ' '.join(proc.info['cmdline'])
                    if all(term in cmdline for term in search_terms):
                        processes.append(proc)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return processes

    def get_port_usage(self, ports: List[int]) -> Dict[int, Optional[int]]:
        """?ы듃 ?ъ슜 ?곹깭 ?뺤씤"""
        port_usage = {}
        for port in ports:
            pid = None
            try:
                for conn in psutil.net_connections(kind='inet'):
                    if conn.laddr.port == port and conn.status == 'LISTEN':
                        pid = conn.pid
                        break
            except (psutil.AccessDenied, AttributeError):
                pass
            port_usage[port] = pid
        return port_usage

    def check_service_health(self, service_name: str, port: int) -> bool:
        """?쒕퉬???ъ뒪泥댄겕 (?ㅼ젙 湲곕컲 媛꾧꺽 ?쒖뼱)"""
        config = self.services_config.get(service_name)
        if not config or not config.get("health_endpoint"):
            return False
        
        # ?ъ뒪泥댄겕媛 鍮꾪솢?깊솕??寃쎌슦
        if not self.settings.is_health_check_enabled():
            return True  # ?ъ뒪泥댄겕 ?ㅽ궢?섍퀬 True 諛섑솚
            
        # 媛꾧꺽 ?쒖뼱 - ?덈Т ?먯＜ 泥댄겕?섏? ?딅룄濡?
        current_time = time.time()
        interval = self.settings.get_health_check_interval()
        interval_minutes = self.settings.get_health_check_interval_minutes()
        
        if current_time - self.last_health_check < interval:
            # 媛꾧꺽???꾩쭅 ?덈릱?쇰㈃ ?댁쟾 寃곌낵 ?ъ슜 (罹먯떆??寃곌낵 ?먮뒗 True)
            return True
            
        try:
            url = f"http://localhost:{port}{config['health_endpoint']}"
            timeout = self.settings.get('health_check.timeout_seconds', 5)
            response = requests.get(url, timeout=timeout)
            
            # 留덉?留??ъ뒪泥댄겕 ?쒓컙 ?낅뜲?댄듃
            self.last_health_check = current_time
            return response.status_code == 200
        except Exception as e:
            # ?ъ떆??濡쒖쭅
            retry_attempts = self.settings.get('health_check.retry_attempts', 3)
            for attempt in range(retry_attempts):
                try:
                    time.sleep(1)  # 1珥??湲????ъ떆??
                    response = requests.get(url, timeout=timeout)
                    if response.status_code == 200:
                        self.last_health_check = current_time
                        return True
                except:
                    continue
            
            print(f"?좑툘 ?ъ뒪泥댄겕 ?ㅽ뙣: {service_name} (?ы듃 {port}) - {str(e)}")
            print(f"   ?ㅼ쓬 泥댄겕??{interval_minutes}遺??꾩뿉 ?ㅽ뻾?⑸땲??")
            self.last_health_check = current_time
            return False

    def should_run_health_check(self) -> bool:
        """?ъ뒪泥댄겕 ?ㅽ뻾 ?щ? 寃곗젙"""
        if not self.settings.is_health_check_enabled():
            return False
            
        current_time = time.time()
        interval = self.settings.get_health_check_interval()
        return current_time - self.last_health_check >= interval

    def kill_duplicate_services(self, service_name: str, keep_port: int = None) -> List[int]:
        """?ㅻ쭏??以묐났 ?쒕퉬??愿由?- ?ㅼ젙 湲곕컲"""
        config = self.services_config.get(service_name)
        if not config:
            return []

        killed_pids = []
        
        # ?ㅼ젙?먯꽌 理쒕? ?덉슜 ?꾨줈?몄뒪 ??媛?몄삤湲?
        max_allowed = self.settings.get('system.max_duplicate_processes', 2)
        health_check_enabled = self.settings.is_health_check_enabled()
        
        print(f"?뱤 {config['name']} 以묐났 ?꾨줈?몄뒪 愿由??쒖옉 (理쒕? ?덉슜: {max_allowed}媛?")
        
        # 1. ?ы듃 湲곕컲?쇰줈 ?숈씪 ?쒕퉬??李얘린
        all_ports = list(range(8000, 8020))  # ?뺤옣???ы듃 踰붿쐞
        port_usage = self.get_port_usage(all_ports)
        
        service_processes = []
        
        # ?ы듃?먯꽌 ?ㅽ뻾 以묒씤 ?꾨줈?몄뒪???뺤씤
        for port, pid in port_usage.items():
            if pid and port != keep_port:
                # ?ъ뒪泥댄겕濡??쒕퉬??????뺤씤
                is_target_service = False
                is_healthy = False
                
                if health_check_enabled:
                    is_healthy = self.check_service_health(service_name, port)
                    is_target_service = is_healthy  # ?ъ뒪泥댄겕 ?듦낵?섎㈃ 媛숈? ?쒕퉬?ㅻ줈 媛꾩＜
                else:
                    # ?ъ뒪泥댄겕 鍮꾪솢?깊솕 ???꾨줈?몄뒪紐낆쑝濡??뺤씤
                    try:
                        proc = psutil.Process(pid)
                        cmdline = ' '.join(proc.cmdline())
                        is_target_service = config["process_name"] in cmdline
                        is_healthy = True  # ?ъ뒪泥댄겕 鍮꾪솢?깊솕 ??紐⑤몢 ?뺤긽?쇰줈 媛꾩＜
                    except psutil.NoSuchProcess:
                        continue
                
                if is_target_service:
                    service_processes.append({
                        'pid': pid,
                        'port': port,
                        'healthy': is_healthy,
                        'proc': psutil.Process(pid) if pid else None
                    })
        
        # 2. ?꾨줈?몄뒪紐?湲곕컲?쇰줈 異붽? 寃??
        search_terms = [config["process_name"]]
        if service_name == "streamlit":
            search_terms = ["streamlit", "ui/streamlit_app.py"]
        
        processes = self.get_process_by_cmdline(search_terms)
        for proc in processes:
            # ?대? ?ы듃 湲곕컲?쇰줈 李얠? ?꾨줈?몄뒪?몄? ?뺤씤
            already_found = any(sp['pid'] == proc.pid for sp in service_processes)
            if not already_found:
                is_healthy = True  # 湲곕낯?곸쑝濡??뺤긽?쇰줈 媛꾩＜
                if health_check_enabled:
                    # ?꾨줈?몄뒪媛 ?ъ슜?섎뒗 ?ы듃 李얘린 ?쒕룄
                    try:
                        for conn in proc.connections():
                            if conn.status == 'LISTEN':
                                is_healthy = self.check_service_health(service_name, conn.laddr.port)
                                break
                    except (psutil.AccessDenied, psutil.NoSuchProcess):
                        is_healthy = False
                
                service_processes.append({
                    'pid': proc.pid,
                    'port': None,
                    'healthy': is_healthy,
                    'proc': proc
                })
        
        # 3. ?꾩옱 珥??꾨줈?몄뒪 ??怨꾩궛 (+1? ?쒖옉?섎젮???꾩옱 ?꾨줈?몄뒪)
        total_processes = len(service_processes) + 1
        
        print(f"?뱤 {config['name']} ?곹깭: ?ㅽ뻾 以?{len(service_processes)}媛? 珥?{total_processes}媛?(?덉슜: {max_allowed}媛?")
        
        # 4. 珥덇낵???꾨줈?몄뒪留?醫낅즺
        if total_processes > max_allowed:
            excess_count = total_processes - max_allowed
            
            # ?곗꽑?쒖쐞: 鍮꾩젙???꾨줈?몄뒪 ???ы듃 ?녿뒗 ?꾨줈?몄뒪 ???ㅻ옒???꾨줈?몄뒪
            unhealthy_processes = [p for p in service_processes if not p['healthy']]
            no_port_processes = [p for p in service_processes if p['healthy'] and not p['port']]
            healthy_with_port = [p for p in service_processes if p['healthy'] and p['port']]
            
            # 醫낅즺???꾨줈?몄뒪 ?좏깮
            processes_to_kill = []
            
            # 1. 鍮꾩젙???꾨줈?몄뒪 ?곗꽑
            for proc_info in unhealthy_processes[:excess_count]:
                processes_to_kill.append(proc_info)
            
            # 2. ?ы듃 ?녿뒗 ?꾨줈?몄뒪
            remaining = excess_count - len(processes_to_kill)
            if remaining > 0:
                for proc_info in no_port_processes[:remaining]:
                    processes_to_kill.append(proc_info)
            
            # 3. ?뺤긽 ?꾨줈?몄뒪 (留덉?留??섎떒)
            remaining = excess_count - len(processes_to_kill)
            if remaining > 0:
                for proc_info in healthy_with_port[:remaining]:
                    processes_to_kill.append(proc_info)
            
            # ?ㅼ젣 醫낅즺 ?ㅽ뻾
            for proc_info in processes_to_kill:
                try:
                    if proc_info['proc']:
                        proc_info['proc'].terminate()
                        killed_pids.append(proc_info['pid'])
                        
                        status = "?뵦 鍮꾩젙?? if not proc_info['healthy'] else "?좑툘 珥덇낵"
                        port_info = f"?ы듃 {proc_info['port']}" if proc_info['port'] else "?ы듃 誘명솗??
                        print(f"{status} {config['name']} 醫낅즺: PID {proc_info['pid']} ({port_info})")
                        
                except (psutil.NoSuchProcess, psutil.AccessDenied) as e:
                    print(f"?좑툘 PID {proc_info['pid']} 醫낅즺 ?ㅽ뙣: {e}")
            
            print(f"??{config['name']} 以묐났 愿由??꾨즺: {len(killed_pids)}媛?醫낅즺")
        else:
            print(f"??{config['name']} ?꾨줈?몄뒪 ?섍? ?덉슜 踰붿쐞 ?댁엯?덈떎")

        return killed_pids

    def find_available_port(self, preferred_ports: List[int]) -> int:
        """?ъ슜 媛?ν븳 ?ы듃 李얘린"""
        port_usage = self.get_port_usage(preferred_ports + list(range(8000, 8020)))
        
        # ?좏샇 ?ы듃 癒쇱? ?뺤씤
        for port in preferred_ports:
            if port not in port_usage or port_usage[port] is None:
                return port
                
        # 8000-8020 踰붿쐞?먯꽌 ?ъ슜 媛?ν븳 ?ы듃 李얘린
        for port in range(8000, 8020):
            if port not in port_usage or port_usage[port] is None:
                return port
                
        raise RuntimeError("?ъ슜 媛?ν븳 ?ы듃瑜?李얠쓣 ???놁뒿?덈떎")

    def start_service(self, service_name: str, force_restart: bool = False) -> Tuple[bool, str, int]:
        """?쒕퉬???쒖옉"""
        config = self.services_config.get(service_name)
        if not config:
            return False, f"?????녿뒗 ?쒕퉬?? {service_name}", 0

        # 以묐났 ?쒕퉬??醫낅즺
        if force_restart:
            killed = self.kill_duplicate_services(service_name)
            if killed:
                time.sleep(2)  # 醫낅즺 ?湲?

        # ?ъ슜 媛?ν븳 ?ы듃 李얘린
        try:
            port = self.find_available_port(config["ports"])
        except RuntimeError as e:
            return False, str(e), 0

        # ?쒕퉬?ㅻ퀎 ?쒖옉 濡쒖쭅
        try:
            if service_name == "streamlit":
                return self._start_streamlit(port)
            elif service_name in ["api_server", "backtest_server"]:
                return self._start_api_service(service_name, port)
            elif service_name == "trading_bot":
                return self._start_trading_bot()
            else:
                return False, f"吏?먰븯吏 ?딅뒗 ?쒕퉬?? {service_name}", 0
        except Exception as e:
            return False, f"?쒕퉬???쒖옉 ?ㅽ뙣: {str(e)}", 0

    def _start_streamlit(self, port: int) -> Tuple[bool, str, int]:
        """Streamlit ?쒖옉"""
        script_path = os.path.join(self.project_root, "ui/streamlit_app.py")
        
        cmd = [
            self.conda_python, "-m", "streamlit", "run", 
            script_path, "--server.port", str(port),
            "--server.headless", "true"
        ]
        
        env = os.environ.copy()
        env["PATH"] = "C:/Users/dicap/anaconda3;C:/Users/dicap/anaconda3/Scripts;" + env.get("PATH", "")
        
        process = subprocess.Popen(
            cmd, 
            cwd=self.project_root,
            env=env,
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
        )
        
        # ?쒖옉 ?뺤씤
        time.sleep(3)
        if process.poll() is None:
            self._save_service_status("streamlit", process.pid, port)
            return True, f"Streamlit UI ?쒖옉?? http://localhost:{port}", port
        else:
            return False, "Streamlit ?쒖옉 ?ㅽ뙣", 0

    def _start_api_service(self, service_name: str, port: int) -> Tuple[bool, str, int]:
        """API ?쒕퉬???쒖옉"""
        config = self.services_config[service_name]
        script_path = os.path.join(self.project_root, config["script"])
        
        # ?ы듃瑜??섍꼍蹂?섎줈 ?꾨떖
        env = os.environ.copy()
        env["PORT"] = str(port)
        env["SKIP_RUST_COMPILE"] = "1"
        env["USE_PURE_PYTHON"] = "1"
        env["PASSIVBOT_DISABLE_RUST"] = "1"
        env["PATH"] = "C:/Users/dicap/anaconda3;C:/Users/dicap/anaconda3/Scripts;" + env.get("PATH", "")
        
        # uvicorn?쇰줈 ?ㅽ뻾
        cmd = [
            self.conda_python, "-m", "uvicorn",
            f"{config['script'].replace('/', '.').replace('.py', '')}:app",
            "--host", "0.0.0.0", "--port", str(port)
        ]
        
        process = subprocess.Popen(
            cmd,
            cwd=self.project_root,
            env=env,
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
        )
        
        # ?쒖옉 ?뺤씤
        time.sleep(3)
        if process.poll() is None:
            # ?ъ뒪泥댄겕
            if self.check_service_health(service_name, port):
                self._save_service_status(service_name, process.pid, port)
                return True, f"{config['name']} ?쒖옉?? http://localhost:{port}", port
            else:
                process.terminate()
                return False, f"{config['name']} ?ъ뒪泥댄겕 ?ㅽ뙣", 0
        else:
            return False, f"{config['name']} ?쒖옉 ?ㅽ뙣", 0

    def _start_trading_bot(self) -> Tuple[bool, str, int]:
        """?몃젅?대뵫 遊??쒖옉"""
        script_path = os.path.join(self.project_root, "start_bot.py")
        config_path = os.path.join(self.project_root, "ui/uploaded_config.json")
        
        if not os.path.exists(config_path):
            return False, "?ㅼ젙 ?뚯씪???놁뒿?덈떎", 0
            
        cmd = [self.conda_python, script_path, config_path]
        
        env = os.environ.copy()
        env["SKIP_RUST_COMPILE"] = "1"
        env["PATH"] = "C:/Users/dicap/anaconda3;C:/Users/dicap/anaconda3/Scripts;" + env.get("PATH", "")
        
        process = subprocess.Popen(
            cmd,
            cwd=self.project_root,
            env=env,
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
        )
        
        time.sleep(2)
        if process.poll() is None:
            self._save_service_status("trading_bot", process.pid, 0)
            return True, f"Trading Bot ?쒖옉?? PID {process.pid}", 0
        else:
            return False, "Trading Bot ?쒖옉 ?ㅽ뙣", 0

    def _save_service_status(self, service_name: str, pid: int, port: int):
        """?쒕퉬???곹깭 ???""
        status = {}
        if os.path.exists(self.status_file):
            try:
                with open(self.status_file, 'r') as f:
                    status = json.load(f)
            except:
                pass
        
        status[service_name] = {
            "pid": pid,
            "port": port,
            "started_at": time.time(),
            "status": "running"
        }
        
        with open(self.status_file, 'w') as f:
            json.dump(status, f, indent=2)

    def stop_service(self, service_name: str) -> Tuple[bool, str]:
        """?쒕퉬??以묒?"""
        killed = self.kill_duplicate_services(service_name)
        
        if killed:
            # ?곹깭 ?뚯씪 ?낅뜲?댄듃
            if os.path.exists(self.status_file):
                try:
                    with open(self.status_file, 'r') as f:
                        status = json.load(f)
                    if service_name in status:
                        status[service_name]["status"] = "stopped"
                        with open(self.status_file, 'w') as f:
                            json.dump(status, f, indent=2)
                except:
                    pass
            
            return True, f"{self.services_config[service_name]['name']} 以묒???(PIDs: {killed})"
        else:
            return False, f"{service_name} ?쒕퉬?ㅻ? 李얠쓣 ???놁뒿?덈떎"

    def get_services_status(self) -> Dict:
        """紐⑤뱺 ?쒕퉬???곹깭 議고쉶"""
        status = {}
        
        # ??λ맂 ?곹깭 濡쒕뱶
        saved_status = {}
        if os.path.exists(self.status_file):
            try:
                with open(self.status_file, 'r') as f:
                    saved_status = json.load(f)
            except:
                pass
        
        # ?ㅼ젣 ?꾨줈?몄뒪 ?곹깭 ?뺤씤
        all_ports = list(range(8000, 8010))
        port_usage = self.get_port_usage(all_ports)
        
        for service_name, config in self.services_config.items():
            service_status = {
                "name": config["name"],
                "running": False,
                "pid": None,
                "port": None,
                "health": False
            }
            
            # ?꾨줈?몄뒪 ?뺤씤
            search_terms = [config["process_name"]]
            if service_name == "streamlit":
                search_terms = ["streamlit", "ui/streamlit_app.py"]
            
            processes = self.get_process_by_cmdline(search_terms)
            if processes:
                proc = processes[0]  # 泥?踰덉㎏ ?꾨줈?몄뒪 ?ъ슜
                service_status["running"] = True
                service_status["pid"] = proc.pid
                
                # ?ы듃 ?뺤씤
                for port, pid in port_usage.items():
                    if pid == proc.pid:
                        service_status["port"] = port
                        # ?ъ뒪泥댄겕
                        if config.get("health_endpoint"):
                            service_status["health"] = self.check_service_health(service_name, port)
                        break
            
            # ??λ맂 ?뺣낫? 蹂묓빀
            if service_name in saved_status:
                saved = saved_status[service_name]
                if not service_status["running"] and saved.get("pid"):
                    # ?꾨줈?몄뒪媛 ?ㅼ젣濡?醫낅즺?섏뿀?붿? ?뺤씤
                    try:
                        psutil.Process(saved["pid"])
                        service_status.update({
                            "running": True,
                            "pid": saved["pid"],
                            "port": saved.get("port")
                        })
                    except psutil.NoSuchProcess:
                        pass
            
            status[service_name] = service_status
        
        return status

    def cleanup_dead_processes(self):
        """二쎌? ?꾨줈?몄뒪 ?뺣━"""
        if not os.path.exists(self.status_file):
            return
            
        try:
            with open(self.status_file, 'r') as f:
                status = json.load(f)
            
            updated = False
            for service_name in list(status.keys()):
                service_info = status[service_name]
                pid = service_info.get("pid")
                
                if pid:
                    try:
                        proc = psutil.Process(pid)
                        if not proc.is_running():
                            del status[service_name]
                            updated = True
                    except psutil.NoSuchProcess:
                        del status[service_name]
                        updated = True
            
            if updated:
                with open(self.status_file, 'w') as f:
                    json.dump(status, f, indent=2)
                    
        except Exception as e:
            print(f"?뺣━ 以??ㅻ쪟: {e}")

def main():
    parser = argparse.ArgumentParser(description="Passivbot Service Manager")
    parser.add_argument("action", choices=["start", "stop", "restart", "status", "cleanup"], 
                       help="?섑뻾???묒뾽")
    parser.add_argument("service", nargs="?", 
                       choices=["api_server", "backtest_server", "streamlit", "trading_bot", "all"],
                       help="????쒕퉬??)
    parser.add_argument("--force", action="store_true", help="媛뺤젣 ?ъ떆??)
    
    args = parser.parse_args()
    
    manager = ServiceManager()
    
    if args.action == "cleanup":
        manager.cleanup_dead_processes()
        print("??二쎌? ?꾨줈?몄뒪 ?뺣━ ?꾨즺")
        return
    
    if args.action == "status":
        status = manager.get_services_status()
        print("\n?뱤 ?쒕퉬???곹깭:")
        print("-" * 80)
        for service_name, info in status.items():
            running_icon = "?윟" if info["running"] else "?뵶"
            health_icon = "?? if info.get("health") else "??
            port_info = f"Port: {info['port']}" if info["port"] else "No Port"
            pid_info = f"PID: {info['pid']}" if info["pid"] else "No PID"
            
            print(f"{running_icon} {info['name']:<15} | {port_info:<10} | {pid_info:<10} | Health: {health_icon}")
        print("-" * 80)
        return
    
    if not args.service:
        print("?쒕퉬?ㅻ챸??吏?뺥빐二쇱꽭??")
        return
    
    if args.service == "all":
        services = ["backtest_server", "streamlit"]  # 湲곕낯 ?쒕퉬?ㅻ뱾
    else:
        services = [args.service]
    
    for service in services:
        if args.action == "start":
            success, message, port = manager.start_service(service, args.force)
            icon = "?? if success else "??
            print(f"{icon} {message}")
            
        elif args.action == "stop":
            success, message = manager.stop_service(service)
            icon = "?? if success else "??
            print(f"{icon} {message}")
            
        elif args.action == "restart":
            # 以묒? ???쒖옉
            success, message = manager.stop_service(service)
            if success or "李얠쓣 ???놁뒿?덈떎" in message:
                time.sleep(2)
                success, message, port = manager.start_service(service, True)
                icon = "?? if success else "??
                print(f"{icon} {message}")
            else:
                print(f"???ъ떆???ㅽ뙣: {message}")

if __name__ == "__main__":
    main()

