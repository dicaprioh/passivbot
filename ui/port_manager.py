"""
?듯빀 ?ы듃 愿由??쒖뒪??
- ?쒕퉬?ㅻ퀎 ?ы듃 ?먮룞 ?좊떦
- ?꾨줈?몄뒪 ?곹깭 紐⑤땲?곕쭅
- ?먮룞 ?뺣━ 諛?蹂듦뎄
"""

import json
import psutil
import subprocess
import time
import threading
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PortManager:
    def __init__(self, base_dir: str = None):
        self.base_dir = Path(base_dir) if base_dir else Path(__file__).parent.parent
        self.port_file = self.base_dir / "port_usage.json"
        self.config_file = self.base_dir / "ui" / "service_config.json"
        
        # ?쒕퉬?ㅻ퀎 湲곕낯 ?ы듃 踰붿쐞
        self.service_ports = {
            "main_app": (8501, 8505),
            "investment_config": (8520, 8525),
            "system_settings": (8526, 8530),
            "symbol_manager": (8531, 8535),
            # API server typically runs on 8003 range in this project
            "api_server": (8003, 8010),
            "backtest_server": (8546, 8550)
        }
        
        self.active_services = {}
        self.load_service_config()
    
    def load_service_config(self):
        """?쒕퉬???ㅼ젙 濡쒕뱶"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    self.config = json.load(f)
            else:
                self.config = self.create_default_config()
                self.save_service_config()
        except Exception as e:
            logger.error(f"?ㅼ젙 濡쒕뱶 ?ㅽ뙣: {e}")
            self.config = self.create_default_config()
    
    def create_default_config(self) -> Dict:
        """湲곕낯 ?쒕퉬???ㅼ젙 ?앹꽦"""
        return {
            "services": {
                "main_app": {
                    "name": "硫붿씤 ?좏뵆由ъ??댁뀡",
                    "file": "ui/streamlit_app.py",
                    "command_template": "C:\\Users\\dicap\\anaconda3\\python.exe -m streamlit run {file} --server.port {port}",
                    "health_check": "/",
                    "auto_restart": True,
                    "dependencies": []
                },
                "investment_config": {
                    "name": "?ъ옄?ㅼ젙 愿由ъ옄",
                    "file": "ui/investment_config_manager.py",
                    "command_template": "C:\\Users\\dicap\\anaconda3\\python.exe -m streamlit run {file} --server.port {port}",
                    "health_check": "/",
                    "auto_restart": True,
                    "dependencies": []
                },
                "system_settings": {
                    "name": "?쒖뒪???ㅼ젙",
                    "file": "ui/simple_settings.py",
                    "command_template": "C:\\Users\\dicap\\anaconda3\\python.exe -m streamlit run {file} --server.port {port}",
                    "health_check": "/",
                    "auto_restart": True,
                    "dependencies": []
                },
                "symbol_manager": {
                    "name": "?щ낵 愿由ъ옄",
                    "file": "ui/symbol_manager.py",
                    "command_template": "C:\\Users\\dicap\\anaconda3\\python.exe -m streamlit run {file} --server.port {port}",
                    "health_check": "/",
                    "auto_restart": True,
                    "dependencies": []
                }
                ,
                "api_server": {
                    "name": "API ?쒕쾭",
                    "file": "api/server.py",
                    # use uvicorn to run FastAPI; specify full conda python invocation
                    "command_template": "C:\\Users\\dicap\\anaconda3\\python.exe -m uvicorn api.server:app --host 0.0.0.0 --port {port}",
                    "health_check": "/status",
                    "auto_restart": True,
                    "dependencies": []
                }
            },
            "global_settings": {
                "health_check_interval": 30,
                "max_restart_attempts": 3,
                "restart_delay": 5
            }
        }
    
    def save_service_config(self):
        """?쒕퉬???ㅼ젙 ???""
        try:
            self.config_file.parent.mkdir(exist_ok=True)
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"?ㅼ젙 ????ㅽ뙣: {e}")
    
    def find_available_port(self, service_name: str) -> int:
        """?쒕퉬?ㅻ퀎 ?ъ슜 媛?ν븳 ?ы듃 李얘린"""
        if service_name not in self.service_ports:
            raise ValueError(f"?????녿뒗 ?쒕퉬?? {service_name}")
        
        start_port, end_port = self.service_ports[service_name]
        
        for port in range(start_port, end_port + 1):
            if self.is_port_available(port):
                return port
        
        raise RuntimeError(f"{service_name}???ъ슜?????덈뒗 ?ы듃媛 ?놁뒿?덈떎 ({start_port}-{end_port})")
    
    def is_port_available(self, port: int) -> bool:
        """?ы듃 ?ъ슜 媛???щ? ?뺤씤"""
        for conn in psutil.net_connections():
            if conn.laddr.port == port and conn.status == 'LISTEN':
                return False
        return True
    
    def is_process_running(self, pid: int) -> bool:
        """?꾨줈?몄뒪 ?ㅽ뻾 ?곹깭 ?뺤씤"""
        try:
            process = psutil.Process(pid)
            return process.is_running()
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            return False
    
    def cleanup_dead_processes(self):
        """二쎌? ?꾨줈?몄뒪 ?뺣━"""
        try:
            if not self.port_file.exists():
                return
            
            with open(self.port_file, 'r', encoding='utf-8') as f:
                port_data = json.load(f)
            
            cleaned = False
            for service_name, service_info in port_data.items():
                if isinstance(service_info, dict) and 'pid' in service_info:
                    if not self.is_process_running(service_info['pid']):
                        logger.info(f"二쎌? ?꾨줈?몄뒪 ?뺣━: {service_name} (PID: {service_info['pid']})")
                        # ?ы듃 ?뺣낫 ?낅뜲?댄듃
                        service_info['pid'] = None
                        service_info['status'] = 'stopped'
                        cleaned = True
            
            if cleaned:
                with open(self.port_file, 'w', encoding='utf-8') as f:
                    json.dump(port_data, f, indent=2, ensure_ascii=False)
        
        except Exception as e:
            logger.error(f"?꾨줈?몄뒪 ?뺣━ ?ㅽ뙣: {e}")
    
    def start_service(self, service_name: str, port: Optional[int] = None) -> Tuple[bool, str, int]:
        """?쒕퉬???쒖옉"""
        try:
            self.cleanup_dead_processes()
            
            if service_name not in self.config['services']:
                return False, f"?????녿뒗 ?쒕퉬?? {service_name}", 0
            
            service_config = self.config['services'][service_name]
            
            # ?ы듃 ?좊떦
            if port is None:
                port = self.find_available_port(service_name)
            elif not self.is_port_available(port):
                return False, f"?ы듃 {port}媛 ?대? ?ъ슜 以묒엯?덈떎", 0
            
            # 紐낅졊???앹꽦
            file_path = self.base_dir / service_config['file']
            if not file_path.exists():
                return False, f"?쒕퉬???뚯씪??李얠쓣 ???놁뒿?덈떎: {file_path}", 0
            
            command = service_config['command_template'].format(
                file=service_config['file'],
                port=port
            )
            
            # ?꾨줈?몄뒪 ?쒖옉
            logger.info(f"?쒕퉬???쒖옉: {service_name} on port {port}")
            logger.info(f"紐낅졊?? {command}")
            # prepare log files
            logs_dir = self.base_dir / "logs"
            logs_dir.mkdir(exist_ok=True)
            stdout_log = logs_dir / f"{service_name}_{port}.stdout.log"
            stderr_log = logs_dir / f"{service_name}_{port}.stderr.log"

            process = subprocess.Popen(
                command,
                shell=True,
                cwd=str(self.base_dir),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, 'CREATE_NO_WINDOW') else 0
            )

            def _stream_to_file(stream, path):
                try:
                    with open(path, 'ab') as f:
                        while True:
                            chunk = stream.readline()
                            if not chunk:
                                break
                            if isinstance(chunk, str):
                                chunk = chunk.encode('utf-8', errors='ignore')
                            f.write(chunk)
                            f.flush()
                except Exception as e:
                    logger.error(f"濡쒓렇 ?ㅽ듃由щ컢 ?ㅽ뙣 ({path}): {e}")

            # start background threads to capture stdout/stderr while process runs
            try:
                import threading
                t_out = threading.Thread(target=_stream_to_file, args=(process.stdout, stdout_log), daemon=True)
                t_err = threading.Thread(target=_stream_to_file, args=(process.stderr, stderr_log), daemon=True)
                t_out.start()
                t_err.start()
            except Exception:
                logger.exception("濡쒓렇 ?ㅻ젅???쒖옉 ?ㅽ뙣")
            
            # ?좎떆 ?湲????꾨줈?몄뒪 ?곹깭 ?뺤씤
            time.sleep(2)

            if process.poll() is None:  # ?꾨줈?몄뒪媛 ?꾩쭅 ?ㅽ뻾 以?
                self.register_service(service_name, port, process.pid)
                self.active_services[service_name] = {
                    'port': port,
                    'pid': process.pid,
                    'process': process,
                    'started_at': datetime.now().isoformat()
                }
                logger.info(f"濡쒓렇 ?뚯씪: stdout={stdout_log}, stderr={stderr_log}")
                return True, f"?쒕퉬?ㅺ? ?깃났?곸쑝濡??쒖옉?섏뿀?듬땲??, port
            else:
                # capture any immediate stderr/stdout
                try:
                    stdout, stderr = process.communicate(timeout=5)
                except Exception as e:
                    logger.error(f"communicate() failed: {e}")
                    stdout, stderr = b"", b""

                # write whatever captured to log files
                try:
                    if stdout:
                        with open(stdout_log, 'ab') as f:
                            f.write(stdout)
                    if stderr:
                        with open(stderr_log, 'ab') as f:
                            f.write(stderr)
                except Exception as e:
                    logger.error(f"濡쒓렇 ????ㅽ뙣: {e}")

                error_msg = stderr.decode('utf-8', errors='ignore') if stderr else "?????녿뒗 ?ㅻ쪟"
                logger.error(f"?쒕퉬???쒖옉 ?ㅽ뙣: {error_msg}")
                return False, f"?쒕퉬???쒖옉 ?ㅽ뙣: {error_msg}", 0
        
        except Exception as e:
            logger.error(f"?쒕퉬???쒖옉 ?ㅻ쪟: {e}")
            return False, f"?쒕퉬???쒖옉 ?ㅻ쪟: {str(e)}", 0
    
    def register_service(self, service_name: str, port: int, pid: int):
        """?쒕퉬???깅줉"""
        try:
            port_data = {}
            if self.port_file.exists():
                with open(self.port_file, 'r', encoding='utf-8') as f:
                    port_data = json.load(f)
            
            # ?쒕퉬???뺣낫 ?낅뜲?댄듃
            if service_name not in port_data:
                port_data[service_name] = {'history': []}
            
            port_data[service_name].update({
                'last_port': port,
                'pid': pid,
                'started_at': datetime.now().isoformat(),
                'status': 'running'
            })
            
            # ?덉뒪?좊━??異붽?
            port_data[service_name]['history'].append({
                'port': port,
                'pid': pid,
                'started_at': datetime.now().isoformat()
            })
            
            # ?덉뒪?좊━ ?ш린 ?쒗븳 (理쒓렐 10媛쒕쭔 蹂닿?)
            if len(port_data[service_name]['history']) > 10:
                port_data[service_name]['history'] = port_data[service_name]['history'][-10:]
            
            with open(self.port_file, 'w', encoding='utf-8') as f:
                json.dump(port_data, f, indent=2, ensure_ascii=False)
        
        except Exception as e:
            logger.error(f"?쒕퉬???깅줉 ?ㅽ뙣: {e}")
    
    def stop_service(self, service_name: str) -> bool:
        """?쒕퉬??以묒?"""
        try:
            if service_name in self.active_services:
                service_info = self.active_services[service_name]
                process = service_info.get('process')
                pid = service_info.get('pid')
                
                if process and process.poll() is None:
                    process.terminate()
                    time.sleep(2)
                    if process.poll() is None:
                        process.kill()
                
                elif pid and self.is_process_running(pid):
                    psutil.Process(pid).terminate()
                
                del self.active_services[service_name]
                return True
            
            # ?ы듃 ?뚯씪?먯꽌???곹깭 ?낅뜲?댄듃
            if self.port_file.exists():
                with open(self.port_file, 'r', encoding='utf-8') as f:
                    port_data = json.load(f)
                
                if service_name in port_data:
                    port_data[service_name]['status'] = 'stopped'
                    port_data[service_name]['pid'] = None
                
                with open(self.port_file, 'w', encoding='utf-8') as f:
                    json.dump(port_data, f, indent=2, ensure_ascii=False)
            
            return True
        
        except Exception as e:
            logger.error(f"?쒕퉬??以묒? ?ㅽ뙣: {e}")
            return False
    
    def get_service_status(self) -> Dict:
        """紐⑤뱺 ?쒕퉬???곹깭 議고쉶"""
        self.cleanup_dead_processes()
        
        status = {}
        
        try:
            if self.port_file.exists():
                with open(self.port_file, 'r', encoding='utf-8') as f:
                    port_data = json.load(f)
            else:
                port_data = {}
            
            for service_name in self.config['services'].keys():
                if service_name in port_data:
                    service_info = port_data[service_name]
                    pid = service_info.get('pid')
                    is_running = pid and self.is_process_running(pid)
                    
                    status[service_name] = {
                        'name': self.config['services'][service_name]['name'],
                        'port': service_info.get('last_port'),
                        'pid': pid,
                        'status': 'running' if is_running else 'stopped',
                        'started_at': service_info.get('started_at'),
                        'url': f"http://localhost:{service_info.get('last_port')}" if is_running else None
                    }
                else:
                    status[service_name] = {
                        'name': self.config['services'][service_name]['name'],
                        'port': None,
                        'pid': None,
                        'status': 'stopped',
                        'started_at': None,
                        'url': None
                    }
        
        except Exception as e:
            logger.error(f"?곹깭 議고쉶 ?ㅽ뙣: {e}")
        
        return status
    
    def start_all_services(self) -> Dict[str, Tuple[bool, str, int]]:
        """紐⑤뱺 ?쒕퉬???쒖옉"""
        results = {}
        
        # ?섏〈???쒖꽌 怨좊젮?섏뿬 ?쒖옉
        service_order = ['main_app', 'investment_config', 'system_settings', 'symbol_manager']
        
        for service_name in service_order:
            if service_name in self.config['services']:
                success, message, port = self.start_service(service_name)
                results[service_name] = (success, message, port)
                
                if success:
                    logger.info(f"??{service_name} ?쒖옉 ?깃났 (?ы듃: {port})")
                else:
                    logger.error(f"??{service_name} ?쒖옉 ?ㅽ뙣: {message}")
                
                # ?쒕퉬??媛??쒖옉 媛꾧꺽
                time.sleep(1)
        
        return results
    
    def stop_all_services(self) -> Dict[str, bool]:
        """紐⑤뱺 ?쒕퉬??以묒?"""
        results = {}
        
        for service_name in self.config['services'].keys():
            results[service_name] = self.stop_service(service_name)
        
        return results
    
    def health_check_loop(self):
        """?쒕퉬???곹깭 紐⑤땲?곕쭅 猷⑦봽"""
        while True:
            try:
                self.cleanup_dead_processes()
                
                # ?먮룞 ?ъ떆?묒씠 ?꾩슂???쒕퉬???뺤씤
                status = self.get_service_status()
                for service_name, service_status in status.items():
                    if (service_status['status'] == 'stopped' and 
                        self.config['services'][service_name].get('auto_restart', False)):
                        
                        logger.info(f"?먮룞 ?ъ떆?? {service_name}")
                        self.start_service(service_name)
                
                time.sleep(self.config['global_settings']['health_check_interval'])
            
            except Exception as e:
                logger.error(f"?ъ뒪泥댄겕 ?ㅻ쪟: {e}")
                time.sleep(30)


# ?꾩뿭 ?ы듃 留ㅻ땲? ?몄뒪?댁뒪
port_manager = PortManager()

def get_port_manager() -> PortManager:
    """?ы듃 留ㅻ땲? ?몄뒪?댁뒪 諛섑솚"""
    return port_manager

