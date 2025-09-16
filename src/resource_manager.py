#!/usr/bin/env python3
"""
?쒖뒪??由ъ냼??紐⑤땲?곕쭅 諛?愿由?媛쒖꽑 紐⑤뱢
Enhanced System Resource Monitoring and Management
"""

import psutil
import time
import threading
import logging
import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from pathlib import Path
import weakref
import gc
from collections import deque, defaultdict

logger = logging.getLogger(__name__)

@dataclass
class ResourceSnapshot:
    """由ъ냼???ㅻ깄???곗씠???대옒??""
    timestamp: float
    cpu_percent: float
    memory_rss_mb: float
    memory_percent: float
    disk_usage_percent: float
    network_bytes_sent: int
    network_bytes_recv: int
    open_files: int
    threads_count: int
    process_count: int

@dataclass
class AlertThreshold:
    """?뚮┝ ?꾧퀎媛??ㅼ젙"""
    cpu_warning: float = 80.0
    cpu_critical: float = 95.0
    memory_warning: float = 80.0
    memory_critical: float = 95.0
    disk_warning: float = 85.0
    disk_critical: float = 95.0

class ResourceMonitor:
    """?쒖뒪??由ъ냼??紐⑤땲?곕쭅"""
    
    def __init__(self, 
                 interval: int = 30, 
                 history_size: int = 720,  # 6?쒓컙 (30珥?媛꾧꺽)
                 log_file: str = "logs/resource_monitor.log"):
        self.interval = interval
        self.history_size = history_size
        self.log_file = Path(log_file)
        self.log_file.parent.mkdir(exist_ok=True)
        
        self.snapshots = deque(maxlen=history_size)
        self.thresholds = AlertThreshold()
        self.monitoring = False
        self.monitor_thread = None
        self.alert_cooldown = defaultdict(float)  # ?뚮┝ 荑⑤떎??
        self.cooldown_duration = 300  # 5遺?
        
        self.process = psutil.Process()
        self.system_info = {}
        
    def start_monitoring(self):
        """紐⑤땲?곕쭅 ?쒖옉"""
        if self.monitoring:
            logger.warning("紐⑤땲?곕쭅???대? ?ㅽ뻾 以묒엯?덈떎")
            return
        
        self.monitoring = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()
        logger.info("由ъ냼??紐⑤땲?곕쭅 ?쒖옉")
    
    def stop_monitoring(self):
        """紐⑤땲?곕쭅 以묒?"""
        self.monitoring = False
        if self.monitor_thread and self.monitor_thread.is_alive():
            self.monitor_thread.join(timeout=5)
        logger.info("由ъ냼??紐⑤땲?곕쭅 以묒?")
    
    def _monitor_loop(self):
        """紐⑤땲?곕쭅 猷⑦봽"""
        while self.monitoring:
            try:
                snapshot = self._take_snapshot()
                self.snapshots.append(snapshot)
                self._check_thresholds(snapshot)
                self._log_snapshot(snapshot)
                
                time.sleep(self.interval)
                
            except Exception as e:
                logger.error(f"紐⑤땲?곕쭅 ?ㅻ쪟: {e}")
                time.sleep(self.interval)
    
    def _take_snapshot(self) -> ResourceSnapshot:
        """?꾩옱 由ъ냼???ㅻ깄???앹꽦"""
        try:
            # CPU ?뺣낫
            cpu_percent = self.process.cpu_percent()
            
            # 硫붾え由??뺣낫
            memory_info = self.process.memory_info()
            memory_percent = self.process.memory_percent()
            
            # ?붿뒪???뺣낫
            disk_usage = psutil.disk_usage('/')
            disk_percent = (disk_usage.used / disk_usage.total) * 100
            
            # ?ㅽ듃?뚰겕 ?뺣낫
            try:
                net_io = psutil.net_io_counters()
                net_sent = net_io.bytes_sent
                net_recv = net_io.bytes_recv
            except:
                net_sent = net_recv = 0
            
            # ?꾨줈?몄뒪 ?뺣낫
            try:
                open_files = len(self.process.open_files())
            except:
                open_files = 0
            
            threads_count = self.process.num_threads()
            process_count = len(psutil.pids())
            
            return ResourceSnapshot(
                timestamp=time.time(),
                cpu_percent=cpu_percent,
                memory_rss_mb=memory_info.rss / 1024 / 1024,
                memory_percent=memory_percent,
                disk_usage_percent=disk_percent,
                network_bytes_sent=net_sent,
                network_bytes_recv=net_recv,
                open_files=open_files,
                threads_count=threads_count,
                process_count=process_count
            )
            
        except Exception as e:
            logger.error(f"?ㅻ깄???앹꽦 ?ㅽ뙣: {e}")
            return ResourceSnapshot(
                timestamp=time.time(),
                cpu_percent=0, memory_rss_mb=0, memory_percent=0,
                disk_usage_percent=0, network_bytes_sent=0,
                network_bytes_recv=0, open_files=0,
                threads_count=0, process_count=0
            )
    
    def _check_thresholds(self, snapshot: ResourceSnapshot):
        """?꾧퀎媛??뺤씤 諛??뚮┝"""
        current_time = time.time()
        
        # CPU 泥댄겕
        if snapshot.cpu_percent > self.thresholds.cpu_critical:
            self._send_alert("CPU_CRITICAL", f"CPU ?ъ슜???꾪뿕: {snapshot.cpu_percent:.1f}%", current_time)
        elif snapshot.cpu_percent > self.thresholds.cpu_warning:
            self._send_alert("CPU_WARNING", f"CPU ?ъ슜??寃쎄퀬: {snapshot.cpu_percent:.1f}%", current_time)
        
        # 硫붾え由?泥댄겕
        if snapshot.memory_percent > self.thresholds.memory_critical:
            self._send_alert("MEMORY_CRITICAL", f"硫붾え由??ъ슜???꾪뿕: {snapshot.memory_percent:.1f}%", current_time)
        elif snapshot.memory_percent > self.thresholds.memory_warning:
            self._send_alert("MEMORY_WARNING", f"硫붾え由??ъ슜??寃쎄퀬: {snapshot.memory_percent:.1f}%", current_time)
        
        # ?붿뒪??泥댄겕
        if snapshot.disk_usage_percent > self.thresholds.disk_critical:
            self._send_alert("DISK_CRITICAL", f"?붿뒪???ъ슜???꾪뿕: {snapshot.disk_usage_percent:.1f}%", current_time)
        elif snapshot.disk_usage_percent > self.thresholds.disk_warning:
            self._send_alert("DISK_WARNING", f"?붿뒪???ъ슜??寃쎄퀬: {snapshot.disk_usage_percent:.1f}%", current_time)
    
    def _send_alert(self, alert_type: str, message: str, current_time: float):
        """?뚮┝ ?꾩넚 (荑⑤떎???곸슜)"""
        if current_time - self.alert_cooldown[alert_type] > self.cooldown_duration:
            logger.warning(f"[{alert_type}] {message}")
            self.alert_cooldown[alert_type] = current_time
            
            # ?먮룞 理쒖쟻???ㅽ뻾 (Critical ?덈꺼?먯꽌)
            if "CRITICAL" in alert_type:
                self._auto_optimize(alert_type)
    
    def _auto_optimize(self, alert_type: str):
        """?먮룞 理쒖쟻???ㅽ뻾"""
        try:
            if "MEMORY" in alert_type:
                # 硫붾え由?理쒖쟻??
                collected = gc.collect()
                logger.info(f"?먮룞 媛鍮꾩? 而щ젆?? {collected}媛?媛앹껜 ?뺣━")
                
                # 罹먯떆 ?뺣━
                try:
                    from src.resource_optimizer import global_optimizer
                    global_optimizer.force_garbage_collection()
                except ImportError:
                    pass
            
            elif "CPU" in alert_type:
                # CPU ?ъ슜??理쒖쟻??(?꾨줈?몄뒪 ?곗꽑?쒖쐞 議곗젙)
                try:
                    self.process.nice(psutil.NORMAL_PRIORITY_CLASS if os.name == 'nt' else 10)
                except:
                    pass
                    
        except Exception as e:
            logger.error(f"?먮룞 理쒖쟻???ㅽ뙣: {e}")
    
    def _log_snapshot(self, snapshot: ResourceSnapshot):
        """?ㅻ깄??濡쒓퉭"""
        try:
            log_entry = {
                'timestamp': datetime.fromtimestamp(snapshot.timestamp).isoformat(),
                'cpu_percent': snapshot.cpu_percent,
                'memory_mb': snapshot.memory_rss_mb,
                'memory_percent': snapshot.memory_percent,
                'disk_percent': snapshot.disk_usage_percent
            }
            
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(log_entry, ensure_ascii=False) + '\n')
                
        except Exception as e:
            logger.error(f"濡쒓퉭 ?ㅽ뙣: {e}")
    
    def get_current_status(self) -> Dict[str, Any]:
        """?꾩옱 ?곹깭 諛섑솚"""
        if not self.snapshots:
            return {"error": "?ㅻ깄???곗씠???놁쓬"}
        
        latest = self.snapshots[-1]
        return {
            "timestamp": datetime.fromtimestamp(latest.timestamp).isoformat(),
            "cpu_percent": latest.cpu_percent,
            "memory_mb": latest.memory_rss_mb,
            "memory_percent": latest.memory_percent,
            "disk_percent": latest.disk_usage_percent,
            "network_sent_mb": latest.network_bytes_sent / 1024 / 1024,
            "network_recv_mb": latest.network_bytes_recv / 1024 / 1024,
            "open_files": latest.open_files,
            "threads": latest.threads_count,
            "processes": latest.process_count
        }
    
    def get_history(self, hours: int = 1) -> List[Dict[str, Any]]:
        """?덉뒪?좊━ ?곗씠??諛섑솚"""
        cutoff_time = time.time() - (hours * 3600)
        
        history = []
        for snapshot in self.snapshots:
            if snapshot.timestamp >= cutoff_time:
                history.append({
                    "timestamp": datetime.fromtimestamp(snapshot.timestamp).isoformat(),
                    "cpu_percent": snapshot.cpu_percent,
                    "memory_percent": snapshot.memory_percent,
                    "disk_percent": snapshot.disk_usage_percent
                })
        
        return history
    
    def get_performance_report(self) -> Dict[str, Any]:
        """?깅뒫 蹂닿퀬???앹꽦"""
        if len(self.snapshots) < 2:
            return {"error": "異⑸텇???곗씠???놁쓬"}
        
        snapshots_list = list(self.snapshots)
        
        # ?됯퇏, 理쒕?, 理쒖냼 怨꾩궛
        cpu_values = [s.cpu_percent for s in snapshots_list]
        memory_values = [s.memory_percent for s in snapshots_list]
        disk_values = [s.disk_usage_percent for s in snapshots_list]
        
        return {
            "monitoring_period": {
                "start": datetime.fromtimestamp(snapshots_list[0].timestamp).isoformat(),
                "end": datetime.fromtimestamp(snapshots_list[-1].timestamp).isoformat(),
                "duration_hours": (snapshots_list[-1].timestamp - snapshots_list[0].timestamp) / 3600
            },
            "cpu": {
                "current": cpu_values[-1],
                "average": sum(cpu_values) / len(cpu_values),
                "maximum": max(cpu_values),
                "minimum": min(cpu_values)
            },
            "memory": {
                "current": memory_values[-1],
                "average": sum(memory_values) / len(memory_values),
                "maximum": max(memory_values),
                "minimum": min(memory_values)
            },
            "disk": {
                "current": disk_values[-1],
                "average": sum(disk_values) / len(disk_values),
                "maximum": max(disk_values),
                "minimum": min(disk_values)
            },
            "recommendations": self._generate_recommendations(cpu_values, memory_values, disk_values)
        }
    
    def _generate_recommendations(self, cpu_values: List[float], memory_values: List[float], disk_values: List[float]) -> List[str]:
        """?깅뒫 沅뚯옣?ы빆 ?앹꽦"""
        recommendations = []
        
        avg_cpu = sum(cpu_values) / len(cpu_values)
        avg_memory = sum(memory_values) / len(memory_values)
        avg_disk = sum(disk_values) / len(disk_values)
        
        if avg_cpu > 60:
            recommendations.append("?됯퇏 CPU ?ъ슜?됱씠 ?믪뒿?덈떎. ?꾨줈?몄뒪 理쒖쟻?붾? 怨좊젮?섏꽭??")
        
        if avg_memory > 70:
            recommendations.append("?됯퇏 硫붾え由??ъ슜?됱씠 ?믪뒿?덈떎. 硫붾え由??뺣━??罹먯떆 理쒖쟻?붾? ?ㅽ뻾?섏꽭??")
        
        if avg_disk > 80:
            recommendations.append("?붿뒪???ъ슜?됱씠 ?믪뒿?덈떎. 遺덊븘?뷀븳 ?뚯씪???뺣━?섏꽭??")
        
        if max(cpu_values) - min(cpu_values) > 50:
            recommendations.append("CPU ?ъ슜??蹂?숈씠 ?쎈땲?? 濡쒕뱶 諛몃윴?깆쓣 怨좊젮?섏꽭??")
        
        if max(memory_values) - min(memory_values) > 30:
            recommendations.append("硫붾え由??ъ슜??蹂?숈씠 ?쎈땲?? 硫붾え由??꾩닔瑜??뺤씤?섏꽭??")
        
        return recommendations

class ResourceLimiter:
    """由ъ냼???ъ슜???쒗븳"""
    
    def __init__(self, max_memory_mb: int = None, max_cpu_percent: float = None):
        self.max_memory_mb = max_memory_mb
        self.max_cpu_percent = max_cpu_percent
        self.process = psutil.Process()
        
    def enforce_memory_limit(self) -> bool:
        """硫붾え由??쒗븳 媛뺤젣 ?ㅽ뻾"""
        if not self.max_memory_mb:
            return True
        
        current_memory = self.process.memory_info().rss / 1024 / 1024
        
        if current_memory > self.max_memory_mb:
            logger.warning(f"硫붾え由??쒗븳 珥덇낵: {current_memory:.1f}MB > {self.max_memory_mb}MB")
            
            # 媛뺤젣 媛鍮꾩? 而щ젆??
            collected = gc.collect()
            logger.info(f"媛뺤젣 媛鍮꾩? 而щ젆?? {collected}媛?媛앹껜 ?뺣━")
            
            # ?ы솗??
            new_memory = self.process.memory_info().rss / 1024 / 1024
            if new_memory > self.max_memory_mb:
                logger.error(f"硫붾え由??쒗븳???ъ쟾??珥덇낵: {new_memory:.1f}MB")
                return False
        
        return True
    
    def enforce_cpu_limit(self) -> bool:
        """CPU ?쒗븳 媛뺤젣 ?ㅽ뻾"""
        if not self.max_cpu_percent:
            return True
        
        current_cpu = self.process.cpu_percent()
        
        if current_cpu > self.max_cpu_percent:
            logger.warning(f"CPU ?쒗븳 珥덇낵: {current_cpu:.1f}% > {self.max_cpu_percent}%")
            
            # ?꾨줈?몄뒪 ?곗꽑?쒖쐞 ??텛湲?
            try:
                if os.name == 'nt':
                    self.process.nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
                else:
                    self.process.nice(15)  # ??? ?곗꽑?쒖쐞
                    
                time.sleep(1)  # ?좎떆 ?湲?
                
            except Exception as e:
                logger.error(f"CPU ?쒗븳 ?곸슜 ?ㅽ뙣: {e}")
                return False
        
        return True

# ?꾩뿭 由ъ냼??紐⑤땲??
global_resource_monitor = ResourceMonitor()

def start_resource_management(auto_start: bool = True):
    """由ъ냼??愿由??쒖옉"""
    if auto_start:
        global_resource_monitor.start_monitoring()
    
    logger.info("由ъ냼??愿由??쒖뒪??珥덇린???꾨즺")

def get_system_status() -> Dict[str, Any]:
    """?쒖뒪???곹깭 諛섑솚"""
    return global_resource_monitor.get_current_status()

if __name__ == "__main__":
    # ?뚯뒪???ㅽ뻾
    start_resource_management(auto_start=True)
    
    try:
        time.sleep(60)  # 1遺??湲?
        report = global_resource_monitor.get_performance_report()
        print(json.dumps(report, indent=2, ensure_ascii=False))
        
    except KeyboardInterrupt:
        global_resource_monitor.stop_monitoring()
        print("由ъ냼??紐⑤땲?곕쭅 以묒?")
