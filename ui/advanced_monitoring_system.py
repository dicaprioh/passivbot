"""
怨좉툒 ?ㅼ떆媛?紐⑤땲?곕쭅 諛??뚮┝ ?쒖뒪??
Advanced Real-time Monitoring and Alert System
"""

import streamlit as st
import json
import time
import datetime
import threading
import queue
import smtplib
import requests
from pathlib import Path
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, asdict
import logging
import sqlite3
import psutil
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ?섏씠吏 ?ㅼ젙
st.set_page_config(
    page_title="怨좉툒 紐⑤땲?곕쭅 ?쇳꽣", 
    page_icon="?뱻",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 濡쒓퉭 ?ㅼ젙
# logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class AlertRule:
    """?뚮┝ 洹쒖튃 ?뺤쓽"""
    name: str
    condition: str  # 議곌굔??(?? "cpu_usage > 80")
    severity: str  # info, warning, error, critical
    cooldown_minutes: int  # ?ъ븣由?諛⑹? ?쒓컙
    enabled: bool
    notification_channels: List[str]  # email, webhook, telegram ??
    custom_message: str = ""

@dataclass
class SystemMetrics:
    """?쒖뒪??硫뷀듃由??곗씠??""
    timestamp: datetime.datetime
    cpu_percent: float
    memory_percent: float
    disk_percent: float
    network_io: Dict[str, int]
    process_count: int
    active_connections: int
    api_response_time: float
    trading_volume_24h: float
    account_balance: float
    active_positions: int
    pnl_today: float

@dataclass
class AlertEvent:
    """?뚮┝ ?대깽??""
    timestamp: datetime.datetime
    rule_name: str
    severity: str
    message: str
    metrics: Dict[str, Any]
    acknowledged: bool = False
    resolved: bool = False

class NotificationManager:
    """?뚮┝ 愿由ъ옄"""
    
    def __init__(self):
        self.channels: Dict[str, Callable] = {}
        self.alert_history: List[AlertEvent] = []
        self.last_alert_times: Dict[str, datetime.datetime] = {}
        
    def register_channel(self, name: str, handler: Callable):
        """?뚮┝ 梨꾨꼸 ?깅줉"""
        self.channels[name] = handler
        logger.info(f"?뚮┝ 梨꾨꼸 ?깅줉: {name}")
    
    def send_alert(self, event: AlertEvent, channels: List[str]):
        """?뚮┝ 諛쒖넚"""
        try:
            # 荑⑤떎???뺤씤
            if self._is_in_cooldown(event.rule_name):
                return False
            
            # 媛?梨꾨꼸濡??뚮┝ 諛쒖넚
            for channel in channels:
                if channel in self.channels:
                    try:
                        self.channels[channel](event)
                        logger.info(f"?뚮┝ 諛쒖넚 ?꾨즺: {channel} - {event.message}")
                    except Exception as e:
                        logger.error(f"?뚮┝ 諛쒖넚 ?ㅽ뙣 ({channel}): {e}")
            
            # ?뚮┝ ?대젰??異붽?
            self.alert_history.append(event)
            self.last_alert_times[event.rule_name] = event.timestamp
            
            # ?대젰 ?쒗븳 (理쒓렐 1000媛쒕쭔 ?좎?)
            if len(self.alert_history) > 1000:
                self.alert_history = self.alert_history[-1000:]
            
            return True
            
        except Exception as e:
            logger.error(f"?뚮┝ 諛쒖넚 以??ㅻ쪟: {e}")
            return False
    
    def _is_in_cooldown(self, rule_name: str, cooldown_minutes: int = 15) -> bool:
        """荑⑤떎???뺤씤"""
        if rule_name not in self.last_alert_times:
            return False
        
        last_time = self.last_alert_times[rule_name]
        cooldown_time = datetime.datetime.now() - datetime.timedelta(minutes=cooldown_minutes)
        
        return last_time > cooldown_time

class AlertEngine:
    """?뚮┝ ?붿쭊"""
    
    def __init__(self, notification_manager: NotificationManager):
        self.notification_manager = notification_manager
        self.rules: List[AlertRule] = []
        self.metrics_history: List[SystemMetrics] = []
        self.running = False
        
    def add_rule(self, rule: AlertRule):
        """?뚮┝ 洹쒖튃 異붽?"""
        self.rules.append(rule)
        logger.info(f"?뚮┝ 洹쒖튃 異붽?: {rule.name}")
    
    def remove_rule(self, rule_name: str):
        """?뚮┝ 洹쒖튃 ?쒓굅"""
        self.rules = [r for r in self.rules if r.name != rule_name]
        logger.info(f"?뚮┝ 洹쒖튃 ?쒓굅: {rule_name}")
    
    def process_metrics(self, metrics: SystemMetrics):
        """硫뷀듃由?泥섎━ 諛??뚮┝ 洹쒖튃 ?됯?"""
        self.metrics_history.append(metrics)
        
        # 硫뷀듃由??대젰 ?쒗븳 (理쒓렐 1440媛?= 24?쒓컙, 1遺?媛꾧꺽)
        if len(self.metrics_history) > 1440:
            self.metrics_history = self.metrics_history[-1440:]
        
        # 媛?洹쒖튃 ?됯?
        for rule in self.rules:
            if not rule.enabled:
                continue
            
            try:
                if self._evaluate_condition(rule, metrics):
                    self._trigger_alert(rule, metrics)
            except Exception as e:
                logger.error(f"洹쒖튃 ?됯? 以??ㅻ쪟 ({rule.name}): {e}")
    
    def _evaluate_condition(self, rule: AlertRule, metrics: SystemMetrics) -> bool:
        """議곌굔 ?됯?"""
        try:
            # 硫뷀듃由?쓣 蹂?섎줈 ?ъ슜?????덈룄濡??ㅼ젙
            context = {
                'cpu_usage': metrics.cpu_percent,
                'memory_usage': metrics.memory_percent,
                'disk_usage': metrics.disk_percent,
                'process_count': metrics.process_count,
                'api_response_time': metrics.api_response_time,
                'trading_volume_24h': metrics.trading_volume_24h,
                'account_balance': metrics.account_balance,
                'active_positions': metrics.active_positions,
                'pnl_today': metrics.pnl_today,
                'network_in': metrics.network_io.get('bytes_recv', 0),
                'network_out': metrics.network_io.get('bytes_sent', 0)
            }
            
            # 異붽? 怨꾩궛??硫뷀듃由?
            if len(self.metrics_history) >= 2:
                prev_metrics = self.metrics_history[-2]
                context['cpu_trend'] = metrics.cpu_percent - prev_metrics.cpu_percent
                context['memory_trend'] = metrics.memory_percent - prev_metrics.memory_percent
            
            # ?됯퇏媛?怨꾩궛 (理쒓렐 10遺?
            recent_metrics = self.metrics_history[-10:] if len(self.metrics_history) >= 10 else self.metrics_history
            if recent_metrics:
                context['cpu_avg_10m'] = np.mean([m.cpu_percent for m in recent_metrics])
                context['memory_avg_10m'] = np.mean([m.memory_percent for m in recent_metrics])
            
            # 議곌굔 ?됯?
            return eval(rule.condition, {"__builtins__": {}}, context)
            
        except Exception as e:
            logger.error(f"議곌굔 ?됯? ?ㅻ쪟 ({rule.name}): {e}")
            return False
    
    def _trigger_alert(self, rule: AlertRule, metrics: SystemMetrics):
        """?뚮┝ 諛쒕룞"""
        message = rule.custom_message if rule.custom_message else f"{rule.name} 議곌굔 諛쒖깮"
        
        event = AlertEvent(
            timestamp=metrics.timestamp,
            rule_name=rule.name,
            severity=rule.severity,
            message=message,
            metrics=asdict(metrics)
        )
        
        self.notification_manager.send_alert(event, rule.notification_channels)

class SystemMetricsCollector:
    """?쒖뒪??硫뷀듃由??섏쭛湲?""
    
    def __init__(self):
        self.api_endpoints = {
            'health': 'http://localhost:8003/health',
            'status': 'http://localhost:8003/status',
            'balance': 'http://localhost:8003/balance'
        }
    
    def collect_metrics(self) -> SystemMetrics:
        """?꾩옱 ?쒖뒪??硫뷀듃由??섏쭛"""
        try:
            # ?쒖뒪??由ъ냼??
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            network = psutil.net_io_counters()
            
            # ?꾨줈?몄뒪 ?뺣낫
            process_count = len(psutil.pids())
            
            # ?ㅽ듃?뚰겕 ?곌껐
            active_connections = len(psutil.net_connections())
            
            # API ?묐떟 ?쒓컙 痢≪젙
            api_response_time = self._measure_api_response_time()
            
            # 嫄곕옒 愿??硫뷀듃由?(?꾩떆媛?- ?ㅼ젣 API ?곕룞 ?꾩슂)
            trading_volume_24h = self._get_trading_volume()
            account_balance = self._get_account_balance()
            active_positions = self._get_active_positions()
            pnl_today = self._get_pnl_today()
            
            return SystemMetrics(
                timestamp=datetime.datetime.now(),
                cpu_percent=cpu_percent,
                memory_percent=memory.percent,
                disk_percent=disk.percent,
                network_io={
                    'bytes_sent': network.bytes_sent,
                    'bytes_recv': network.bytes_recv
                },
                process_count=process_count,
                active_connections=active_connections,
                api_response_time=api_response_time,
                trading_volume_24h=trading_volume_24h,
                account_balance=account_balance,
                active_positions=active_positions,
                pnl_today=pnl_today
            )
            
        except Exception as e:
            logger.error(f"硫뷀듃由??섏쭛 ?ㅽ뙣: {e}")
            # 湲곕낯媛믪쑝濡?硫뷀듃由??앹꽦
            return SystemMetrics(
                timestamp=datetime.datetime.now(),
                cpu_percent=0.0,
                memory_percent=0.0,
                disk_percent=0.0,
                network_io={'bytes_sent': 0, 'bytes_recv': 0},
                process_count=0,
                active_connections=0,
                api_response_time=0.0,
                trading_volume_24h=0.0,
                account_balance=0.0,
                active_positions=0,
                pnl_today=0.0
            )
    
    def _measure_api_response_time(self) -> float:
        """API ?묐떟 ?쒓컙 痢≪젙"""
        try:
            start_time = time.time()
            response = requests.get(self.api_endpoints['health'], timeout=5)
            end_time = time.time()
            
            if response.status_code == 200:
                return (end_time - start_time) * 1000  # ms ?⑥쐞
            else:
                return -1  # ?ㅻ쪟 ?쒖떆
                
        except Exception:
            return -1
    
    def _get_trading_volume(self) -> float:
        """24?쒓컙 嫄곕옒??議고쉶"""
        # TODO: ?ㅼ젣 API ?곕룞
        return 50000.0  # ?꾩떆媛?
    
    def _get_account_balance(self) -> float:
        """怨꾩젙 ?붽퀬 議고쉶"""
        # TODO: ?ㅼ젣 API ?곕룞
        return 10000.0  # ?꾩떆媛?
    
    def _get_active_positions(self) -> int:
        """?쒖꽦 ?ъ?????議고쉶"""
        # TODO: ?ㅼ젣 API ?곕룞
        return 3  # ?꾩떆媛?
    
    def _get_pnl_today(self) -> float:
        """?ㅻ뒛 ?먯씡 議고쉶"""
        # TODO: ?ㅼ젣 API ?곕룞
        return 150.75  # ?꾩떆媛?

class AdvancedMonitoringSystem:
    """怨좉툒 紐⑤땲?곕쭅 ?쒖뒪??""
    
    def __init__(self):
        self.notification_manager = NotificationManager()
        self.alert_engine = AlertEngine(self.notification_manager)
        self.metrics_collector = SystemMetricsCollector()
        self.db_path = Path("monitoring_data/metrics.db")
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
        # ?뚮┝ 梨꾨꼸 ?깅줉
        self._register_notification_channels()
        
        # 湲곕낯 ?뚮┝ 洹쒖튃 異붽?
        self._add_default_alert_rules()
        
        # ?곗씠?곕쿋?댁뒪 珥덇린??
        self._init_database()
        
        self.monitoring_thread = None
        self.is_monitoring = False
    
    def _register_notification_channels(self):
        """?뚮┝ 梨꾨꼸 ?깅줉"""
        self.notification_manager.register_channel("console", self._console_notification)
        self.notification_manager.register_channel("file", self._file_notification)
        # self.notification_manager.register_channel("email", self._email_notification)
        # self.notification_manager.register_channel("webhook", self._webhook_notification)
    
    def _console_notification(self, event: AlertEvent):
        """肄섏넄 ?뚮┝"""
        logger.warning(f"[{event.severity.upper()}] {event.rule_name}: {event.message}")
    
    def _file_notification(self, event: AlertEvent):
        """?뚯씪 ?뚮┝"""
        log_file = Path("logs/alerts.log")
        log_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(log_file, "a", encoding="utf-8") as f:
            f.write(f"{event.timestamp.isoformat()} [{event.severity.upper()}] {event.rule_name}: {event.message}\n")
    
    def _add_default_alert_rules(self):
        """湲곕낯 ?뚮┝ 洹쒖튃 異붽?"""
        default_rules = [
            AlertRule(
                name="?믪? CPU ?ъ슜瑜?,
                condition="cpu_usage > 80",
                severity="warning",
                cooldown_minutes=15,
                enabled=True,
                notification_channels=["console", "file"],
                custom_message="CPU ?ъ슜瑜좎씠 80%瑜?珥덇낵?덉뒿?덈떎"
            ),
            AlertRule(
                name="?믪? 硫붾え由??ъ슜瑜?,
                condition="memory_usage > 85",
                severity="warning",
                cooldown_minutes=15,
                enabled=True,
                notification_channels=["console", "file"],
                custom_message="硫붾え由??ъ슜瑜좎씠 85%瑜?珥덇낵?덉뒿?덈떎"
            ),
            AlertRule(
                name="?붿뒪???⑸웾 遺議?,
                condition="disk_usage > 90",
                severity="error",
                cooldown_minutes=30,
                enabled=True,
                notification_channels=["console", "file"],
                custom_message="?붿뒪???ъ슜瑜좎씠 90%瑜?珥덇낵?덉뒿?덈떎"
            ),
            AlertRule(
                name="API ?묐떟 吏??,
                condition="api_response_time > 5000",
                severity="warning",
                cooldown_minutes=10,
                enabled=True,
                notification_channels=["console", "file"],
                custom_message="API ?묐떟 ?쒓컙??5珥덈? 珥덇낵?덉뒿?덈떎"
            ),
            AlertRule(
                name="?쇱씪 ?먯떎 寃쎄퀬",
                condition="pnl_today < -500",
                severity="error",
                cooldown_minutes=60,
                enabled=True,
                notification_channels=["console", "file"],
                custom_message="?쇱씪 ?먯떎??$500瑜?珥덇낵?덉뒿?덈떎"
            ),
            AlertRule(
                name="怨꾩젙 ?붽퀬 遺議?,
                condition="account_balance < 1000",
                severity="critical",
                cooldown_minutes=30,
                enabled=True,
                notification_channels=["console", "file"],
                custom_message="怨꾩젙 ?붽퀬媛 $1000 誘몃쭔?낅땲??
            )
        ]
        
        for rule in default_rules:
            self.alert_engine.add_rule(rule)
    
    def _init_database(self):
        """?곗씠?곕쿋?댁뒪 珥덇린??""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS metrics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    cpu_percent REAL,
                    memory_percent REAL,
                    disk_percent REAL,
                    process_count INTEGER,
                    api_response_time REAL,
                    trading_volume_24h REAL,
                    account_balance REAL,
                    active_positions INTEGER,
                    pnl_today REAL
                )
            """)
            
            conn.execute("""
                CREATE TABLE IF NOT EXISTS alerts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    rule_name TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    message TEXT NOT NULL,
                    acknowledged INTEGER DEFAULT 0,
                    resolved INTEGER DEFAULT 0
                )
            """)
    
    def start_monitoring(self):
        """紐⑤땲?곕쭅 ?쒖옉"""
        if self.is_monitoring:
            return False
        
        self.is_monitoring = True
        self.monitoring_thread = threading.Thread(target=self._monitoring_loop, daemon=True)
        self.monitoring_thread.start()
        logger.info("怨좉툒 紐⑤땲?곕쭅 ?쒖뒪???쒖옉")
        return True
    
    def stop_monitoring(self):
        """紐⑤땲?곕쭅 以묒?"""
        self.is_monitoring = False
        if self.monitoring_thread:
            self.monitoring_thread.join(timeout=5)
        logger.info("怨좉툒 紐⑤땲?곕쭅 ?쒖뒪??以묒?")
    
    def _monitoring_loop(self):
        """紐⑤땲?곕쭅 猷⑦봽"""
        while self.is_monitoring:
            try:
                # 硫뷀듃由??섏쭛
                metrics = self.metrics_collector.collect_metrics()
                
                # ?뚮┝ ?붿쭊???꾨떖
                self.alert_engine.process_metrics(metrics)
                
                # ?곗씠?곕쿋?댁뒪?????
                self._save_metrics(metrics)
                
                # 1遺??湲?
                time.sleep(60)
                
            except Exception as e:
                logger.error(f"紐⑤땲?곕쭅 猷⑦봽 ?ㅻ쪟: {e}")
                time.sleep(30)  # ?ㅻ쪟 ??30珥??湲?
    
    def _save_metrics(self, metrics: SystemMetrics):
        """硫뷀듃由??곗씠?곕쿋?댁뒪 ???""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("""
                    INSERT INTO metrics 
                    (timestamp, cpu_percent, memory_percent, disk_percent, 
                     process_count, api_response_time, trading_volume_24h, 
                     account_balance, active_positions, pnl_today)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    metrics.timestamp.isoformat(),
                    metrics.cpu_percent,
                    metrics.memory_percent,
                    metrics.disk_percent,
                    metrics.process_count,
                    metrics.api_response_time,
                    metrics.trading_volume_24h,
                    metrics.account_balance,
                    metrics.active_positions,
                    metrics.pnl_today
                ))
                
        except Exception as e:
            logger.error(f"硫뷀듃由?????ㅽ뙣: {e}")
    
    def get_recent_metrics(self, hours: int = 24) -> List[SystemMetrics]:
        """理쒓렐 硫뷀듃由?議고쉶"""
        try:
            since_time = datetime.datetime.now() - datetime.timedelta(hours=hours)
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.execute("""
                    SELECT * FROM metrics 
                    WHERE timestamp > ? 
                    ORDER BY timestamp DESC
                """, (since_time.isoformat(),))
                
                metrics_list = []
                for row in cursor.fetchall():
                    metrics = SystemMetrics(
                        timestamp=datetime.datetime.fromisoformat(row[1]),
                        cpu_percent=row[2],
                        memory_percent=row[3],
                        disk_percent=row[4],
                        network_io={},
                        process_count=row[5],
                        active_connections=0,
                        api_response_time=row[6],
                        trading_volume_24h=row[7],
                        account_balance=row[8],
                        active_positions=row[9],
                        pnl_today=row[10]
                    )
                    metrics_list.append(metrics)
                
                return metrics_list
                
        except Exception as e:
            logger.error(f"硫뷀듃由?議고쉶 ?ㅽ뙣: {e}")
            return []
    
    def get_alert_history(self, limit: int = 100) -> List[AlertEvent]:
        """?뚮┝ ?대젰 議고쉶"""
        return self.notification_manager.alert_history[-limit:]

# Streamlit UI ?⑥닔??
def render_monitoring_header():
    """紐⑤땲?곕쭅 ?ㅻ뜑 ?뚮뜑留?""
    st.markdown("""
    <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                padding: 2rem; border-radius: 15px; margin-bottom: 2rem; 
                box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);'>
        <h1 style='color: white; margin: 0; font-size: 2.5rem; text-align: center;'>
            ?뱻 怨좉툒 紐⑤땲?곕쭅 ?쇳꽣
        </h1>
        <p style='color: #e0e7ff; margin: 0.5rem 0 0 0; font-size: 1.2rem; text-align: center;'>
            ?ㅼ떆媛??쒖뒪??媛먯떆 諛?吏?ν삎 ?뚮┝ ?쒖뒪??
        </p>
    </div>
    """, unsafe_allow_html=True)

def render_monitoring_dashboard(monitoring_system: AdvancedMonitoringSystem):
    """紐⑤땲?곕쭅 ??쒕낫???뚮뜑留?""
    st.markdown("### ?뱤 ?ㅼ떆媛??쒖뒪???곹깭")
    
    # ?꾩옱 硫뷀듃由??섏쭛
    current_metrics = monitoring_system.metrics_collector.collect_metrics()
    
    # ?곹깭 移대뱶??
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        cpu_color = "red" if current_metrics.cpu_percent > 80 else "orange" if current_metrics.cpu_percent > 60 else "green"
        st.markdown(f"""
        <div style='background: white; padding: 1rem; border-radius: 8px; border-left: 4px solid {cpu_color}; box-shadow: 0 2px 4px rgba(0,0,0,0.1);'>
            <h4 style='margin: 0; color: #1e293b;'>CPU ?ъ슜瑜?/h4>
            <h2 style='margin: 0.5rem 0 0 0; color: {cpu_color};'>{current_metrics.cpu_percent:.1f}%</h2>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        mem_color = "red" if current_metrics.memory_percent > 85 else "orange" if current_metrics.memory_percent > 70 else "green"
        st.markdown(f"""
        <div style='background: white; padding: 1rem; border-radius: 8px; border-left: 4px solid {mem_color}; box-shadow: 0 2px 4px rgba(0,0,0,0.1);'>
            <h4 style='margin: 0; color: #1e293b;'>硫붾え由??ъ슜瑜?/h4>
            <h2 style='margin: 0.5rem 0 0 0; color: {mem_color};'>{current_metrics.memory_percent:.1f}%</h2>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        api_color = "red" if current_metrics.api_response_time > 5000 else "orange" if current_metrics.api_response_time > 2000 else "green"
        api_time = f"{current_metrics.api_response_time:.0f}ms" if current_metrics.api_response_time > 0 else "?ㅽ봽?쇱씤"
        st.markdown(f"""
        <div style='background: white; padding: 1rem; border-radius: 8px; border-left: 4px solid {api_color}; box-shadow: 0 2px 4px rgba(0,0,0,0.1);'>
            <h4 style='margin: 0; color: #1e293b;'>API ?묐떟?쒓컙</h4>
            <h2 style='margin: 0.5rem 0 0 0; color: {api_color};'>{api_time}</h2>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        balance_color = "red" if current_metrics.account_balance < 1000 else "orange" if current_metrics.account_balance < 5000 else "green"
        st.markdown(f"""
        <div style='background: white; padding: 1rem; border-radius: 8px; border-left: 4px solid {balance_color}; box-shadow: 0 2px 4px rgba(0,0,0,0.1);'>
            <h4 style='margin: 0; color: #1e293b;'>怨꾩젙 ?붽퀬</h4>
            <h2 style='margin: 0.5rem 0 0 0; color: {balance_color};'>${current_metrics.account_balance:.2f}</h2>
        </div>
        """, unsafe_allow_html=True)
    
    # ?ㅼ떆媛?李⑦듃
    st.markdown("### ?뱢 ?ㅼ떆媛??깅뒫 李⑦듃")
    
    # 理쒓렐 24?쒓컙 ?곗씠??議고쉶
    recent_metrics = monitoring_system.get_recent_metrics(24)
    
    if recent_metrics:
        # ?곗씠??以鍮?
        timestamps = [m.timestamp for m in recent_metrics]
        cpu_data = [m.cpu_percent for m in recent_metrics]
        memory_data = [m.memory_percent for m in recent_metrics]
        api_response_data = [m.api_response_time if m.api_response_time > 0 else None for m in recent_metrics]
        
        # ?쒕툕?뚮’ ?앹꽦
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('CPU ?ъ슜瑜?, '硫붾え由??ъ슜瑜?, 'API ?묐떟?쒓컙', '怨꾩젙 ?붽퀬'),
            specs=[[{"secondary_y": False}, {"secondary_y": False}],
                   [{"secondary_y": False}, {"secondary_y": False}]]
        )
        
        # CPU 李⑦듃
        fig.add_trace(
            go.Scatter(x=timestamps, y=cpu_data, name='CPU %', line=dict(color='#3b82f6')),
            row=1, col=1
        )
        
        # 硫붾え由?李⑦듃
        fig.add_trace(
            go.Scatter(x=timestamps, y=memory_data, name='Memory %', line=dict(color='#ef4444')),
            row=1, col=2
        )
        
        # API ?묐떟?쒓컙 李⑦듃
        fig.add_trace(
            go.Scatter(x=timestamps, y=api_response_data, name='API Response (ms)', line=dict(color='#10b981')),
            row=2, col=1
        )
        
        # 怨꾩젙 ?붽퀬 李⑦듃
        balance_data = [m.account_balance for m in recent_metrics]
        fig.add_trace(
            go.Scatter(x=timestamps, y=balance_data, name='Balance ($)', line=dict(color='#f59e0b')),
            row=2, col=2
        )
        
        fig.update_layout(height=600, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    else:
        st.info("李⑦듃 ?곗씠?곌? ?놁뒿?덈떎. 紐⑤땲?곕쭅???쒖옉?섎㈃ ?곗씠?곌? ?섏쭛?⑸땲??")

def render_alert_management(monitoring_system: AdvancedMonitoringSystem):
    """?뚮┝ 愿由??뚮뜑留?""
    st.markdown("### ?슚 ?뚮┝ 洹쒖튃 愿由?)
    
    alert_engine = monitoring_system.alert_engine
    
    # 湲곗〈 洹쒖튃 紐⑸줉
    st.markdown("#### ?꾩옱 ?뚮┝ 洹쒖튃")
    
    for i, rule in enumerate(alert_engine.rules):
        col1, col2, col3, col4, col5 = st.columns([3, 2, 1, 1, 1])
        
        with col1:
            status_icon = "?윟" if rule.enabled else "?뵶"
            st.write(f"{status_icon} **{rule.name}**")
            st.caption(f"議곌굔: {rule.condition}")
        
        with col2:
            severity_colors = {
                "info": "?뵷",
                "warning": "?윞", 
                "error": "?윝",
                "critical": "?뵶"
            }
            st.write(f"{severity_colors.get(rule.severity, '??)} {rule.severity.upper()}")
        
        with col3:
            if st.button("?몄쭛", key=f"edit_rule_{i}"):
                st.session_state[f"editing_rule_{i}"] = True
        
        with col4:
            new_enabled = st.checkbox("?쒖꽦??, value=rule.enabled, key=f"enable_rule_{i}")
            if new_enabled != rule.enabled:
                rule.enabled = new_enabled
                st.rerun()
        
        with col5:
            if st.button("??젣", key=f"delete_rule_{i}"):
                alert_engine.remove_rule(rule.name)
                st.rerun()
        
        # ?몄쭛 紐⑤뱶
        if st.session_state.get(f"editing_rule_{i}", False):
            with st.expander(f"'{rule.name}' 洹쒖튃 ?몄쭛", expanded=True):
                new_name = st.text_input("洹쒖튃 ?대쫫", value=rule.name, key=f"name_{i}")
                new_condition = st.text_input("議곌굔", value=rule.condition, key=f"condition_{i}")
                new_severity = st.selectbox("?ш컖??, ["info", "warning", "error", "critical"], 
                                          index=["info", "warning", "error", "critical"].index(rule.severity), key=f"severity_{i}")
                _new_cd = st.session_state.get(f'cooldown_{i}', rule.cooldown_minutes)
                _new_cd = _coerce_number(_new_cd, default=rule.cooldown_minutes, to_type=int)
                new_cooldown = st.number_input("荑⑤떎??(遺?", value=_new_cd, min_value=1, key=f"cooldown_{i}")
                new_message = st.text_area("?ъ슜??硫붿떆吏", value=rule.custom_message, key=f"message_{i}")
                
                col_save, col_cancel = st.columns(2)
                with col_save:
                    if st.button("???, key=f"save_{i}"):
                        rule.name = new_name
                        rule.condition = new_condition
                        rule.severity = new_severity
                        rule.cooldown_minutes = new_cooldown
                        rule.custom_message = new_message
                        st.session_state[f"editing_rule_{i}"] = False
                        st.success("洹쒖튃???낅뜲?댄듃?섏뿀?듬땲??")
                        st.rerun()
                
                with col_cancel:
                    if st.button("痍⑥냼", key=f"cancel_{i}"):
                        st.session_state[f"editing_rule_{i}"] = False
                        st.rerun()
        
        st.markdown("---")
    
    # ??洹쒖튃 異붽?
    st.markdown("#### ???뚮┝ 洹쒖튃 異붽?")
    
    with st.expander("??洹쒖튃 ?앹꽦"):
        new_rule_name = st.text_input("洹쒖튃 ?대쫫")
        new_rule_condition = st.text_input("議곌굔 (?? cpu_usage > 80)")
        new_rule_severity = st.selectbox("?ш컖??, ["info", "warning", "error", "critical"])
        _new_rule_cd = st.session_state.get('new_rule_cooldown', 15)
        _new_rule_cd = _coerce_number(_new_rule_cd, default=15, to_type=int)
        new_rule_cooldown = st.number_input("荑⑤떎??(遺?", value=_new_rule_cd, min_value=1)
        new_rule_message = st.text_area("?ъ슜??硫붿떆吏")
        
        st.markdown("**?ъ슜 媛?ν븳 蹂??**")
        st.code("""
cpu_usage, memory_usage, disk_usage, process_count, 
api_response_time, trading_volume_24h, account_balance, 
active_positions, pnl_today, network_in, network_out,
cpu_trend, memory_trend, cpu_avg_10m, memory_avg_10m
        """)
        
        if st.button("洹쒖튃 異붽?"):
            if new_rule_name and new_rule_condition:
                new_rule = AlertRule(
                    name=new_rule_name,
                    condition=new_rule_condition,
                    severity=new_rule_severity,
                    cooldown_minutes=new_rule_cooldown,
                    enabled=True,
                    notification_channels=["console", "file"],
                    custom_message=new_rule_message
                )
                alert_engine.add_rule(new_rule)
                st.success("??洹쒖튃??異붽??섏뿀?듬땲??")
                st.rerun()
            else:
                st.error("洹쒖튃 ?대쫫怨?議곌굔???낅젰?섏꽭??")

def render_alert_history(monitoring_system: AdvancedMonitoringSystem):
    """?뚮┝ ?대젰 ?뚮뜑留?""
    st.markdown("### ?뱥 ?뚮┝ ?대젰")
    
    alert_history = monitoring_system.get_alert_history(50)
    
    if alert_history:
        # ?ш컖?꾨퀎 ?꾪꽣
        severity_filter = st.multiselect(
            "?ш컖???꾪꽣",
            ["info", "warning", "error", "critical"],
            default=["warning", "error", "critical"]
        )
        
        filtered_alerts = [alert for alert in alert_history if alert.severity in severity_filter]
        
        # ?뚮┝ 移대뱶 ?쒖떆
        for alert in filtered_alerts[-20:]:  # 理쒓렐 20媛쒕쭔 ?쒖떆
            severity_colors = {
                "info": "#3b82f6",
                "warning": "#f59e0b",
                "error": "#ef4444",
                "critical": "#dc2626"
            }
            
            severity_icons = {
                "info": "?뱄툘",
                "warning": "?좑툘",
                "error": "??,
                "critical": "?슚"
            }
            
            color = severity_colors.get(alert.severity, "#6b7280")
            icon = severity_icons.get(alert.severity, "?뱼")
            
            st.markdown(f"""
            <div style='background: white; padding: 1rem; border-radius: 8px; 
                        border-left: 4px solid {color}; margin-bottom: 0.5rem;
                        box-shadow: 0 2px 4px rgba(0,0,0,0.1);'>
                <div style='display: flex; justify-content: space-between; align-items: center;'>
                    <h4 style='margin: 0; color: #1e293b;'>{icon} {alert.rule_name}</h4>
                    <span style='color: #6b7280; font-size: 0.9rem;'>{alert.timestamp.strftime('%Y-%m-%d %H:%M:%S')}</span>
                </div>
                <p style='margin: 0.5rem 0 0 0; color: #4b5563;'>{alert.message}</p>
            </div>
            """, unsafe_allow_html=True)
    
    else:
        st.info("?뚮┝ ?대젰???놁뒿?덈떎.")

def main():
    """硫붿씤 ?⑥닔"""
    render_monitoring_header()
    
    # 紐⑤땲?곕쭅 ?쒖뒪??珥덇린??
    if 'monitoring_system' not in st.session_state:
        st.session_state.monitoring_system = AdvancedMonitoringSystem()
    
    monitoring_system = st.session_state.monitoring_system
    
    # ?ъ씠?쒕컮 ?쒖뼱
    with st.sidebar:
        st.markdown("### ?럾截?紐⑤땲?곕쭅 ?쒖뼱")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("?띰툘 ?쒖옉", use_container_width=True):
                if monitoring_system.start_monitoring():
                    st.success("紐⑤땲?곕쭅 ?쒖옉!")
                else:
                    st.warning("?대? ?ㅽ뻾 以묒엯?덈떎.")
        
        with col2:
            if st.button("?몌툘 以묒?", use_container_width=True):
                monitoring_system.stop_monitoring()
                st.success("紐⑤땲?곕쭅 以묒?!")
        
        # ?곹깭 ?쒖떆
        status = "?윟 ?ㅽ뻾 以? if monitoring_system.is_monitoring else "?뵶 以묒???
        st.markdown(f"**?곹깭:** {status}")
        
        st.markdown("---")
        
        # 鍮좊Ⅸ ?≪뀡
        st.markdown("### ??鍮좊Ⅸ ?≪뀡")
        
        if st.button("?뱤 ?꾩옱 ?곹깭 ?덈줈怨좎묠"):
            st.rerun()
        
        if st.button("?㏏ ?곗씠???뺣━"):
            # TODO: ?ㅻ옒???곗씠???뺣━ 援ы쁽
            st.info("?곗씠???뺣━ 湲곕뒫 援ы쁽 ?덉젙")
    
    # 硫붿씤 ??
    tab1, tab2, tab3 = st.tabs(["?뱤 ??쒕낫??, "?슚 ?뚮┝ 愿由?, "?뱥 ?뚮┝ ?대젰"])
    
    with tab1:
        render_monitoring_dashboard(monitoring_system)
    
    with tab2:
        render_alert_management(monitoring_system)
    
    with tab3:
        render_alert_history(monitoring_system)

if __name__ == "__main__":
    main()

