"""
?쒖뒪???덉젙??諛??덉쟾?μ튂 愿由ъ옄
System Stability and Safety Manager for PassivBot
湲덉쟾???먯떎 諛⑹?瑜??꾪븳 ?듭떖 ?덉쟾?μ튂
"""

import streamlit as st
import json
import os
import datetime
import time
import threading
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, asdict
import sqlite3
import hashlib
import shutil
import psutil
import requests
from contextlib import contextmanager
import asyncio
import websocket
import queue
import signal


# Helper: safely coerce a value to int or float for Streamlit numeric widgets
def _coerce_number(value, default=None, to_type=float):
    if value is None:
        return default
    try:
        if isinstance(value, dict) and 'value' in value:
            value = value['value']
        if isinstance(value, (int, float)):
            return to_type(value)
        if isinstance(value, str):
            v = value.replace(',', '')
            return to_type(float(v))
        return to_type(value)
    except Exception:
        return default

# 濡쒓퉭 ?ㅼ젙
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/safety_system.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

@dataclass
class SafetyThresholds:
    """?덉쟾 ?꾧퀎媛??ㅼ젙"""
    max_daily_loss_usd: float = 1000.0
    max_position_size_usd: float = 5000.0
    max_drawdown_percentage: float = 10.0
    max_concurrent_positions: int = 5
    max_order_frequency_per_minute: int = 10
    min_account_balance_usd: float = 100.0
    max_leverage: float = 3.0
    emergency_stop_loss_percentage: float = 5.0

@dataclass
class TransactionRecord:
    """嫄곕옒 湲곕줉 援ъ“"""
    timestamp: datetime.datetime
    symbol: str
    side: str  # buy/sell
    quantity: float
    price: float
    value_usd: float
    order_type: str
    status: str
    risk_score: float
    validation_passed: bool

class TransactionValidator:
    """嫄곕옒 寃利??쒖뒪??""
    
    def __init__(self, safety_thresholds: SafetyThresholds):
        self.thresholds = safety_thresholds
        self.db_path = Path("safety_data/transactions.db")
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.init_database()
        
    def init_database(self):
        """嫄곕옒 湲곕줉 ?곗씠?곕쿋?댁뒪 珥덇린??""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    symbol TEXT NOT NULL,
                    side TEXT NOT NULL,
                    quantity REAL NOT NULL,
                    price REAL NOT NULL,
                    value_usd REAL NOT NULL,
                    order_type TEXT NOT NULL,
                    status TEXT NOT NULL,
                    risk_score REAL NOT NULL,
                    validation_passed INTEGER NOT NULL,
                    checksum TEXT NOT NULL
                )
            """)
            
            conn.execute("""
                CREATE TABLE IF NOT EXISTS daily_stats (
                    date TEXT PRIMARY KEY,
                    total_loss_usd REAL NOT NULL,
                    total_profit_usd REAL NOT NULL,
                    transaction_count INTEGER NOT NULL,
                    max_position_size REAL NOT NULL,
                    violations_count INTEGER NOT NULL
                )
            """)
    
    def validate_transaction(self, transaction: TransactionRecord) -> tuple[bool, List[str]]:
        """嫄곕옒 ?좏슚??寃利?""
        violations = []
        
        try:
            # 1. ?ъ????ш린 寃利?
            if transaction.value_usd > self.thresholds.max_position_size_usd:
                violations.append(f"?ъ????ш린 珥덇낵: {transaction.value_usd:.2f} > {self.thresholds.max_position_size_usd:.2f}")
            
            # 2. ?쇱씪 ?먯떎 ?쒕룄 寃利?
            daily_loss = self.get_daily_loss()
            if transaction.side == "sell" and daily_loss > self.thresholds.max_daily_loss_usd:
                violations.append(f"?쇱씪 ?먯떎 ?쒕룄 珥덇낵: {daily_loss:.2f} > {self.thresholds.max_daily_loss_usd:.2f}")
            
            # 3. ?숈떆 ?ъ?????寃利?
            active_positions = self.get_active_positions_count()
            if active_positions >= self.thresholds.max_concurrent_positions:
                violations.append(f"理쒕? ?ъ?????珥덇낵: {active_positions} >= {self.thresholds.max_concurrent_positions}")
            
            # 4. 二쇰Ц 鍮덈룄 寃利?
            recent_orders = self.get_recent_order_count(minutes=1)
            if recent_orders >= self.thresholds.max_order_frequency_per_minute:
                violations.append(f"二쇰Ц 鍮덈룄 珥덇낵: {recent_orders} >= {self.thresholds.max_order_frequency_per_minute}")
            
            # 5. 怨꾩젙 ?붽퀬 寃利?
            current_balance = self.get_account_balance()
            if current_balance < self.thresholds.min_account_balance_usd:
                violations.append(f"理쒖냼 ?붽퀬 誘몃떖: {current_balance:.2f} < {self.thresholds.min_account_balance_usd:.2f}")
            
            validation_passed = len(violations) == 0
            
            # 嫄곕옒 湲곕줉 ???
            self.save_transaction(transaction, validation_passed)
            
            if not validation_passed:
                logger.warning(f"嫄곕옒 寃利??ㅽ뙣: {', '.join(violations)}")
            
            return validation_passed, violations
            
        except Exception as e:
            logger.error(f"嫄곕옒 寃利?以??ㅻ쪟: {e}")
            return False, [f"寃利??쒖뒪???ㅻ쪟: {e}"]
    
    def save_transaction(self, transaction: TransactionRecord, validation_passed: bool):
        """嫄곕옒 湲곕줉 ???""
        try:
            transaction_dict = asdict(transaction)
            transaction_dict['timestamp'] = transaction.timestamp.isoformat()
            transaction_dict['validation_passed'] = validation_passed
            
            # 泥댄겕???앹꽦
            checksum = hashlib.md5(
                json.dumps(transaction_dict, sort_keys=True).encode()
            ).hexdigest()
            
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("""
                    INSERT INTO transactions 
                    (timestamp, symbol, side, quantity, price, value_usd, order_type, 
                     status, risk_score, validation_passed, checksum)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    transaction_dict['timestamp'],
                    transaction.symbol,
                    transaction.side,
                    transaction.quantity,
                    transaction.price,
                    transaction.value_usd,
                    transaction.order_type,
                    transaction.status,
                    transaction.risk_score,
                    int(validation_passed),
                    checksum
                ))
                
        except Exception as e:
            logger.error(f"嫄곕옒 湲곕줉 ????ㅽ뙣: {e}")
    
    def get_daily_loss(self) -> float:
        """?ㅻ뒛 ?꾩쟻 ?먯떎 議고쉶"""
        today = datetime.date.today().isoformat()
        
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.execute("""
                    SELECT COALESCE(SUM(CASE WHEN side = 'sell' AND value_usd < 0 THEN ABS(value_usd) ELSE 0 END), 0)
                    FROM transactions 
                    WHERE DATE(timestamp) = ? AND validation_passed = 1
                """, (today,))
                
                return cursor.fetchone()[0] or 0.0
                
        except Exception as e:
            logger.error(f"?쇱씪 ?먯떎 議고쉶 ?ㅽ뙣: {e}")
            return 0.0
    
    def get_active_positions_count(self) -> int:
        """?꾩옱 ?쒖꽦 ?ъ?????議고쉶"""
        # TODO: ?ㅼ젣 嫄곕옒??API ?곕룞 ?꾩슂
        # ?꾩옱???꾩떆濡?理쒓렐 嫄곕옒 湲곕컲 異붿젙
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.execute("""
                    SELECT COUNT(DISTINCT symbol)
                    FROM transactions 
                    WHERE timestamp > datetime('now', '-1 hour') 
                    AND side = 'buy' AND validation_passed = 1
                """)
                
                return cursor.fetchone()[0] or 0
                
        except Exception as e:
            logger.error(f"?쒖꽦 ?ъ?????議고쉶 ?ㅽ뙣: {e}")
            return 0
    
    def get_recent_order_count(self, minutes: int = 1) -> int:
        """理쒓렐 二쇰Ц ??議고쉶"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.execute("""
                    SELECT COUNT(*)
                    FROM transactions 
                    WHERE timestamp > datetime('now', '-{} minutes')
                """.format(minutes))
                
                return cursor.fetchone()[0] or 0
                
        except Exception as e:
            logger.error(f"理쒓렐 二쇰Ц ??議고쉶 ?ㅽ뙣: {e}")
            return 0
    
    def get_account_balance(self) -> float:
        """怨꾩젙 ?붽퀬 議고쉶"""
        # TODO: ?ㅼ젣 嫄곕옒??API ?곕룞 ?꾩슂
        # ?꾩옱???꾩떆媛?諛섑솚
        return 10000.0  # ?꾩떆媛?

class EmergencyStopManager:
    """?묎툒 ?뺤? 愿由ъ옄"""
    
    def __init__(self):
        self.is_emergency_stop_active = False
        self.emergency_reasons: List[str] = []
        self.stop_callbacks: List[Callable] = []
        
    def register_stop_callback(self, callback: Callable):
        """?뺤? 肄쒕갚 ?깅줉"""
        self.stop_callbacks.append(callback)
    
    def trigger_emergency_stop(self, reason: str):
        """?묎툒 ?뺤? ?ㅽ뻾"""
        logger.critical(f"?묎툒 ?뺤? 諛쒕룞: {reason}")
        self.is_emergency_stop_active = True
        self.emergency_reasons.append(f"{datetime.datetime.now()}: {reason}")
        
        # 紐⑤뱺 ?깅줉??肄쒕갚 ?ㅽ뻾
        for callback in self.stop_callbacks:
            try:
                callback(reason)
            except Exception as e:
                logger.error(f"?뺤? 肄쒕갚 ?ㅽ뻾 ?ㅽ뙣: {e}")
        
        # 湲닿툒 ?뚮┝ 諛쒖넚
        self.send_emergency_notification(reason)
    
    def send_emergency_notification(self, reason: str):
        """湲닿툒 ?뚮┝ 諛쒖넚"""
        try:
            # TODO: ?ㅼ젣 ?뚮┝ ?쒖뒪???곕룞 (?대찓?? SMS, Slack ??
            notification_data = {
                "timestamp": datetime.datetime.now().isoformat(),
                "type": "EMERGENCY_STOP",
                "reason": reason,
                "system": "PassivBot"
            }
            
            # ?꾩떆濡??뚯씪?????
            emergency_file = Path("logs/emergency_notifications.json")
            emergency_file.parent.mkdir(parents=True, exist_ok=True)
            
            with open(emergency_file, "a", encoding="utf-8") as f:
                f.write(json.dumps(notification_data, ensure_ascii=False) + "\n")
                
            logger.info("湲닿툒 ?뚮┝ 湲곕줉 ?꾨즺")
            
        except Exception as e:
            logger.error(f"湲닿툒 ?뚮┝ 諛쒖넚 ?ㅽ뙣: {e}")
    
    def reset_emergency_stop(self, admin_confirmation: str):
        """?묎툒 ?뺤? ?댁젣"""
        if admin_confirmation == "CONFIRM_RESET":
            self.is_emergency_stop_active = False
            self.emergency_reasons.clear()
            logger.info("?묎툒 ?뺤?媛 ?댁젣?섏뿀?듬땲??)
            return True
        return False

class BackupManager:
    """諛깆뾽 愿由ъ옄"""
    
    def __init__(self):
        self.backup_dir = Path("safety_data/backups")
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        
    def create_safety_backup(self) -> bool:
        """?덉쟾 ?곗씠??諛깆뾽 ?앹꽦"""
        try:
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = self.backup_dir / f"safety_backup_{timestamp}"
            backup_path.mkdir(exist_ok=True)
            
            # ?ㅼ젙 ?뚯씪 諛깆뾽
            config_sources = [
                "configs/",
                "safety_data/",
                "logs/"
            ]
            
            for source in config_sources:
                source_path = Path(source)
                if source_path.exists():
                    shutil.copytree(
                        source_path, 
                        backup_path / source_path.name,
                        ignore_dangling_symlinks=True
                    )
            
            # 諛깆뾽 硫뷀??곗씠?????
            metadata = {
                "timestamp": timestamp,
                "backup_type": "safety_backup",
                "files_count": len(list(backup_path.rglob("*"))),
                "size_mb": sum(f.stat().st_size for f in backup_path.rglob("*") if f.is_file()) / 1024 / 1024
            }
            
            with open(backup_path / "metadata.json", "w", encoding="utf-8") as f:
                json.dump(metadata, f, indent=2, ensure_ascii=False)
            
            logger.info(f"?덉쟾 諛깆뾽 ?앹꽦 ?꾨즺: {backup_path}")
            return True
            
        except Exception as e:
            logger.error(f"諛깆뾽 ?앹꽦 ?ㅽ뙣: {e}")
            return False
    
    def restore_from_backup(self, backup_name: str) -> bool:
        """諛깆뾽?먯꽌 蹂듭썝"""
        try:
            backup_path = self.backup_dir / backup_name
            if not backup_path.exists():
                logger.error(f"諛깆뾽??李얠쓣 ???놁쓬: {backup_name}")
                return False
            
            # ?꾩옱 ?곗씠???꾩떆 諛깆뾽
            temp_backup = self.backup_dir / f"temp_before_restore_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}"
            self.create_safety_backup()
            
            # 蹂듭썝 ?ㅽ뻾
            for item in backup_path.iterdir():
                if item.name == "metadata.json":
                    continue
                    
                target_path = Path(item.name)
                if target_path.exists():
                    shutil.rmtree(target_path)
                
                shutil.copytree(item, target_path)
            
            logger.info(f"諛깆뾽 蹂듭썝 ?꾨즺: {backup_name}")
            return True
            
        except Exception as e:
            logger.error(f"諛깆뾽 蹂듭썝 ?ㅽ뙣: {e}")
            return False

class SystemHealthMonitor:
    """?쒖뒪??嫄닿컯 ?곹깭 紐⑤땲??""
    
    def __init__(self, emergency_manager: EmergencyStopManager):
        self.emergency_manager = emergency_manager
        self.monitoring_active = True
        self.health_checks: Dict[str, Callable] = {}
        
    def register_health_check(self, name: str, check_function: Callable):
        """嫄닿컯 ?곹깭 泥댄겕 ?⑥닔 ?깅줉"""
        self.health_checks[name] = check_function
    
    def start_monitoring(self):
        """紐⑤땲?곕쭅 ?쒖옉"""
        def monitor_loop():
            while self.monitoring_active:
                try:
                    self.perform_health_checks()
                    time.sleep(30)  # 30珥덈쭏??泥댄겕
                except Exception as e:
                    logger.error(f"嫄닿컯 ?곹깭 紐⑤땲?곕쭅 ?ㅻ쪟: {e}")
                    time.sleep(60)  # ?ㅻ쪟 ??1遺??湲?
        
        monitor_thread = threading.Thread(target=monitor_loop, daemon=True)
        monitor_thread.start()
        logger.info("?쒖뒪??嫄닿컯 ?곹깭 紐⑤땲?곕쭅 ?쒖옉")
    
    def perform_health_checks(self):
        """嫄닿컯 ?곹깭 泥댄겕 ?ㅽ뻾"""
        for check_name, check_function in self.health_checks.items():
            try:
                is_healthy, message = check_function()
                if not is_healthy:
                    self.emergency_manager.trigger_emergency_stop(
                        f"嫄닿컯 ?곹깭 泥댄겕 ?ㅽ뙣 - {check_name}: {message}"
                    )
            except Exception as e:
                logger.error(f"嫄닿컯 ?곹깭 泥댄겕 '{check_name}' ?ㅽ뻾 ?ㅽ뙣: {e}")

# 湲곕낯 嫄닿컯 ?곹깭 泥댄겕 ?⑥닔??
def check_system_resources() -> tuple[bool, str]:
    """?쒖뒪??由ъ냼??泥댄겕"""
    try:
        cpu_percent = psutil.cpu_percent(interval=1)
        memory_percent = psutil.virtual_memory().percent
        disk_percent = psutil.disk_usage('C:').percent
        
        if cpu_percent > 90:
            return False, f"CPU ?ъ슜瑜?怨쇰떎: {cpu_percent}%"
        
        if memory_percent > 90:
            return False, f"硫붾え由??ъ슜瑜?怨쇰떎: {memory_percent}%"
        
        if disk_percent > 95:
            return False, f"?붿뒪???ъ슜瑜?怨쇰떎: {disk_percent}%"
        
        return True, "?쒖뒪??由ъ냼???뺤긽"
        
    except Exception as e:
        return False, f"?쒖뒪??由ъ냼??泥댄겕 ?ㅽ뙣: {e}"

def check_api_connectivity() -> tuple[bool, str]:
    """API ?곌껐 ?곹깭 泥댄겕"""
    try:
        # TODO: ?ㅼ젣 嫄곕옒??API ?붾뱶?ъ씤?몃줈 蹂寃?
        response = requests.get("https://api.binance.com/api/v3/ping", timeout=10)
        if response.status_code == 200:
            return True, "API ?곌껐 ?뺤긽"
        else:
            return False, f"API ?묐떟 ?ㅻ쪟: {response.status_code}"
            
    except Exception as e:
        return False, f"API ?곌껐 ?ㅽ뙣: {e}"

def check_database_integrity() -> tuple[bool, str]:
    """?곗씠?곕쿋?댁뒪 臾닿껐??泥댄겕"""
    try:
        db_path = Path("safety_data/transactions.db")
        if not db_path.exists():
            return False, "嫄곕옒 ?곗씠?곕쿋?댁뒪 ?뚯씪 ?놁쓬"
        
        with sqlite3.connect(db_path) as conn:
            cursor = conn.execute("PRAGMA integrity_check")
            result = cursor.fetchone()[0]
            
            if result == "ok":
                return True, "?곗씠?곕쿋?댁뒪 臾닿껐???뺤긽"
            else:
                return False, f"?곗씠?곕쿋?댁뒪 臾닿껐???ㅻ쪟: {result}"
                
    except Exception as e:
        return False, f"?곗씠?곕쿋?댁뒪 泥댄겕 ?ㅽ뙣: {e}"

class SafetySystemManager:
    """?덉쟾 ?쒖뒪???듯빀 愿由ъ옄"""
    
    def __init__(self):
        self.safety_thresholds = SafetyThresholds()
        self.transaction_validator = TransactionValidator(self.safety_thresholds)
        self.emergency_manager = EmergencyStopManager()
        self.backup_manager = BackupManager()
        self.health_monitor = SystemHealthMonitor(self.emergency_manager)
        
        # 嫄닿컯 ?곹깭 泥댄겕 ?깅줉
        self.health_monitor.register_health_check("system_resources", check_system_resources)
        self.health_monitor.register_health_check("api_connectivity", check_api_connectivity)
        self.health_monitor.register_health_check("database_integrity", check_database_integrity)
        
    def initialize(self):
        """?덉쟾 ?쒖뒪??珥덇린??""
        try:
            # 嫄닿컯 ?곹깭 紐⑤땲?곕쭅 ?쒖옉
            self.health_monitor.start_monitoring()
            
            # 珥덇린 諛깆뾽 ?앹꽦
            self.backup_manager.create_safety_backup()
            
            # ?묎툒 ?뺤? 肄쒕갚 ?깅줉
            self.emergency_manager.register_stop_callback(self._on_emergency_stop)
            
            logger.info("?덉쟾 ?쒖뒪??珥덇린???꾨즺")
            return True
            
        except Exception as e:
            logger.error(f"?덉쟾 ?쒖뒪??珥덇린???ㅽ뙣: {e}")
            return False
    
    def _on_emergency_stop(self, reason: str):
        """?묎툒 ?뺤? 肄쒕갚"""
        logger.critical(f"?묎툒 ?뺤? 肄쒕갚 ?ㅽ뻾: {reason}")
        
        # ?먮룞 諛깆뾽 ?앹꽦
        self.backup_manager.create_safety_backup()
        
        # TODO: 紐⑤뱺 嫄곕옒 以묐떒 濡쒖쭅 援ы쁽
        # TODO: ?ъ????뺣━ 濡쒖쭅 援ы쁽
    
    def validate_and_execute_transaction(self, transaction: TransactionRecord) -> tuple[bool, List[str]]:
        """嫄곕옒 寃利?諛??ㅽ뻾"""
        if self.emergency_manager.is_emergency_stop_active:
            return False, ["?묎툒 ?뺤? ?곹깭 - 紐⑤뱺 嫄곕옒 以묐떒"]
        
        return self.transaction_validator.validate_transaction(transaction)
    
    def get_safety_status(self) -> Dict[str, Any]:
        """?덉쟾 ?곹깭 ?뺣낫 諛섑솚"""
        return {
            "emergency_stop_active": self.emergency_manager.is_emergency_stop_active,
            "emergency_reasons": self.emergency_manager.emergency_reasons,
            "daily_loss": self.transaction_validator.get_daily_loss(),
            "active_positions": self.transaction_validator.get_active_positions_count(),
            "recent_orders": self.transaction_validator.get_recent_order_count(),
            "thresholds": asdict(self.safety_thresholds),
            "monitoring_active": self.health_monitor.monitoring_active
        }

# Streamlit UI ?⑥닔??
def render_safety_header():
    """?덉쟾 ?쒖뒪???ㅻ뜑 ?뚮뜑留?""
    st.markdown("""
    <div style='background: linear-gradient(135deg, #ff6b6b 0%, #ee5a24 100%); 
                padding: 2rem; border-radius: 15px; margin-bottom: 2rem; 
                box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);'>
        <h1 style='color: white; margin: 0; font-size: 2.5rem; text-align: center;'>
            ?썳截??쒖뒪???덉쟾?μ튂 ?쇳꽣
        </h1>
        <p style='color: #ffe8e8; margin: 0.5rem 0 0 0; font-size: 1.2rem; text-align: center;'>
            湲덉쟾???먯떎 諛⑹?瑜??꾪븳 ?듭떖 蹂댁븞 ?쒖뒪??
        </p>
    </div>
    """, unsafe_allow_html=True)

def render_safety_dashboard(safety_manager: SafetySystemManager):
    """?덉쟾 ??쒕낫???뚮뜑留?""
    st.markdown("### ?썳截??덉쟾 ?곹깭 ??쒕낫??)
    
    status = safety_manager.get_safety_status()
    
    # ?곹깭 吏??
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        emergency_status = "?뵶 ?쒖꽦?? if status["emergency_stop_active"] else "?윟 ?뺤긽"
        st.metric("?묎툒 ?뺤?", emergency_status)
    
    with col2:
        st.metric("?쇱씪 ?먯떎", f"${status['daily_loss']:.2f}")
    
    with col3:
        st.metric("?쒖꽦 ?ъ???, status["active_positions"])
    
    with col4:
        st.metric("理쒓렐 二쇰Ц", status["recent_orders"])
    
    # ?꾧퀎媛??꾪솴
    st.markdown("#### ?뱤 ?덉쟾 ?꾧퀎媛??꾪솴")
    thresholds = status["thresholds"]
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**?먯떎 愿由?*")
        st.write(f"??理쒕? ?쇱씪 ?먯떎: ${thresholds['max_daily_loss_usd']:.2f}")
        st.write(f"??理쒕? ?ъ????ш린: ${thresholds['max_position_size_usd']:.2f}")
        st.write(f"??理쒕? ?먯떎瑜? {thresholds['max_drawdown_percentage']:.1f}%")
    
    with col2:
        st.write("**嫄곕옒 ?쒗븳**")
        st.write(f"??理쒕? ?숈떆 ?ъ??? {thresholds['max_concurrent_positions']}")
        st.write(f"??理쒕? 二쇰Ц 鍮덈룄: {thresholds['max_order_frequency_per_minute']}/遺?)
        st.write(f"??理쒖냼 怨꾩젙 ?붽퀬: ${thresholds['min_account_balance_usd']:.2f}")
    
    # ?묎툒 ?뺤? ?대젰
    if status["emergency_reasons"]:
        st.markdown("#### ?슚 ?묎툒 ?뺤? ?대젰")
        for reason in status["emergency_reasons"][-5:]:  # 理쒓렐 5媛쒕쭔 ?쒖떆
            st.error(reason)

def main():
    """硫붿씤 ?⑥닔"""
    st.set_page_config(
        page_title="?쒖뒪???덉쟾?μ튂", 
        page_icon="?썳截?,
        layout="wide"
    )
    
    render_safety_header()
    
    # ?덉쟾 ?쒖뒪??珥덇린??
    if 'safety_manager' not in st.session_state:
        st.session_state.safety_manager = SafetySystemManager()
        st.session_state.safety_manager.initialize()
    
    safety_manager = st.session_state.safety_manager
    
    # 硫붾돱 ?좏깮
    menu = st.sidebar.selectbox(
        "?덉쟾 湲곕뒫 ?좏깮",
        ["?썳截??덉쟾 ??쒕낫??, "?숋툘 ?꾧퀎媛??ㅼ젙", "?슚 ?묎툒 ?뺤?", "?뮶 諛깆뾽 愿由?, "?뵇 嫄곕옒 ?대젰", "???쒖뒪???뚯뒪??]
    )
    
    if menu == "?썳截??덉쟾 ??쒕낫??:
        render_safety_dashboard(safety_manager)
    elif menu == "?숋툘 ?꾧퀎媛??ㅼ젙":
        render_threshold_settings(safety_manager)
    elif menu == "?슚 ?묎툒 ?뺤?":
        render_emergency_stop(safety_manager)
    elif menu == "?뮶 諛깆뾽 愿由?:
        render_backup_management(safety_manager)
    elif menu == "?뵇 嫄곕옒 ?대젰":
        render_transaction_history(safety_manager)
    elif menu == "???쒖뒪???뚯뒪??:
        render_system_tests(safety_manager)

def render_threshold_settings(safety_manager: SafetySystemManager):
    """?꾧퀎媛??ㅼ젙 ?뚮뜑留?""
    st.markdown("### ?숋툘 ?덉쟾 ?꾧퀎媛??ㅼ젙")
    
    thresholds = safety_manager.safety_thresholds
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### ?먯떎 ?쒗븳 ?ㅼ젙")
        thresholds.max_daily_loss_usd = st.number_input(
            "理쒕? ?쇱씪 ?먯떎 ($)",
            min_value=100.0,
            max_value=10000.0,
            value=_coerce_number(st.session_state.get('max_daily_loss_usd', thresholds.max_daily_loss_usd), default=thresholds.max_daily_loss_usd, to_type=float),
            step=100.0
        )
        
        _md = _coerce_number(st.session_state.get('max_drawdown_percentage', thresholds.max_drawdown_percentage), default=thresholds.max_drawdown_percentage, to_type=float)
        thresholds.max_drawdown_percentage = st.slider(
            "理쒕? ?먯떎瑜?(%)",
            min_value=1.0,
            max_value=50.0,
            value=_md,
            step=1.0
        )
        
        _es = _coerce_number(st.session_state.get('emergency_stop_loss_percentage', thresholds.emergency_stop_loss_percentage), default=thresholds.emergency_stop_loss_percentage, to_type=float)
        thresholds.emergency_stop_loss_percentage = st.slider(
            "?묎툒 ?뺤? ?먯떎瑜?(%)",
            min_value=1.0,
            max_value=20.0,
            value=_es,
            step=0.5
        )
    
    with col2:
        st.markdown("#### 嫄곕옒 ?쒗븳 ?ㅼ젙")
        thresholds.max_position_size_usd = st.number_input(
            "理쒕? ?ъ????ш린 ($)",
            min_value=100.0,
            max_value=100000.0,
            value=_coerce_number(st.session_state.get('max_position_size_usd', thresholds.max_position_size_usd), default=thresholds.max_position_size_usd, to_type=float),
            step=500.0
        )
        
        _mcp = _coerce_number(st.session_state.get('max_concurrent_positions', thresholds.max_concurrent_positions), default=thresholds.max_concurrent_positions, to_type=int)
        thresholds.max_concurrent_positions = st.slider(
            "理쒕? ?숈떆 ?ъ?????,
            min_value=1,
            max_value=20,
            value=_mcp
        )
        
        _mof = _coerce_number(st.session_state.get('max_order_frequency_per_minute', thresholds.max_order_frequency_per_minute), default=thresholds.max_order_frequency_per_minute, to_type=int)
        thresholds.max_order_frequency_per_minute = st.slider(
            "理쒕? 二쇰Ц 鍮덈룄 (嫄?遺?",
            min_value=1,
            max_value=60,
            value=_mof
        )
    
    if st.button("?ㅼ젙 ???, type="primary"):
        st.success("?덉쟾 ?꾧퀎媛믪씠 ?낅뜲?댄듃?섏뿀?듬땲??")

def render_emergency_stop(safety_manager: SafetySystemManager):
    """?묎툒 ?뺤? ?뚮뜑留?""
    st.markdown("### ?슚 ?묎툒 ?뺤? ?쒖뼱")
    
    emergency_manager = safety_manager.emergency_manager
    
    if emergency_manager.is_emergency_stop_active:
        st.error("?뵶 ?묎툒 ?뺤? ?곹깭 - 紐⑤뱺 嫄곕옒媛 以묐떒?섏뿀?듬땲??)
        
        st.markdown("#### ?뺤? ?ъ쑀:")
        for reason in emergency_manager.emergency_reasons:
            st.write(f"??{reason}")
        
        st.markdown("---")
        st.warning("?좑툘 ?묎툒 ?뺤?瑜??댁젣?섍린 ?꾩뿉 臾몄젣瑜??꾩쟾???닿껐?덈뒗吏 ?뺤씤?섏꽭??")
        
        confirmation = st.text_input("?댁젣 ?뺤씤 肄붾뱶 ?낅젰 (CONFIRM_RESET):")
        
        if st.button("?묎툒 ?뺤? ?댁젣", type="primary"):
            if emergency_manager.reset_emergency_stop(confirmation):
                st.success("?묎툒 ?뺤?媛 ?댁젣?섏뿀?듬땲??")
                st.rerun()
            else:
                st.error("?섎せ???뺤씤 肄붾뱶?낅땲??")
    
    else:
        st.success("?윟 ?쒖뒪???뺤긽 ?댁쁺 以?)
        
        st.markdown("#### ?섎룞 ?묎툒 ?뺤?")
        stop_reason = st.text_input("?뺤? ?ъ쑀:")
        
        if st.button("?묎툒 ?뺤? ?ㅽ뻾", type="secondary"):
            if stop_reason:
                emergency_manager.trigger_emergency_stop(f"?섎룞 ?뺤?: {stop_reason}")
                st.error("?묎툒 ?뺤?媛 ?ㅽ뻾?섏뿀?듬땲??")
                st.rerun()
            else:
                st.error("?뺤? ?ъ쑀瑜??낅젰?섏꽭??")

def render_backup_management(safety_manager: SafetySystemManager):
    """諛깆뾽 愿由??뚮뜑留?""
    st.markdown("### ?뮶 諛깆뾽 愿由?)
    
    backup_manager = safety_manager.backup_manager
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### ??諛깆뾽 ?앹꽦")
        if st.button("利됱떆 諛깆뾽 ?앹꽦", type="primary"):
            if backup_manager.create_safety_backup():
                st.success("諛깆뾽???깃났?곸쑝濡??앹꽦?섏뿀?듬땲??")
            else:
                st.error("諛깆뾽 ?앹꽦???ㅽ뙣?덉뒿?덈떎.")
    
    with col2:
        st.markdown("#### 諛깆뾽 蹂듭썝")
        backup_dir = backup_manager.backup_dir
        if backup_dir.exists():
            backup_list = [d.name for d in backup_dir.iterdir() if d.is_dir()]
            if backup_list:
                selected_backup = st.selectbox("蹂듭썝??諛깆뾽 ?좏깮:", backup_list)
                
                if st.button("諛깆뾽 蹂듭썝", type="secondary"):
                    if st.confirm("?좏깮??諛깆뾽?쇰줈 蹂듭썝?섏떆寃좎뒿?덇퉴? ?꾩옱 ?곗씠?곕뒗 諛깆뾽?⑸땲??"):
                        if backup_manager.restore_from_backup(selected_backup):
                            st.success("諛깆뾽 蹂듭썝???꾨즺?섏뿀?듬땲??")
                        else:
                            st.error("諛깆뾽 蹂듭썝???ㅽ뙣?덉뒿?덈떎.")
            else:
                st.info("??λ맂 諛깆뾽???놁뒿?덈떎.")

def render_transaction_history(safety_manager: SafetySystemManager):
    """嫄곕옒 ?대젰 ?뚮뜑留?""
    st.markdown("### ?뵇 嫄곕옒 ?대젰 議고쉶")
    
    validator = safety_manager.transaction_validator
    
    try:
        with sqlite3.connect(validator.db_path) as conn:
            df = pd.read_sql_query("""
                SELECT timestamp, symbol, side, quantity, price, value_usd, 
                       validation_passed, risk_score
                FROM transactions 
                ORDER BY timestamp DESC 
                LIMIT 100
            """, conn)
        
        if not df.empty:
            # 寃利??듦낵 ?щ?濡??됱긽 援щ텇
            df['?곹깭'] = df['validation_passed'].map({1: '???듦낵', 0: '??嫄곕?'})
            
            st.dataframe(
                df[['timestamp', 'symbol', 'side', 'quantity', 'price', 'value_usd', '?곹깭', 'risk_score']],
                column_config={
                    'timestamp': '?쒓컙',
                    'symbol': '?щ낵',
                    'side': '諛⑺뼢',
                    'quantity': '?섎웾',
                    'price': '媛寃?,
                    'value_usd': '湲덉븸($)',
                    'risk_score': '?꾪뿕??
                }
            )
        else:
            st.info("嫄곕옒 ?대젰???놁뒿?덈떎.")
            
    except Exception as e:
        st.error(f"嫄곕옒 ?대젰 議고쉶 ?ㅽ뙣: {e}")

def render_system_tests(safety_manager: SafetySystemManager):
    """?쒖뒪???뚯뒪???뚮뜑留?""
    st.markdown("### ???쒖뒪???덉쟾???뚯뒪??)
    
    if st.button("?꾩껜 嫄닿컯 ?곹깭 泥댄겕"):
        health_monitor = safety_manager.health_monitor
        
        for check_name, check_function in health_monitor.health_checks.items():
            try:
                is_healthy, message = check_function()
                if is_healthy:
                    st.success(f"??{check_name}: {message}")
                else:
                    st.error(f"??{check_name}: {message}")
            except Exception as e:
                st.error(f"??{check_name}: ?뚯뒪???ㅽ뻾 ?ㅽ뙣 - {e}")
    
    st.markdown("#### 紐⑥쓽 嫄곕옒 寃利??뚯뒪??)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        test_symbol = st.text_input("?뚯뒪???щ낵", value="BTCUSDT")
        test_side = st.selectbox("嫄곕옒 諛⑺뼢", ["buy", "sell"])
    
    with col2:
        test_quantity = st.number_input("?섎웾", value=0.001, step=0.001)
        test_price = st.number_input("媛寃?, value=50000.0, step=100.0)
    
    with col3:
        test_value = test_quantity * test_price
        st.metric("珥?湲덉븸", f"${test_value:.2f}")
    
    if st.button("紐⑥쓽 嫄곕옒 寃利?):
        test_transaction = TransactionRecord(
            timestamp=datetime.datetime.now(),
            symbol=test_symbol,
            side=test_side,
            quantity=test_quantity,
            price=test_price,
            value_usd=test_value,
            order_type="market",
            status="pending",
            risk_score=50.0,
            validation_passed=False
        )
        
        is_valid, violations = safety_manager.validate_and_execute_transaction(test_transaction)
        
        if is_valid:
            st.success("??紐⑥쓽 嫄곕옒媛 ?덉쟾 寃利앹쓣 ?듦낵?덉뒿?덈떎!")
        else:
            st.error("??紐⑥쓽 嫄곕옒媛 ?덉쟾 寃利앹뿉 ?ㅽ뙣?덉뒿?덈떎:")
            for violation in violations:
                st.write(f"??{violation}")

class SafetyDataManager:
    def __init__(self, backup_dir="safety_data/backups", interval_hours=6, max_backups=10):
        self.backup_dir = Path(backup_dir)
        self.interval_hours = interval_hours
        self.max_backups = max_backups
        self.last_backup_time = None
        self.backup_dir.mkdir(parents=True, exist_ok=True)

    def should_create_backup(self):
        if self.last_backup_time is None:
            return True
        elapsed_time = (datetime.datetime.now() - self.last_backup_time).total_seconds() / 3600
        return elapsed_time >= self.interval_hours

    def prune_old_backups(self):
        backups = sorted(self.backup_dir.glob("safety_backup_*.json"), key=os.path.getmtime)
        while len(backups) > self.max_backups:
            oldest_backup = backups.pop(0)
            oldest_backup.unlink()

    def create_backup(self):
        if not self.should_create_backup():
            return False

        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = self.backup_dir / f"safety_backup_{timestamp}.json"
        
        # Simulate saving data
        data = {"timestamp": timestamp, "status": "backup created"}
        with open(backup_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

        self.last_backup_time = datetime.datetime.now()
        self.prune_old_backups()
        return True

class SystemStabilityManager:
    """?쒖뒪???덉젙??愿由ъ옄"""
    
    def __init__(self, memory_threshold=80, cpu_threshold=90):
        self.memory_threshold = memory_threshold  # in percentage
        self.cpu_threshold = cpu_threshold  # in percentage
        logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

    def monitor_resources(self):
        memory = psutil.virtual_memory()
        cpu = psutil.cpu_percent(interval=1)

        if memory.percent > self.memory_threshold:
            logging.warning(f"High memory usage detected: {memory.percent}%")
            self.handle_high_memory_usage()

        if cpu > self.cpu_threshold:
            logging.warning(f"High CPU usage detected: {cpu}%")
            self.handle_high_cpu_usage()

    def handle_high_memory_usage(self):
        logging.info("Taking action to reduce memory usage...")
        # Placeholder for memory cleanup logic

    def handle_high_cpu_usage(self):
        logging.info("Taking action to reduce CPU usage...")
        # Placeholder for CPU load balancing logic

# Example usage
if __name__ == "__main__":
    manager = SafetyDataManager()
    while True:
        if manager.create_backup():
            print("Backup created successfully.")
        else:
            print("Skipping backup creation.")
        time.sleep(3600)  # Check every hour

    stability_manager = SystemStabilityManager()
    while True:
        stability_manager.monitor_resources()
        time.sleep(5)  # Check every 5 seconds

