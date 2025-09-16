"""
諛깃렇?쇱슫???쒕퉬??留ㅻ땲? - ?곕???李??놁씠 ?쒕퉬???ㅽ뻾
"""

import os
import sys
import json
import time
import psutil
import subprocess
import threading
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import logging
import gc
import weakref

# 由ъ냼??理쒖쟻???꾪룷??
try:
    from src.resource_optimizer import global_optimizer, memory_profiler
    OPTIMIZER_AVAILABLE = True
except ImportError:
    OPTIMIZER_AVAILABLE = False
    def memory_profiler(func):
        return func

# 濡쒓퉭 ?ㅼ젙 (?뚯씪濡쒕쭔 異쒕젰)
log_dir = Path(__file__).parent / "logs"
log_dir.mkdir(exist_ok=True)
log_file = log_dir / "service_manager.log"

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file, encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class BackgroundServiceManager:
    """諛깃렇?쇱슫?쒖뿉???ㅽ뻾?섎뒗 ?쒕퉬??留ㅻ땲?"""
    
    def __init__(self, base_dir: str = None):
        self.base_dir = Path(base_dir) if base_dir else Path(__file__).parent.parent
        self.status_file = self.base_dir / "service_status.json"
        self.pid_file = self.base_dir / "service_manager.pid"
        
        # ?쒕퉬???뺤쓽
        self.services = {
            "main_app": {
                "name": "硫붿씤 ?좏뵆由ъ??댁뀡",
                "file": "ui/streamlit_app.py",
                "port": 8501,
                "startup_order": 1,
                "auto_restart": True
            },
            "service_launcher": {
                "name": "?쒕퉬??愿由ъ옄",
                "file": "ui/service_launcher.py", 
                "port": 8500,
                "startup_order": 0,
                "auto_restart": True
            },
            "investment_config": {
                "name": "?ъ옄?ㅼ젙 愿由ъ옄",
                "file": "ui/investment_config_manager.py",
                "port": 8523,
                "startup_order": 2,
                "auto_restart": False
            },
            "system_settings": {
                "name": "?쒖뒪???ㅼ젙",
                "file": "ui/simple_settings.py",
                "port": 8522,
                "startup_order": 3,
                "auto_restart": False
            },
            "symbol_manager": {
                "name": "?щ낵 愿由ъ옄",
                "file": "ui/symbol_manager.py",
                "port": 8532,
                "startup_order": 4,
                "auto_restart": False
            }
        }
        
        self.running_services = weakref.WeakValueDictionary()  # 硫붾え由??⑥쑉?곸씤 ?쏀븳 李몄“ ?ъ슜
        self.shutdown_event = threading.Event()
        self._resource_monitor = None
        self._optimization_thread = None
        
        # 理쒖쟻???ㅼ젙
        if OPTIMIZER_AVAILABLE:
            global_optimizer.optimize_system()
            self._start_resource_monitoring()
    
    def _start_resource_monitoring(self):
        """由ъ냼??紐⑤땲?곕쭅 ?쒖옉"""
        def monitor_resources():
            while not self.shutdown_event.is_set():
                try:
                    # 硫붾え由??ъ슜???뺤씤
                    import psutil
                    process = psutil.Process()
                    memory_percent = process.memory_percent()
                    
                    if memory_percent > 80:  # 80% ?댁긽
                        logger.warning(f"?믪? 硫붾え由??ъ슜??媛먯?: {memory_percent:.1f}%")
                        if OPTIMIZER_AVAILABLE:
                            global_optimizer.force_garbage_collection()
                    
                    # CPU ?ъ슜???뺤씤
                    cpu_percent = process.cpu_percent(interval=1)
                    if cpu_percent > 90:  # 90% ?댁긽
                        logger.warning(f"?믪? CPU ?ъ슜??媛먯?: {cpu_percent:.1f}%")
                    
                    time.sleep(30)  # 30珥덈쭏???뺤씤
                    
                except Exception as e:
                    logger.error(f"由ъ냼??紐⑤땲?곕쭅 ?ㅻ쪟: {e}")
                    time.sleep(60)
        
        self._resource_monitor = threading.Thread(target=monitor_resources, daemon=True)
        self._resource_monitor.start()
    
    @memory_profiler
    def create_no_window_process(self, command: str, cwd: str = None) -> subprocess.Popen:
        """?곕???李??놁씠 ?꾨줈?몄뒪 ?ㅽ뻾"""
        
        # Windows?먯꽌 ?곕???李??④린湲?
        if os.name == 'nt':  # Windows
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            startupinfo.wShowWindow = subprocess.SW_HIDE
            
            process = subprocess.Popen(
                command,
                shell=True,
                cwd=cwd or str(self.base_dir),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                stdin=subprocess.PIPE,
                startupinfo=startupinfo,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
        else:  # Linux/Mac
            process = subprocess.Popen(
                command,
                shell=True,
                cwd=cwd or str(self.base_dir),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                stdin=subprocess.PIPE
            )
        
        return process
    
    def start_service(self, service_name: str) -> Tuple[bool, str, int]:
        """?쒕퉬???쒖옉"""
        try:
            if service_name not in self.services:
                return False, f"?????녿뒗 ?쒕퉬?? {service_name}", 0
            
            service_config = self.services[service_name]
            
            # ?대? ?ㅽ뻾 以묒씤吏 ?뺤씤
            if service_name in self.running_services:
                pid = self.running_services[service_name]['pid']
                if self.is_process_running(pid):
                    return True, f"?쒕퉬?ㅺ? ?대? ?ㅽ뻾 以묒엯?덈떎", service_config['port']
            
            # ?ы듃 ?ъ슜 媛?ν븳吏 ?뺤씤
            if not self.is_port_available(service_config['port']):
                return False, f"?ы듃 {service_config['port']}媛 ?대? ?ъ슜 以묒엯?덈떎", 0
            
            # 紐낅졊???앹꽦
            python_exe = r"C:\Users\dicap\anaconda3\python.exe"
            command = f'"{python_exe}" -m streamlit run {service_config["file"]} --server.port {service_config["port"]} --server.headless true'
            
            logger.info(f"?쒕퉬???쒖옉: {service_name}")
            logger.info(f"紐낅졊?? {command}")
            
            # 諛깃렇?쇱슫???꾨줈?몄뒪 ?쒖옉
            process = self.create_no_window_process(command)
            
            # ?좎떆 ?湲????꾨줈?몄뒪 ?곹깭 ?뺤씤
            time.sleep(3)
            
            if process.poll() is None:  # ?꾨줈?몄뒪媛 ?꾩쭅 ?ㅽ뻾 以?
                self.running_services[service_name] = {
                    'pid': process.pid,
                    'port': service_config['port'],
                    'process': process,
                    'started_at': datetime.now().isoformat(),
                    'config': service_config
                }
                
                self.save_status()
                logger.info(f"??{service_name} ?쒖옉 ?깃났 (PID: {process.pid}, ?ы듃: {service_config['port']})")
                return True, f"?쒕퉬?ㅺ? ?깃났?곸쑝濡??쒖옉?섏뿀?듬땲??, service_config['port']
            else:
                stdout, stderr = process.communicate()
                error_msg = stderr.decode('utf-8', errors='ignore') if stderr else "?????녿뒗 ?ㅻ쪟"
                logger.error(f"??{service_name} ?쒖옉 ?ㅽ뙣: {error_msg}")
                return False, f"?쒕퉬???쒖옉 ?ㅽ뙣: {error_msg}", 0
        
        except Exception as e:
            logger.error(f"?쒕퉬???쒖옉 ?ㅻ쪟: {e}")
            return False, f"?쒕퉬???쒖옉 ?ㅻ쪟: {str(e)}", 0
    
    def stop_service(self, service_name: str) -> bool:
        """?쒕퉬??以묒?"""
        try:
            if service_name not in self.running_services:
                return True
            
            service_info = self.running_services[service_name]
            process = service_info.get('process')
            pid = service_info.get('pid')
            
            logger.info(f"?쒕퉬??以묒?: {service_name} (PID: {pid})")
            
            # ?꾨줈?몄뒪 醫낅즺
            if process and process.poll() is None:
                process.terminate()
                time.sleep(2)
                if process.poll() is None:
                    process.kill()
            
            elif pid and self.is_process_running(pid):
                psutil.Process(pid).terminate()
            
            # ?쒕퉬??紐⑸줉?먯꽌 ?쒓굅
            del self.running_services[service_name]
            self.save_status()
            
            logger.info(f"??{service_name} 以묒? ?꾨즺")
            return True
        
        except Exception as e:
            logger.error(f"?쒕퉬??以묒? ?ㅻ쪟: {e}")
            return False
    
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
    
    def start_all_services(self) -> Dict[str, Tuple[bool, str, int]]:
        """紐⑤뱺 ?쒕퉬???쒖옉 (?쒖옉 ?쒖꽌 怨좊젮)"""
        results = {}
        
        # ?쒖옉 ?쒖꽌???곕씪 ?뺣젹
        sorted_services = sorted(
            self.services.items(),
            key=lambda x: x[1]['startup_order']
        )
        
        for service_name, config in sorted_services:
            success, message, port = self.start_service(service_name)
            results[service_name] = (success, message, port)
            
            if success:
                logger.info(f"??{config['name']} ?쒖옉 ?깃났")
            else:
                logger.error(f"??{config['name']} ?쒖옉 ?ㅽ뙣: {message}")
            
            # ?쒕퉬??媛??쒖옉 媛꾧꺽
            time.sleep(2)
        
        return results
    
    def stop_all_services(self):
        """紐⑤뱺 ?쒕퉬??以묒?"""
        logger.info("紐⑤뱺 ?쒕퉬??以묒? ?쒖옉")
        
        for service_name in list(self.running_services.keys()):
            self.stop_service(service_name)
        
        logger.info("紐⑤뱺 ?쒕퉬??以묒? ?꾨즺")
    
    def health_check_loop(self):
        """?ъ뒪泥댄겕 猷⑦봽"""
        logger.info("?ъ뒪泥댄겕 猷⑦봽 ?쒖옉")
        
        while not self.shutdown_event.is_set():
            try:
                # 二쎌? ?꾨줈?몄뒪 ?뺣━
                dead_services = []
                for service_name, service_info in self.running_services.items():
                    pid = service_info['pid']
                    if not self.is_process_running(pid):
                        logger.warning(f"二쎌? ?꾨줈?몄뒪 諛쒓껄: {service_name} (PID: {pid})")
                        dead_services.append(service_name)
                
                # 二쎌? ?쒕퉬???쒓굅 諛??먮룞 ?ъ떆??
                for service_name in dead_services:
                    service_info = self.running_services[service_name]
                    config = service_info['config']
                    
                    del self.running_services[service_name]
                    
                    if config.get('auto_restart', False):
                        logger.info(f"?먮룞 ?ъ떆?? {service_name}")
                        self.start_service(service_name)
                
                if dead_services:
                    self.save_status()
                
                # 30珥덈쭏???ъ뒪泥댄겕
                self.shutdown_event.wait(30)
            
            except Exception as e:
                logger.error(f"?ъ뒪泥댄겕 ?ㅻ쪟: {e}")
                self.shutdown_event.wait(30)
        
        logger.info("?ъ뒪泥댄겕 猷⑦봽 醫낅즺")
    
    def save_status(self):
        """?쒕퉬???곹깭 ???""
        try:
            status = {
                'manager_pid': os.getpid(),
                'last_update': datetime.now().isoformat(),
                'services': {}
            }
            
            for service_name, service_info in self.running_services.items():
                status['services'][service_name] = {
                    'name': service_info['config']['name'],
                    'pid': service_info['pid'],
                    'port': service_info['port'],
                    'started_at': service_info['started_at'],
                    'status': 'running',
                    'url': f"http://localhost:{service_info['port']}"
                }
            
            with open(self.status_file, 'w', encoding='utf-8') as f:
                json.dump(status, f, indent=2, ensure_ascii=False)
        
        except Exception as e:
            logger.error(f"?곹깭 ????ㅽ뙣: {e}")
    
    def load_status(self) -> Dict:
        """?쒕퉬???곹깭 濡쒕뱶"""
        try:
            if self.status_file.exists():
                with open(self.status_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            logger.error(f"?곹깭 濡쒕뱶 ?ㅽ뙣: {e}")
        
        return {}
    
    def save_pid(self):
        """留ㅻ땲? PID ???""
        try:
            with open(self.pid_file, 'w') as f:
                f.write(str(os.getpid()))
        except Exception as e:
            logger.error(f"PID ????ㅽ뙣: {e}")
    
    def remove_pid(self):
        """留ㅻ땲? PID ?뚯씪 ?쒓굅"""
        try:
            if self.pid_file.exists():
                self.pid_file.unlink()
        except Exception as e:
            logger.error(f"PID ?뚯씪 ?쒓굅 ?ㅽ뙣: {e}")
    
    def run(self):
        """?쒕퉬??留ㅻ땲? 硫붿씤 ?ㅽ뻾"""
        logger.info("=== PassivBot 諛깃렇?쇱슫???쒕퉬??留ㅻ땲? ?쒖옉 ===")
        
        # PID ???
        self.save_pid()
        
        try:
            # 紐⑤뱺 ?쒕퉬???쒖옉
            logger.info("紐⑤뱺 ?쒕퉬???쒖옉 以?..")
            results = self.start_all_services()
            
            # 寃곌낵 濡쒓렇
            success_count = sum(1 for success, _, _ in results.values() if success)
            total_count = len(results)
            
            logger.info(f"?쒕퉬???쒖옉 ?꾨즺: {success_count}/{total_count} ?깃났")
            
            for service_name, (success, message, port) in results.items():
                status = "?? if success else "??
                logger.info(f"{status} {self.services[service_name]['name']}: {message}")
                if success:
                    logger.info(f"   URL: http://localhost:{port}")
            
            # ?ъ뒪泥댄겕 ?ㅻ젅???쒖옉
            health_thread = threading.Thread(target=self.health_check_loop, daemon=True)
            health_thread.start()
            
            logger.info("?쒕퉬??留ㅻ땲?媛 諛깃렇?쇱슫?쒖뿉???ㅽ뻾 以묒엯?덈떎...")
            logger.info("以묒??섎젮硫?Ctrl+C瑜??꾨Ⅴ?몄슂")
            
            # 硫붿씤 猷⑦봽
            while not self.shutdown_event.is_set():
                time.sleep(10)
                self.save_status()
        
        except KeyboardInterrupt:
            logger.info("醫낅즺 ?좏샇 ?섏떊")
        except Exception as e:
            logger.error(f"?쒕퉬??留ㅻ땲? ?ㅻ쪟: {e}")
        finally:
            self.shutdown()
    
    def shutdown(self):
        """?쒕퉬??留ㅻ땲? 醫낅즺"""
        logger.info("?쒕퉬??留ㅻ땲? 醫낅즺 以?..")
        
        # 醫낅즺 ?대깽???ㅼ젙
        self.shutdown_event.set()
        
        # 紐⑤뱺 ?쒕퉬??以묒?
        self.stop_all_services()
        
        # PID ?뚯씪 ?쒓굅
        self.remove_pid()
        
        logger.info("?쒕퉬??留ㅻ땲? 醫낅즺 ?꾨즺")


def main():
    """硫붿씤 ?⑥닔"""
    manager = BackgroundServiceManager()
    
    try:
        manager.run()
    except Exception as e:
        logger.error(f"?쒕퉬??留ㅻ땲? ?ㅽ뻾 ?ㅻ쪟: {e}")
        manager.shutdown()


if __name__ == "__main__":
    main()

