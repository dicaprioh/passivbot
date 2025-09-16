#!/usr/bin/env python3
"""
System Performance Monitor and Optimizer
?쒖뒪???깅뒫 紐⑤땲?곕쭅 諛?理쒖쟻???꾧뎄
"""

import psutil
import time
import json
import os
from pathlib import Path
from typing import Dict, List
import logging

class SystemOptimizer:
    def __init__(self, project_root: str = None):
        self.project_root = project_root or self._find_project_root()
        self.setup_logging()
        
    def _find_project_root(self) -> str:
        current = Path(__file__).resolve()
        while current.parent != current:
            if (current / "src" / "backtest.py").exists():
                return str(current)
            current = current.parent
        return os.getcwd()
        
    def setup_logging(self):
        """濡쒓퉭 ?ㅼ젙"""
        log_file = os.path.join(self.project_root, "logs", "performance.log")
        os.makedirs(os.path.dirname(log_file), exist_ok=True)
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)

    def get_system_stats(self) -> Dict:
        """?쒖뒪??由ъ냼???ъ슜???뺤씤"""
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            # ?ㅽ듃?뚰겕 ?듦퀎
            net_io = psutil.net_io_counters()
            
            stats = {
                "timestamp": time.time(),
                "cpu": {
                    "usage_percent": cpu_percent,
                    "count": psutil.cpu_count(),
                    "frequency": psutil.cpu_freq()._asdict() if psutil.cpu_freq() else None
                },
                "memory": {
                    "total": memory.total,
                    "available": memory.available,
                    "used": memory.used,
                    "percent": memory.percent
                },
                "disk": {
                    "total": disk.total,
                    "used": disk.used,
                    "free": disk.free,
                    "percent": disk.percent
                },
                "network": {
                    "bytes_sent": net_io.bytes_sent,
                    "bytes_recv": net_io.bytes_recv,
                    "packets_sent": net_io.packets_sent,
                    "packets_recv": net_io.packets_recv
                }
            }
            
            return stats
            
        except Exception as e:
            self.logger.error(f"?쒖뒪???듦퀎 ?섏쭛 ?ㅽ뙣: {e}")
            return {}

    def get_passivbot_processes(self) -> List[Dict]:
        """Passivbot 愿???꾨줈?몄뒪 ?뺣낫"""
        processes = []
        
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent', 'cmdline']):
            try:
                if proc.info['cmdline']:
                    cmdline = ' '.join(proc.info['cmdline'])
                    if any(keyword in cmdline.lower() for keyword in ['passivbot', 'streamlit', 'uvicorn', 'backtest']):
                        proc_info = {
                            "pid": proc.info['pid'],
                            "name": proc.info['name'],
                            "cpu_percent": proc.info['cpu_percent'],
                            "memory_percent": proc.info['memory_percent'],
                            "cmdline": cmdline[:100] + "..." if len(cmdline) > 100 else cmdline
                        }
                        processes.append(proc_info)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
                
        return processes

    def optimize_system_settings(self) -> Dict[str, str]:
        """?쒖뒪???ㅼ젙 理쒖쟻??沅뚯옣?ы빆"""
        stats = self.get_system_stats()
        recommendations = {}
        
        # CPU 理쒖쟻??
        if stats.get("cpu", {}).get("usage_percent", 0) > 80:
            recommendations["cpu"] = "CPU ?ъ슜?됱씠 ?믪뒿?덈떎. ?꾨줈?몄뒪 ?섎? 以꾩씠嫄곕굹 n_cpus ?ㅼ젙????떠蹂댁꽭??"
        
        # 硫붾え由?理쒖쟻??
        memory_percent = stats.get("memory", {}).get("percent", 0)
        if memory_percent > 85:
            recommendations["memory"] = "硫붾え由??ъ슜?됱씠 ?믪뒿?덈떎. 罹먯떆 ?ш린瑜?以꾩씠嫄곕굹 compress_cache瑜??쒖꽦?뷀븯?몄슂."
        elif memory_percent < 50:
            recommendations["memory"] = "硫붾え由??ъ쑀媛 ?덉뒿?덈떎. 罹먯떆 ?ш린瑜??섎젮 ?깅뒫???μ긽?쒗궗 ???덉뒿?덈떎."
        
        # ?붿뒪??理쒖쟻??
        disk_percent = stats.get("disk", {}).get("percent", 0)
        if disk_percent > 90:
            recommendations["disk"] = "?붿뒪??怨듦컙??遺議깊빀?덈떎. ?ㅻ옒??濡쒓렇??諛깊뀒?ㅽ듃 寃곌낵瑜??뺣━?섏꽭??"
        
        return recommendations

    def create_optimized_settings(self) -> Dict:
        """理쒖쟻?붾맂 ?ㅼ젙 ?앹꽦"""
        cpu_count = psutil.cpu_count()
        memory_gb = psutil.virtual_memory().total / (1024**3)
        
        settings = {
            "performance": {
                "n_cpus": max(1, min(cpu_count - 1, 8)),  # CPU 肄붿뼱 ??- 1, 理쒕? 8
                "memory_limit_gb": int(memory_gb * 0.7),  # 硫붾え由ъ쓽 70% ?ъ슜
                "cache_size_days": 7 if memory_gb > 16 else 3,  # 硫붾え由ъ뿉 ?곕Ⅸ 罹먯떆 ?ш린
                "compress_cache": memory_gb < 8,  # 8GB 誘몃쭔?????뺤텞 ?쒖꽦??
                "execution_delay_seconds": 2 if cpu_count >= 8 else 3,  # CPU???곕Ⅸ ?ㅽ뻾 吏??
                "max_concurrent_positions": min(8, cpu_count),  # CPU???곕Ⅸ 理쒕? ?ъ???
            },
            "network": {
                "timeout_seconds": 10,
                "retry_count": 3,
                "rate_limit_per_second": 10,
            },
            "logging": {
                "level": "INFO",
                "max_file_size_mb": 100,
                "backup_count": 5,
                "log_rotation": True
            }
        }
        
        return settings

    def save_performance_report(self):
        """?깅뒫 由ы룷?????""
        report = {
            "timestamp": time.time(),
            "system_stats": self.get_system_stats(),
            "passivbot_processes": self.get_passivbot_processes(),
            "recommendations": self.optimize_system_settings(),
            "optimized_settings": self.create_optimized_settings()
        }
        
        report_file = os.path.join(self.project_root, "logs", "performance_report.json")
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        self.logger.info(f"?깅뒫 由ы룷????λ맖: {report_file}")
        return report

    def monitor_continuous(self, duration_minutes: int = 60, interval_seconds: int = 30):
        """?곗냽 紐⑤땲?곕쭅"""
        end_time = time.time() + (duration_minutes * 60)
        
        self.logger.info(f"{duration_minutes}遺꾧컙 ?쒖뒪??紐⑤땲?곕쭅 ?쒖옉")
        
        while time.time() < end_time:
            try:
                stats = self.get_system_stats()
                processes = self.get_passivbot_processes()
                
                self.logger.info(f"CPU: {stats.get('cpu', {}).get('usage_percent', 0):.1f}% | "
                               f"Memory: {stats.get('memory', {}).get('percent', 0):.1f}% | "
                               f"Processes: {len(processes)}")
                
                time.sleep(interval_seconds)
                
            except KeyboardInterrupt:
                self.logger.info("紐⑤땲?곕쭅 以묐떒??)
                break
            except Exception as e:
                self.logger.error(f"紐⑤땲?곕쭅 ?ㅻ쪟: {e}")
                time.sleep(interval_seconds)

def main():
    optimizer = SystemOptimizer()
    
    print("?뵩 ?쒖뒪???깅뒫 理쒖쟻???꾧뎄")
    print("=" * 50)
    
    # ?꾩옱 ?곹깭 ?뺤씤
    print("\n?뱤 ?꾩옱 ?쒖뒪???곹깭:")
    stats = optimizer.get_system_stats()
    print(f"CPU ?ъ슜?? {stats.get('cpu', {}).get('usage_percent', 0):.1f}%")
    print(f"硫붾え由??ъ슜?? {stats.get('memory', {}).get('percent', 0):.1f}%")
    print(f"?붿뒪???ъ슜?? {stats.get('disk', {}).get('percent', 0):.1f}%")
    
    # Passivbot ?꾨줈?몄뒪
    print("\n?쨼 Passivbot ?꾨줈?몄뒪:")
    processes = optimizer.get_passivbot_processes()
    for proc in processes:
        print(f"PID {proc['pid']}: {proc['name']} - CPU: {proc['cpu_percent']:.1f}% Memory: {proc['memory_percent']:.1f}%")
    
    # 理쒖쟻??沅뚯옣?ы빆
    print("\n?뮕 理쒖쟻??沅뚯옣?ы빆:")
    recommendations = optimizer.optimize_system_settings()
    for category, recommendation in recommendations.items():
        print(f"{category}: {recommendation}")
    
    # ?깅뒫 由ы룷?????
    report = optimizer.save_performance_report()
    print(f"\n?뱞 ?깅뒫 由ы룷????λ맖")
    
    return report

if __name__ == "__main__":
    main()

