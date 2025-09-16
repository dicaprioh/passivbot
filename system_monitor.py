"""
PassivBot ?쒖뒪??紐⑤땲?곕쭅 諛??먮룞 蹂듦뎄 ?쒖뒪??
System Monitoring and Auto-Recovery System
"""

import psutil
import requests
import subprocess
import time
import json
import logging
import threading
import os
import socket
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# 濡쒓퉭 ?ㅼ젙
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/system_monitor.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('SystemMonitor')

class ServiceConfig:
    """?쒕퉬???ㅼ젙 ?대옒??""
    def __init__(self, name: str, port: int, start_command: str, health_endpoint: str = None, 
                 working_dir: str = None, env_vars: Dict[str, str] = None):
        self.name = name
        self.port = port
        self.start_command = start_command
        self.health_endpoint = health_endpoint or f"http://localhost:{port}/health"
        self.working_dir = working_dir or str(Path.cwd())
        self.env_vars = env_vars or {}
        self.process = None
        self.last_check = None
        self.failure_count = 0
        self.last_restart = None

class SystemMonitor:
    """?쒖뒪??紐⑤땲?곕쭅 諛??먮룞 蹂듦뎄 ?대옒??""
    
    def __init__(self, config_file: str = "system_monitor_config.json"):
        self.config_file = config_file
        self.services: Dict[str, ServiceConfig] = {}
        self.monitoring = False
        self.check_interval = 30  # 30珥덈쭏??泥댄겕
        self.max_failures = 3  # 理쒕? ?ㅽ뙣 ?잛닔
        self.restart_cooldown = 300  # 5遺??ъ떆??荑⑤떎??
        self.load_config()
        
        # 濡쒓렇 ?붾젆?좊━ ?앹꽦
        Path("logs").mkdir(exist_ok=True)
        
    def load_config(self):
        """紐⑤땲?곕쭅 ?ㅼ젙 濡쒕뱶"""
        try:
            if Path(self.config_file).exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config_data = json.load(f)
                    
                for service_data in config_data.get('services', []):
                    service = ServiceConfig(
                        name=service_data['name'],
                        port=service_data['port'],
                        start_command=service_data['start_command'],
                        health_endpoint=service_data.get('health_endpoint'),
                        working_dir=service_data.get('working_dir'),
                        env_vars=service_data.get('env_vars', {})
                    )
                    self.services[service.name] = service
                    
                self.check_interval = config_data.get('check_interval', 30)
                self.max_failures = config_data.get('max_failures', 3)
                self.restart_cooldown = config_data.get('restart_cooldown', 300)
                
        except Exception as e:
            logger.error(f"?ㅼ젙 ?뚯씪 濡쒕뱶 ?ㅽ뙣: {e}")
            self.create_default_config()
    
    def create_default_config(self):
        """湲곕낯 ?ㅼ젙 ?뚯씪 ?앹꽦"""
        default_config = {
            "check_interval": 30,
            "max_failures": 3,
            "restart_cooldown": 300,
            "services": [
                {
                    "name": "api_server",
                    "port": 8003,
                    "start_command": "C:\\Users\\dicap\\anaconda3\\python.exe -m uvicorn api.server:app --host 0.0.0.0 --port 8003",
                    "health_endpoint": "http://localhost:8003/health",
                    "working_dir": str(Path.cwd()),
                    "env_vars": {}
                },
                {
                    "name": "backtest_server",
                    "port": 8007,
                    "start_command": "C:\\Users\\dicap\\anaconda3\\python.exe api/backtest_server.py",
                    "health_endpoint": "http://localhost:8007/health",
                    "working_dir": str(Path.cwd()),
                    "env_vars": {
                        "SKIP_RUST_COMPILE": "1",
                        "USE_PURE_PYTHON": "1",
                        "PASSIVBOT_DISABLE_RUST": "1"
                    }
                },
                {
                    "name": "main_ui",
                    "port": 8501,
                    "start_command": "C:\\Users\\dicap\\anaconda3\\python.exe -m streamlit run ui/streamlit_app.py --server.port 8501",
                    "health_endpoint": "http://localhost:8501",
                    "working_dir": str(Path.cwd()),
                    "env_vars": {}
                },
                {
                    "name": "investment_config",
                    "port": 8523,
                    "start_command": "C:\\Users\\dicap\\anaconda3\\python.exe -m streamlit run ui/investment_config_manager.py --server.port 8523",
                    "health_endpoint": "http://localhost:8523",
                    "working_dir": str(Path.cwd()),
                    "env_vars": {}
                },
                {
                    "name": "symbol_manager",
                    "port": 8532,
                    "start_command": "C:\\Users\\dicap\\anaconda3\\python.exe -m streamlit run ui/symbol_manager.py --server.port 8532",
                    "health_endpoint": "http://localhost:8532",
                    "working_dir": str(Path.cwd()),
                    "env_vars": {}
                }
            ]
        }
        
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(default_config, f, indent=2, ensure_ascii=False)
        
        logger.info(f"湲곕낯 ?ㅼ젙 ?뚯씪 ?앹꽦: {self.config_file}")
        self.load_config()
    
    def is_port_listening(self, port: int) -> bool:
        """?ы듃媛 listening ?곹깭?몄? ?뺤씤"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex(('localhost', port))
            sock.close()
            return result == 0
        except:
            return False
    
    def check_service_health(self, service: ServiceConfig) -> Tuple[bool, str]:
        """?쒕퉬???ъ뒪 泥댄겕"""
        try:
            # 1. ?ы듃 泥댄겕
            if not self.is_port_listening(service.port):
                return False, f"?ы듃 {service.port}媛 listening ?곹깭媛 ?꾨떂"
            
            # 2. HTTP ?ъ뒪 泥댄겕 (API ?쒕쾭??寃쎌슦)
            if service.health_endpoint:
                try:
                    response = requests.get(service.health_endpoint, timeout=10)
                    if response.status_code == 200:
                        return True, "?뺤긽"
                    else:
                        return False, f"HTTP ?곹깭 肄붾뱶: {response.status_code}"
                except requests.RequestException as e:
                    # Streamlit ?쒕퉬?ㅻ뒗 ?ъ뒪 ?붾뱶?ъ씤?멸? ?놁쓣 ???덉쑝誘濡??ы듃留?泥댄겕
                    if "streamlit" in service.start_command.lower():
                        return True, "Streamlit ?쒕퉬???ы듃 ?뺤씤??
                    return False, f"HTTP ?붿껌 ?ㅽ뙣: {str(e)}"
            
            return True, "?ы듃 listening ?뺤씤"
            
        except Exception as e:
            return False, f"?ъ뒪 泥댄겕 ?ㅻ쪟: {str(e)}"
    
    def find_process_by_port(self, port: int) -> Optional[psutil.Process]:
        """?ы듃瑜??ъ슜?섎뒗 ?꾨줈?몄뒪 李얘린"""
        try:
            for conn in psutil.net_connections(kind='inet'):
                if conn.laddr.port == port and conn.status == psutil.CONN_LISTEN:
                    try:
                        return psutil.Process(conn.pid)
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        continue
        except Exception as e:
            logger.error(f"?ы듃 {port} ?꾨줈?몄뒪 李얘린 ?ㅽ뙣: {e}")
        return None
    
    def kill_service(self, service: ServiceConfig) -> bool:
        """?쒕퉬???꾨줈?몄뒪 醫낅즺"""
        try:
            # ??λ맂 ?꾨줈?몄뒪媛 ?덉쑝硫?醫낅즺
            if service.process and service.process.poll() is None:
                service.process.terminate()
                time.sleep(2)
                if service.process.poll() is None:
                    service.process.kill()
                service.process = None
                logger.info(f"{service.name} ?꾨줈?몄뒪 醫낅즺??)
                return True
            
            # ?ы듃濡??꾨줈?몄뒪 李얠븘??醫낅즺
            process = self.find_process_by_port(service.port)
            if process:
                process.terminate()
                time.sleep(2)
                if process.is_running():
                    process.kill()
                logger.info(f"{service.name} ?ы듃 {service.port} ?꾨줈?몄뒪 醫낅즺??)
                return True
                
        except Exception as e:
            logger.error(f"{service.name} ?꾨줈?몄뒪 醫낅즺 ?ㅽ뙣: {e}")
        
        return False
    
    def start_service(self, service: ServiceConfig) -> bool:
        """?쒕퉬???쒖옉"""
        try:
            # 湲곗〈 ?꾨줈?몄뒪 醫낅즺
            self.kill_service(service)
            time.sleep(3)
            
            # ?섍꼍 蹂???ㅼ젙
            env = dict(os.environ)
            env.update(service.env_vars)
            
            # ???꾨줈?몄뒪 ?쒖옉
            logger.info(f"{service.name} ?쒕퉬???쒖옉 以? {service.start_command}")
            
            process = subprocess.Popen(
                service.start_command.split(),
                cwd=service.working_dir,
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, 'CREATE_NO_WINDOW') else 0
            )
            
            service.process = process
            service.last_restart = datetime.now()
            service.failure_count = 0
            
            # ?쒕퉬?ㅺ? ?쒖옉???뚭퉴吏 ?湲?(理쒕? 30珥?
            for _ in range(30):
                time.sleep(1)
                if self.is_port_listening(service.port):
                    logger.info(f"{service.name} ?쒕퉬???쒖옉 ?꾨즺 (?ы듃: {service.port})")
                    return True
            
            logger.error(f"{service.name} ?쒕퉬???쒖옉 ???ы듃 {service.port}媛 ?쒖꽦?붾릺吏 ?딆쓬")
            return False
            
        except Exception as e:
            logger.error(f"{service.name} ?쒕퉬???쒖옉 ?ㅽ뙣: {e}")
            return False
    
    def check_and_recover_service(self, service: ServiceConfig):
        """?쒕퉬??泥댄겕 諛?蹂듦뎄"""
        is_healthy, status = self.check_service_health(service)
        service.last_check = datetime.now()
        
        if is_healthy:
            logger.debug(f"{service.name}: {status}")
            service.failure_count = 0
        else:
            service.failure_count += 1
            logger.warning(f"{service.name} ?ъ뒪 泥댄겕 ?ㅽ뙣 ({service.failure_count}/{self.max_failures}): {status}")
            
            # 理쒕? ?ㅽ뙣 ?잛닔 ?꾨떖 ???ъ떆??
            if service.failure_count >= self.max_failures:
                # ?ъ떆??荑⑤떎??泥댄겕
                if (service.last_restart and 
                    datetime.now() - service.last_restart < timedelta(seconds=self.restart_cooldown)):
                    logger.info(f"{service.name} ?ъ떆??荑⑤떎??以?..")
                    return
                
                logger.error(f"{service.name} ?먮룞 蹂듦뎄 ?쒕룄...")
                if self.start_service(service):
                    logger.info(f"{service.name} ?먮룞 蹂듦뎄 ?깃났!")
                    self.log_incident(service.name, "?먮룞 蹂듦뎄 ?깃났", status)
                else:
                    logger.error(f"{service.name} ?먮룞 蹂듦뎄 ?ㅽ뙣!")
                    self.log_incident(service.name, "?먮룞 蹂듦뎄 ?ㅽ뙣", status)
    
    def log_incident(self, service_name: str, action: str, details: str):
        """?μ븷 濡쒓렇 湲곕줉"""
        incident = {
            "timestamp": datetime.now().isoformat(),
            "service": service_name,
            "action": action,
            "details": details
        }
        
        incident_log_file = Path("logs/incidents.json")
        incidents = []
        
        if incident_log_file.exists():
            try:
                with open(incident_log_file, 'r', encoding='utf-8') as f:
                    incidents = json.load(f)
            except:
                incidents = []
        
        incidents.append(incident)
        
        # 理쒓렐 100媛??몄떆?섑듃留??좎?
        if len(incidents) > 100:
            incidents = incidents[-100:]
        
        with open(incident_log_file, 'w', encoding='utf-8') as f:
            json.dump(incidents, f, indent=2, ensure_ascii=False)
    
    def monitor_loop(self):
        """紐⑤땲?곕쭅 硫붿씤 猷⑦봽"""
        logger.info("?쒖뒪??紐⑤땲?곕쭅 ?쒖옉")
        
        while self.monitoring:
            try:
                for service in self.services.values():
                    if self.monitoring:  # 紐⑤땲?곕쭅??以묐떒?섏뿀?붿? 泥댄겕
                        self.check_and_recover_service(service)
                
                # 泥댄겕 媛꾧꺽留뚰겮 ?湲?
                for _ in range(self.check_interval):
                    if not self.monitoring:
                        break
                    time.sleep(1)
                    
            except Exception as e:
                logger.error(f"紐⑤땲?곕쭅 猷⑦봽 ?ㅻ쪟: {e}")
                time.sleep(10)
        
        logger.info("?쒖뒪??紐⑤땲?곕쭅 醫낅즺")
    
    def start_monitoring(self):
        """紐⑤땲?곕쭅 ?쒖옉"""
        if self.monitoring:
            logger.warning("紐⑤땲?곕쭅???대? ?ㅽ뻾 以묒엯?덈떎")
            return
        
        self.monitoring = True
        self.monitor_thread = threading.Thread(target=self.monitor_loop, daemon=True)
        self.monitor_thread.start()
        logger.info("?쒖뒪??紐⑤땲?곕쭅 ?ㅻ젅???쒖옉??)
    
    def stop_monitoring(self):
        """紐⑤땲?곕쭅 以묒?"""
        if not self.monitoring:
            logger.warning("紐⑤땲?곕쭅???ㅽ뻾?섏? ?딄퀬 ?덉뒿?덈떎")
            return
        
        self.monitoring = False
        if hasattr(self, 'monitor_thread'):
            self.monitor_thread.join(timeout=10)
        logger.info("?쒖뒪??紐⑤땲?곕쭅 以묒???)
    
    def start_all_services(self):
        """紐⑤뱺 ?쒕퉬???쒖옉"""
        logger.info("紐⑤뱺 ?쒕퉬???쒖옉 以?..")
        for service in self.services.values():
            if not self.is_port_listening(service.port):
                self.start_service(service)
            else:
                logger.info(f"{service.name} ?대? ?ㅽ뻾 以?(?ы듃: {service.port})")
    
    def stop_all_services(self):
        """紐⑤뱺 ?쒕퉬??以묒?"""
        logger.info("紐⑤뱺 ?쒕퉬??以묒? 以?..")
        for service in self.services.values():
            self.kill_service(service)
    
    def get_status(self) -> Dict:
        """?쒖뒪???곹깭 諛섑솚"""
        try:
            # Windows?먯꽌 ?붿뒪???ъ슜??媛?몄삤湲?
            disk_percent = 0
            try:
                disk_usage = psutil.disk_usage('C:')
                disk_percent = (disk_usage.used / disk_usage.total) * 100
            except:
                disk_percent = 0
            
            status = {
                "monitoring": self.monitoring,
                "services": {},
                "system_info": {
                    "cpu_percent": psutil.cpu_percent(),
                    "memory_percent": psutil.virtual_memory().percent,
                    "disk_percent": disk_percent
                }
            }
            
            for name, service in self.services.items():
                is_healthy, health_status = self.check_service_health(service)
                status["services"][name] = {
                    "name": service.name,
                    "port": service.port,
                    "healthy": is_healthy,
                    "status": health_status,
                    "failure_count": service.failure_count,
                    "last_check": service.last_check.isoformat() if service.last_check else None,
                    "last_restart": service.last_restart.isoformat() if service.last_restart else None
                }
            
            return status
        except Exception as e:
            logger.error(f"?곹깭 議고쉶 以??ㅻ쪟: {e}")
            return {
                "monitoring": False,
                "services": {},
                "system_info": {
                    "cpu_percent": 0,
                    "memory_percent": 0,
                    "disk_percent": 0
                }
            }

# CLI ?명꽣?섏씠??
if __name__ == "__main__":
    import argparse
    import os
    
    parser = argparse.ArgumentParser(description="PassivBot ?쒖뒪??紐⑤땲??)
    parser.add_argument("action", choices=["start", "stop", "status", "monitor", "restart"], 
                       help="?ㅽ뻾???≪뀡")
    parser.add_argument("--service", help="?뱀젙 ?쒕퉬???대쫫 (?좏깮?ы빆)")
    parser.add_argument("--config", default="system_monitor_config.json", 
                       help="?ㅼ젙 ?뚯씪 寃쎈줈")
    
    args = parser.parse_args()
    
    monitor = SystemMonitor(args.config)
    
    if args.action == "start":
        if args.service:
            if args.service in monitor.services:
                monitor.start_service(monitor.services[args.service])
            else:
                print(f"?쒕퉬??'{args.service}'瑜?李얠쓣 ???놁뒿?덈떎")
        else:
            monitor.start_all_services()
    
    elif args.action == "stop":
        if args.service:
            if args.service in monitor.services:
                monitor.kill_service(monitor.services[args.service])
            else:
                print(f"?쒕퉬??'{args.service}'瑜?李얠쓣 ???놁뒿?덈떎")
        else:
            monitor.stop_all_services()
    
    elif args.action == "status":
        status = monitor.get_status()
        print(json.dumps(status, indent=2, ensure_ascii=False))
    
    elif args.action == "monitor":
        try:
            monitor.start_monitoring()
            print("紐⑤땲?곕쭅???쒖옉?섏뿀?듬땲?? Ctrl+C濡?以묒??섏꽭??")
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            monitor.stop_monitoring()
            print("\n紐⑤땲?곕쭅??以묒??섏뿀?듬땲??")
    
    elif args.action == "restart":
        if args.service:
            if args.service in monitor.services:
                service = monitor.services[args.service]
                monitor.kill_service(service)
                time.sleep(3)
                monitor.start_service(service)
            else:
                print(f"?쒕퉬??'{args.service}'瑜?李얠쓣 ???놁뒿?덈떎")
        else:
            monitor.stop_all_services()
            time.sleep(5)
            monitor.start_all_services()

