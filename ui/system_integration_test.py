"""
PassivBot ?쒖뒪???듯빀 ?뚯뒪??諛?寃利?
System Integration Test and Validation
"""

import streamlit as st
import json
import os
import datetime
import time
import subprocess
import requests
import sqlite3
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
import logging
import threading
import psutil
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from dataclasses import dataclass, asdict
import hashlib

# ?섏씠吏 ?ㅼ젙
st.set_page_config(
    page_title="?쒖뒪???듯빀 ?뚯뒪??, 
    page_icon="?㎦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 濡쒓퉭 ?ㅼ젙
# logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class TestResult:
    """?뚯뒪??寃곌낵"""
    test_name: str
    status: str  # passed, failed, warning, skipped
    duration_ms: float
    details: str
    timestamp: datetime.datetime
    error_message: str = ""

@dataclass 
class SystemHealthStatus:
    """?쒖뒪??嫄닿컯 ?곹깭"""
    overall_status: str  # healthy, warning, critical
    component_statuses: Dict[str, str]
    performance_metrics: Dict[str, float]
    recommendations: List[str]
    
class SystemTestManager:
    """?쒖뒪???뚯뒪??愿由ъ옄"""
    
    def __init__(self):
        self.test_results: List[TestResult] = []
        self.service_ports = {
            'integrated_dashboard': 8600,
            'investment_config': 8523,
            'advanced_settings': 8550,
            'safety_system': 8551,
            'advanced_monitoring': 8552,
            'data_backup': 8553,
            'api_server': 8003,
            'backtest_server': 8002
        }
        
        self.test_db = Path("tests") / "test_results.db"
        self.test_db.parent.mkdir(exist_ok=True)
        self.init_test_db()
        
    def init_test_db(self):
        """?뚯뒪??寃곌낵 ?곗씠?곕쿋?댁뒪 珥덇린??""
        with sqlite3.connect(self.test_db) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS test_results (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    test_name TEXT NOT NULL,
                    status TEXT NOT NULL,
                    duration_ms REAL NOT NULL,
                    details TEXT,
                    error_message TEXT,
                    timestamp TEXT NOT NULL
                )
            """)
    
    def run_all_tests(self) -> List[TestResult]:
        """紐⑤뱺 ?뚯뒪???ㅽ뻾"""
        self.test_results.clear()
        
        # ?뚯뒪??紐⑸줉
        tests = [
            ("?쒖뒪??由ъ냼???뚯뒪??, self.test_system_resources),
            ("?쒕퉬???곌껐???뚯뒪??, self.test_service_connectivity),
            ("?곗씠?곕쿋?댁뒪 臾닿껐???뚯뒪??, self.test_database_integrity),
            ("諛깆뾽 ?쒖뒪???뚯뒪??, self.test_backup_system),
            ("?덉쟾?μ튂 ?뚯뒪??, self.test_safety_systems),
            ("API ?묐떟 ?뚯뒪??, self.test_api_responses),
            ("UI ?묎렐???뚯뒪??, self.test_ui_accessibility),
            ("?ㅼ젙 ?뚯씪 寃利?, self.test_configuration_files),
            ("濡쒓렇 ?쒖뒪???뚯뒪??, self.test_logging_system),
            ("?깅뒫 踰ㅼ튂留덊겕", self.test_performance_benchmark)
        ]
        
        for test_name, test_function in tests:
            try:
                start_time = time.time()
                result = test_function()
                duration = (time.time() - start_time) * 1000
                
                test_result = TestResult(
                    test_name=test_name,
                    status=result[0],
                    duration_ms=duration,
                    details=result[1],
                    timestamp=datetime.datetime.now(),
                    error_message=result[2] if len(result) > 2 else ""
                )
                
                self.test_results.append(test_result)
                self.save_test_result(test_result)
                
            except Exception as e:
                error_result = TestResult(
                    test_name=test_name,
                    status="failed",
                    duration_ms=0,
                    details="?뚯뒪???ㅽ뻾 以??덉쇅 諛쒖깮",
                    timestamp=datetime.datetime.now(),
                    error_message=str(e)
                )
                self.test_results.append(error_result)
                self.save_test_result(error_result)
        
        return self.test_results
    
    def test_system_resources(self) -> Tuple[str, str]:
        """?쒖뒪??由ъ냼???뚯뒪??""
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            issues = []
            
            if cpu_percent > 80:
                issues.append(f"?믪? CPU ?ъ슜瑜? {cpu_percent:.1f}%")
            
            if memory.percent > 85:
                issues.append(f"?믪? 硫붾え由??ъ슜瑜? {memory.percent:.1f}%")
            
            if disk.percent > 90:
                issues.append(f"?붿뒪???⑸웾 遺議? {disk.percent:.1f}%")
            
            if issues:
                return "warning", f"?쒖뒪??由ъ냼??寃쎄퀬: {', '.join(issues)}"
            else:
                return "passed", f"?쒖뒪??由ъ냼???뺤긽 (CPU: {cpu_percent:.1f}%, 硫붾え由? {memory.percent:.1f}%, ?붿뒪?? {disk.percent:.1f}%)"
                
        except Exception as e:
            return "failed", f"?쒖뒪??由ъ냼??泥댄겕 ?ㅽ뙣: {e}"
    
    def test_service_connectivity(self) -> Tuple[str, str]:
        """?쒕퉬???곌껐???뚯뒪??""
        try:
            service_status = {}
            failed_services = []
            
            for service_name, port in self.service_ports.items():
                try:
                    response = requests.get(f"http://localhost:{port}/", timeout=5)
                    service_status[service_name] = response.status_code == 200
                    if response.status_code != 200:
                        failed_services.append(f"{service_name}({port})")
                except:
                    service_status[service_name] = False
                    failed_services.append(f"{service_name}({port})")
            
            running_count = sum(service_status.values())
            total_count = len(service_status)
            
            if running_count == total_count:
                return "passed", f"紐⑤뱺 ?쒕퉬???뺤긽 ({running_count}/{total_count})"
            elif running_count >= total_count * 0.7:
                return "warning", f"?쇰? ?쒕퉬??鍮꾩젙??({running_count}/{total_count}): {', '.join(failed_services)}"
            else:
                return "failed", f"?ㅼ닔 ?쒕퉬??鍮꾩젙??({running_count}/{total_count}): {', '.join(failed_services)}"
                
        except Exception as e:
            return "failed", f"?쒕퉬???곌껐???뚯뒪???ㅽ뙣: {e}"
    
    def test_database_integrity(self) -> Tuple[str, str]:
        """?곗씠?곕쿋?댁뒪 臾닿껐???뚯뒪??""
        try:
            db_files = [
                "safety_data/transactions.db",
                "monitoring_data/metrics.db",
                "backups/backup_metadata.db"
            ]
            
            results = []
            
            for db_file in db_files:
                db_path = Path(db_file)
                if db_path.exists():
                    try:
                        with sqlite3.connect(db_path) as conn:
                            cursor = conn.execute("PRAGMA integrity_check")
                            result = cursor.fetchone()[0]
                            
                            if result == "ok":
                                results.append(f"{db_file}: ?뺤긽")
                            else:
                                results.append(f"{db_file}: ?ㅻ쪟 - {result}")
                    except Exception as e:
                        results.append(f"{db_file}: ?묎렐 ?ㅽ뙣 - {e}")
                else:
                    results.append(f"{db_file}: ?뚯씪 ?놁쓬")
            
            error_dbs = [r for r in results if "?ㅻ쪟" in r or "?ㅽ뙣" in r]
            
            if not error_dbs:
                return "passed", f"紐⑤뱺 ?곗씠?곕쿋?댁뒪 ?뺤긽: {'; '.join(results)}"
            else:
                return "warning", f"?쇰? ?곗씠?곕쿋?댁뒪 臾몄젣: {'; '.join(results)}"
                
        except Exception as e:
            return "failed", f"?곗씠?곕쿋?댁뒪 臾닿껐???뚯뒪???ㅽ뙣: {e}"
    
    def test_backup_system(self) -> Tuple[str, str]:
        """諛깆뾽 ?쒖뒪???뚯뒪??""
        try:
            backup_dir = Path("backups")
            
            if not backup_dir.exists():
                return "failed", "諛깆뾽 ?붾젆?좊━媛 議댁옱?섏? ?딆쓬"
            
            # 諛깆뾽 硫뷀??곗씠???뺤씤
            metadata_db = backup_dir / "backup_metadata.db"
            if metadata_db.exists():
                with sqlite3.connect(metadata_db) as conn:
                    cursor = conn.execute("SELECT COUNT(*) FROM backup_metadata")
                    backup_count = cursor.fetchone()[0]
                    
                    if backup_count > 0:
                        cursor = conn.execute("SELECT timestamp FROM backup_metadata ORDER BY timestamp DESC LIMIT 1")
                        last_backup = cursor.fetchone()[0]
                        return "passed", f"諛깆뾽 ?쒖뒪???뺤긽 (珥?{backup_count}媛?諛깆뾽, 理쒓렐: {last_backup})"
                    else:
                        return "warning", "諛깆뾽??議댁옱?섏? ?딆쓬"
            else:
                return "warning", "諛깆뾽 硫뷀??곗씠?곌? 議댁옱?섏? ?딆쓬"
                
        except Exception as e:
            return "failed", f"諛깆뾽 ?쒖뒪???뚯뒪???ㅽ뙣: {e}"
    
    def test_safety_systems(self) -> Tuple[str, str]:
        """?덉쟾?μ튂 ?뚯뒪??""
        try:
            safety_data_dir = Path("safety_data")
            
            if not safety_data_dir.exists():
                return "warning", "?덉쟾 ?곗씠???붾젆?좊━ ?놁쓬"
            
            # ?몃옖??뀡 DB ?뺤씤
            transactions_db = safety_data_dir / "transactions.db"
            if transactions_db.exists():
                with sqlite3.connect(transactions_db) as conn:
                    # ?뚯씠釉?議댁옱 ?뺤씤
                    cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
                    tables = [row[0] for row in cursor.fetchall()]
                    
                    required_tables = ["transactions", "daily_stats"]
                    missing_tables = [t for t in required_tables if t not in tables]
                    
                    if not missing_tables:
                        return "passed", f"?덉쟾?μ튂 ?쒖뒪???뺤긽 (?뚯씠釉? {', '.join(tables)})"
                    else:
                        return "warning", f"?쇰? ?뚯씠釉??꾨씫: {', '.join(missing_tables)}"
            else:
                return "warning", "嫄곕옒 ?곗씠?곕쿋?댁뒪媛 議댁옱?섏? ?딆쓬"
                
        except Exception as e:
            return "failed", f"?덉쟾?μ튂 ?뚯뒪???ㅽ뙣: {e}"
    
    def test_api_responses(self) -> Tuple[str, str]:
        """API ?묐떟 ?뚯뒪??""
        try:
            api_endpoints = [
                ("http://localhost:8003/health", "API ?쒕쾭 嫄닿컯 ?곹깭"),
                ("http://localhost:8003/status", "API ?쒕쾭 ?곹깭")
            ]
            
            results = []
            failed_count = 0
            
            for url, description in api_endpoints:
                try:
                    start_time = time.time()
                    response = requests.get(url, timeout=5)
                    response_time = (time.time() - start_time) * 1000
                    
                    if response.status_code == 200:
                        results.append(f"{description}: ?뺤긽 ({response_time:.0f}ms)")
                    else:
                        results.append(f"{description}: HTTP {response.status_code}")
                        failed_count += 1
                        
                except Exception as e:
                    results.append(f"{description}: ?곌껐 ?ㅽ뙣 - {e}")
                    failed_count += 1
            
            if failed_count == 0:
                return "passed", f"紐⑤뱺 API ?뺤긽: {'; '.join(results)}"
            elif failed_count <= len(api_endpoints) // 2:
                return "warning", f"?쇰? API 臾몄젣: {'; '.join(results)}"
            else:
                return "failed", f"?ㅼ닔 API ?ㅽ뙣: {'; '.join(results)}"
                
        except Exception as e:
            return "failed", f"API ?묐떟 ?뚯뒪???ㅽ뙣: {e}"
    
    def test_ui_accessibility(self) -> Tuple[str, str]:
        """UI ?묎렐???뚯뒪??""
        try:
            ui_services = {
                'integrated_dashboard': 8600,
                'investment_config': 8523,
                'advanced_settings': 8550,
                'safety_system': 8551,
                'data_backup': 8553
            }
            
            results = []
            failed_count = 0
            
            for service_name, port in ui_services.items():
                try:
                    response = requests.get(f"http://localhost:{port}/", timeout=3)
                    if response.status_code == 200:
                        results.append(f"{service_name}: ?묎렐 媛??)
                    else:
                        results.append(f"{service_name}: HTTP {response.status_code}")
                        failed_count += 1
                except:
                    results.append(f"{service_name}: ?묎렐 遺덇?")
                    failed_count += 1
            
            if failed_count == 0:
                return "passed", f"紐⑤뱺 UI ?묎렐 媛?? {'; '.join(results)}"
            elif failed_count <= len(ui_services) // 2:
                return "warning", f"?쇰? UI ?묎렐 遺덇?: {'; '.join(results)}"
            else:
                return "failed", f"?ㅼ닔 UI ?묎렐 遺덇?: {'; '.join(results)}"
                
        except Exception as e:
            return "failed", f"UI ?묎렐???뚯뒪???ㅽ뙣: {e}"
    
    def test_configuration_files(self) -> Tuple[str, str]:
        """?ㅼ젙 ?뚯씪 寃利?""
        try:
            config_files = [
                "configs/system_settings.json",
                "configs/investment_config.json",
                "backups/backup_config.json"
            ]
            
            results = []
            invalid_count = 0
            
            for config_file in config_files:
                config_path = Path(config_file)
                if config_path.exists():
                    try:
                        with open(config_path, 'r', encoding='utf-8') as f:
                            json.load(f)
                        results.append(f"{config_file}: ?좏슚??JSON")
                    except json.JSONDecodeError as e:
                        results.append(f"{config_file}: JSON ?ㅻ쪟 - {e}")
                        invalid_count += 1
                    except Exception as e:
                        results.append(f"{config_file}: ?쎄린 ?ㅻ쪟 - {e}")
                        invalid_count += 1
                else:
                    results.append(f"{config_file}: ?뚯씪 ?놁쓬")
            
            if invalid_count == 0:
                return "passed", f"?ㅼ젙 ?뚯씪 寃利??꾨즺: {'; '.join(results)}"
            else:
                return "warning", f"?쇰? ?ㅼ젙 ?뚯씪 臾몄젣: {'; '.join(results)}"
                
        except Exception as e:
            return "failed", f"?ㅼ젙 ?뚯씪 寃利??ㅽ뙣: {e}"
    
    def test_logging_system(self) -> Tuple[str, str]:
        """濡쒓렇 ?쒖뒪???뚯뒪??""
        try:
            log_dir = Path("logs")
            
            if not log_dir.exists():
                return "warning", "濡쒓렇 ?붾젆?좊━媛 議댁옱?섏? ?딆쓬"
            
            log_files = list(log_dir.glob("*.log"))
            
            if not log_files:
                return "warning", "濡쒓렇 ?뚯씪??議댁옱?섏? ?딆쓬"
            
            # 理쒓렐 濡쒓렇 ?뚯씪 ?뺤씤
            recent_logs = []
            now = datetime.datetime.now()
            
            for log_file in log_files:
                modified_time = datetime.datetime.fromtimestamp(log_file.stat().st_mtime)
                age_hours = (now - modified_time).total_seconds() / 3600
                
                if age_hours < 24:  # 24?쒓컙 ?대궡
                    recent_logs.append(log_file.name)
            
            if recent_logs:
                return "passed", f"濡쒓렇 ?쒖뒪???뺤긽 (理쒓렐 濡쒓렇: {', '.join(recent_logs)})"
            else:
                return "warning", f"理쒓렐 濡쒓렇 ?놁쓬 (珥?{len(log_files)}媛?濡쒓렇 ?뚯씪)"
                
        except Exception as e:
            return "failed", f"濡쒓렇 ?쒖뒪???뚯뒪???ㅽ뙣: {e}"
    
    def test_performance_benchmark(self) -> Tuple[str, str]:
        """?깅뒫 踰ㅼ튂留덊겕"""
        try:
            # CPU ?깅뒫 ?뚯뒪??
            start_time = time.time()
            result = sum(i * i for i in range(100000))  # 媛꾨떒??怨꾩궛 ?묒뾽
            cpu_test_time = (time.time() - start_time) * 1000
            
            # 硫붾え由??뚯뒪??
            start_time = time.time()
            test_data = [i for i in range(100000)]  # 硫붾え由??좊떦
            memory_test_time = (time.time() - start_time) * 1000
            del test_data
            
            # ?붿뒪??I/O ?뚯뒪??
            start_time = time.time()
            test_file = Path("test_io_performance.tmp")
            with open(test_file, 'w') as f:
                f.write("test" * 1000)
            test_file.unlink()
            io_test_time = (time.time() - start_time) * 1000
            
            details = f"CPU: {cpu_test_time:.2f}ms, 硫붾え由? {memory_test_time:.2f}ms, I/O: {io_test_time:.2f}ms"
            
            # ?깅뒫 ?됯?
            if cpu_test_time < 100 and memory_test_time < 50 and io_test_time < 100:
                return "passed", f"?깅뒫 ?곗닔 - {details}"
            elif cpu_test_time < 500 and memory_test_time < 200 and io_test_time < 500:
                return "warning", f"?깅뒫 蹂댄넻 - {details}"
            else:
                return "failed", f"?깅뒫 ???- {details}"
                
        except Exception as e:
            return "failed", f"?깅뒫 踰ㅼ튂留덊겕 ?ㅽ뙣: {e}"
    
    def save_test_result(self, result: TestResult):
        """?뚯뒪??寃곌낵 ???""
        try:
            with sqlite3.connect(self.test_db) as conn:
                conn.execute("""
                    INSERT INTO test_results 
                    (test_name, status, duration_ms, details, error_message, timestamp)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    result.test_name,
                    result.status,
                    result.duration_ms,
                    result.details,
                    result.error_message,
                    result.timestamp.isoformat()
                ))
        except Exception as e:
            logger.error(f"?뚯뒪??寃곌낵 ????ㅽ뙣: {e}")
    
    def get_system_health_status(self) -> SystemHealthStatus:
        """?쒖뒪???꾩껜 嫄닿컯 ?곹깭 ?됯?"""
        if not self.test_results:
            return SystemHealthStatus(
                overall_status="unknown",
                component_statuses={},
                performance_metrics={},
                recommendations=["?뚯뒪?몃? 癒쇱? ?ㅽ뻾?섏꽭??"]
            )
        
        # 而댄룷?뚰듃蹂??곹깭 遺꾩꽍
        component_statuses = {}
        failed_tests = []
        warning_tests = []
        
        for result in self.test_results:
            component_statuses[result.test_name] = result.status
            
            if result.status == "failed":
                failed_tests.append(result.test_name)
            elif result.status == "warning":
                warning_tests.append(result.test_name)
        
        # ?꾩껜 ?곹깭 寃곗젙
        if failed_tests:
            overall_status = "critical"
        elif warning_tests:
            overall_status = "warning"
        else:
            overall_status = "healthy"
        
        # ?깅뒫 硫뷀듃由?
        performance_metrics = {
            "珥??뚯뒪????: len(self.test_results),
            "?듦낵??(%)": len([r for r in self.test_results if r.status == "passed"]) / len(self.test_results) * 100,
            "?됯퇏 ?ㅽ뻾 ?쒓컙 (ms)": sum(r.duration_ms for r in self.test_results) / len(self.test_results)
        }
        
        # 沅뚯옣?ы빆 ?앹꽦
        recommendations = []
        
        if failed_tests:
            recommendations.append(f"湲닿툒 ?섏젙 ?꾩슂: {', '.join(failed_tests)}")
        
        if warning_tests:
            recommendations.append(f"二쇱쓽 ?꾩슂: {', '.join(warning_tests)}")
        
        if performance_metrics["?듦낵??(%)"] < 80:
            recommendations.append("?쒖뒪???꾩껜 ?먭????꾩슂?⑸땲??")
        
        if not recommendations:
            recommendations.append("?쒖뒪?쒖씠 ?덉젙?곸쑝濡??댁쁺?섍퀬 ?덉뒿?덈떎.")
        
        return SystemHealthStatus(
            overall_status=overall_status,
            component_statuses=component_statuses,
            performance_metrics=performance_metrics,
            recommendations=recommendations
        )

# Streamlit UI ?⑥닔??
def render_test_header():
    """?뚯뒪???ㅻ뜑 ?뚮뜑留?""
    st.markdown("""
    <div style='background: linear-gradient(135deg, #8b5cf6 0%, #7c3aed 100%); 
                padding: 2rem; border-radius: 15px; margin-bottom: 2rem; 
                box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);'>
        <h1 style='color: white; margin: 0; font-size: 2.5rem; text-align: center;'>
            ?㎦ ?쒖뒪???듯빀 ?뚯뒪???쇳꽣
        </h1>
        <p style='color: #e9d5ff; margin: 0.5rem 0 0 0; font-size: 1.2rem; text-align: center;'>
            PassivBot ?쒖뒪???덉젙??寃利?諛??덉쭏 蹂댁쬆
        </p>
    </div>
    """, unsafe_allow_html=True)

def render_system_overview(test_manager: SystemTestManager):
    """?쒖뒪??媛쒖슂 ?뚮뜑留?""
    st.markdown("### ?룯 ?쒖뒪??嫄닿컯 ?곹깭")
    
    health_status = test_manager.get_system_health_status()
    
    # ?꾩껜 ?곹깭 ?쒖떆
    status_colors = {
        "healthy": "#10b981",
        "warning": "#f59e0b", 
        "critical": "#ef4444",
        "unknown": "#6b7280"
    }
    
    status_icons = {
        "healthy": "?윟",
        "warning": "?윞",
        "critical": "?뵶", 
        "unknown": "??
    }
    
    overall_color = status_colors.get(health_status.overall_status, "#6b7280")
    overall_icon = status_icons.get(health_status.overall_status, "??)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div style='background: white; padding: 1.5rem; border-radius: 12px; 
                    border-left: 4px solid {overall_color}; box-shadow: 0 4px 12px rgba(0,0,0,0.1);'>
            <h3 style='margin: 0; color: {overall_color};'>{overall_icon} {health_status.overall_status.title()}</h3>
            <p style='margin: 0.5rem 0 0 0; color: #6b7280;'>?꾩껜 ?쒖뒪???곹깭</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        pass_rate = health_status.performance_metrics.get("?듦낵??(%)", 0)
        rate_color = "#10b981" if pass_rate >= 90 else "#f59e0b" if pass_rate >= 70 else "#ef4444"
        st.markdown(f"""
        <div style='background: white; padding: 1.5rem; border-radius: 12px; 
                    border-left: 4px solid {rate_color}; box-shadow: 0 4px 12px rgba(0,0,0,0.1);'>
            <h3 style='margin: 0; color: {rate_color};'>{pass_rate:.1f}%</h3>
            <p style='margin: 0.5rem 0 0 0; color: #6b7280;'>?뚯뒪???듦낵??/p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        test_count = health_status.performance_metrics.get("珥??뚯뒪????, 0)
        st.markdown(f"""
        <div style='background: white; padding: 1.5rem; border-radius: 12px; 
                    border-left: 4px solid #3b82f6; box-shadow: 0 4px 12px rgba(0,0,0,0.1);'>
            <h3 style='margin: 0; color: #3b82f6;'>{test_count}</h3>
            <p style='margin: 0.5rem 0 0 0; color: #6b7280;'>?ㅽ뻾???뚯뒪??/p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        avg_time = health_status.performance_metrics.get("?됯퇏 ?ㅽ뻾 ?쒓컙 (ms)", 0)
        st.markdown(f"""
        <div style='background: white; padding: 1.5rem; border-radius: 12px; 
                    border-left: 4px solid #8b5cf6; box-shadow: 0 4px 12px rgba(0,0,0,0.1);'>
            <h3 style='margin: 0; color: #8b5cf6;'>{avg_time:.1f}ms</h3>
            <p style='margin: 0.5rem 0 0 0; color: #6b7280;'>?됯퇏 ?ㅽ뻾 ?쒓컙</p>
        </div>
        """, unsafe_allow_html=True)
    
    # 沅뚯옣?ы빆
    if health_status.recommendations:
        st.markdown("#### ?뮕 沅뚯옣?ы빆")
        for i, recommendation in enumerate(health_status.recommendations):
            if "湲닿툒" in recommendation:
                st.error(f"?슚 {recommendation}")
            elif "二쇱쓽" in recommendation:
                st.warning(f"?좑툘 {recommendation}")
            else:
                st.info(f"?뱄툘 {recommendation}")

def render_test_execution(test_manager: SystemTestManager):
    """?뚯뒪???ㅽ뻾 ?뚮뜑留?""
    st.markdown("### ?㎦ ?뚯뒪???ㅽ뻾")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("?? ?꾩껜 ?뚯뒪???ㅽ뻾", type="primary", use_container_width=True):
            with st.spinner("?뚯뒪???ㅽ뻾 以?.."):
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                # ?뚯뒪???ㅽ뻾
                results = test_manager.run_all_tests()
                
                # 吏꾪뻾瑜??낅뜲?댄듃 (媛꾨떒???쒕??덉씠??
                for i in range(100):
                    progress_bar.progress(i + 1)
                    if i < len(results):
                        status_text.text(f"?ㅽ뻾 以? {results[i].test_name}")
                    time.sleep(0.01)
                
                progress_bar.progress(100)
                status_text.text("?뚯뒪???꾨즺!")
                
                st.success(f"?뚯뒪???꾨즺! {len(results)}媛??뚯뒪???ㅽ뻾??)
                st.rerun()
    
    with col2:
        if st.button("?뱤 鍮좊Ⅸ ?곹깭 泥댄겕", use_container_width=True):
            with st.spinner("?곹깭 泥댄겕 以?.."):
                # ?듭떖 ?뚯뒪?몃쭔 ?ㅽ뻾
                quick_results = []
                quick_results.append(test_manager.test_system_resources())
                quick_results.append(test_manager.test_service_connectivity())
                quick_results.append(test_manager.test_database_integrity())
                
                st.success("鍮좊Ⅸ 泥댄겕 ?꾨즺!")
                
                for i, (status, details) in enumerate(quick_results):
                    test_names = ["?쒖뒪??由ъ냼??, "?쒕퉬???곌껐??, "?곗씠?곕쿋?댁뒪 臾닿껐??]
                    if status == "passed":
                        st.success(f"??{test_names[i]}: {details}")
                    elif status == "warning":
                        st.warning(f"?좑툘 {test_names[i]}: {details}")
                    else:
                        st.error(f"??{test_names[i]}: {details}")
    
    with col3:
        if st.button("?봽 ?댁쟾 寃곌낵 ?덈줈怨좎묠", use_container_width=True):
            st.rerun()

def render_test_results(test_manager: SystemTestManager):
    """?뚯뒪??寃곌낵 ?뚮뜑留?""
    st.markdown("### ?뱥 ?뚯뒪??寃곌낵")
    
    if not test_manager.test_results:
        st.info("?뚯뒪?몃? ?ㅽ뻾?섎㈃ 寃곌낵媛 ?ш린???쒖떆?⑸땲??")
        return
    
    # 寃곌낵 ?붿빟 李⑦듃
    status_counts = {}
    for result in test_manager.test_results:
        status_counts[result.status] = status_counts.get(result.status, 0) + 1
    
    if status_counts:
        fig = go.Figure(data=[
            go.Pie(
                labels=list(status_counts.keys()),
                values=list(status_counts.values()),
                marker_colors=['#10b981', '#f59e0b', '#ef4444', '#6b7280']
            )
        ])
        fig.update_layout(title="?뚯뒪??寃곌낵 遺꾪룷", height=300)
        st.plotly_chart(fig, use_container_width=True)
    
    # ?곸꽭 寃곌낵 ?쒖떆
    st.markdown("#### ?곸꽭 寃곌낵")
    
    for result in test_manager.test_results:
        status_colors = {
            "passed": "#10b981",
            "warning": "#f59e0b", 
            "failed": "#ef4444",
            "skipped": "#6b7280"
        }
        
        status_icons = {
            "passed": "??,
            "warning": "?좑툘",
            "failed": "??, 
            "skipped": "??툘"
        }
        
        color = status_colors.get(result.status, "#6b7280")
        icon = status_icons.get(result.status, "??)
        
        with st.expander(f"{icon} {result.test_name} ({result.status}) - {result.duration_ms:.1f}ms"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.write(f"**?곹깭:** {result.status}")
                st.write(f"**?ㅽ뻾 ?쒓컙:** {result.duration_ms:.2f}ms")
                st.write(f"**?ㅽ뻾 ?쒓컖:** {result.timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
            
            with col2:
                st.write(f"**?몃? ?뺣낫:** {result.details}")
                if result.error_message:
                    st.error(f"**?ㅻ쪟 硫붿떆吏:** {result.error_message}")

def render_performance_analytics(test_manager: SystemTestManager):
    """?깅뒫 遺꾩꽍 ?뚮뜑留?""
    st.markdown("### ?뱢 ?깅뒫 遺꾩꽍")
    
    if not test_manager.test_results:
        st.info("?뚯뒪???곗씠?곌? ?놁뒿?덈떎.")
        return
    
    # ?뚯뒪?몃퀎 ?ㅽ뻾 ?쒓컙 李⑦듃
    test_names = [r.test_name for r in test_manager.test_results]
    durations = [r.duration_ms for r in test_manager.test_results]
    
    fig = go.Figure(data=[
        go.Bar(
            x=test_names,
            y=durations,
            marker_color='#8b5cf6'
        )
    ])
    
    fig.update_layout(
        title="?뚯뒪?몃퀎 ?ㅽ뻾 ?쒓컙",
        xaxis_title="?뚯뒪??,
        yaxis_title="?ㅽ뻾 ?쒓컙 (ms)",
        height=400
    )
    
    fig.update_xaxis(tickangle=45)
    st.plotly_chart(fig, use_container_width=True)
    
    # ?깅뒫 ?듦퀎
    col1, col2, col3 = st.columns(3)
    
    with col1:
        avg_duration = sum(durations) / len(durations)
        st.metric("?됯퇏 ?ㅽ뻾 ?쒓컙", f"{avg_duration:.2f}ms")
    
    with col2:
        max_duration = max(durations)
        slowest_test = test_names[durations.index(max_duration)]
        st.metric("理쒖옣 ?ㅽ뻾 ?쒓컙", f"{max_duration:.2f}ms")
        st.caption(f"?뚯뒪?? {slowest_test}")
    
    with col3:
        min_duration = min(durations)
        fastest_test = test_names[durations.index(min_duration)]
        st.metric("理쒕떒 ?ㅽ뻾 ?쒓컙", f"{min_duration:.2f}ms")
        st.caption(f"?뚯뒪?? {fastest_test}")

def main():
    """硫붿씤 ?⑥닔"""
    render_test_header()
    
    # ?뚯뒪??愿由ъ옄 珥덇린??
    if 'test_manager' not in st.session_state:
        st.session_state.test_manager = SystemTestManager()
    
    test_manager = st.session_state.test_manager
    
    # ?ъ씠?쒕컮
    with st.sidebar:
        st.markdown("### ?㎦ ?뚯뒪???쒖뼱")
        
        # ?뚯뒪???듭뀡
        st.markdown("#### ?뚯뒪???ㅼ젙")
        
        test_mode = st.selectbox(
            "?뚯뒪??紐⑤뱶",
            ["?꾩껜 ?뚯뒪??, "鍮좊Ⅸ ?뚯뒪??, "而ㅼ뒪? ?뚯뒪??]
        )
        
        if test_mode == "而ㅼ뒪? ?뚯뒪??:
            st.multiselect(
                "?ㅽ뻾???뚯뒪???좏깮",
                [
                    "?쒖뒪??由ъ냼???뚯뒪??,
                    "?쒕퉬???곌껐???뚯뒪??, 
                    "?곗씠?곕쿋?댁뒪 臾닿껐???뚯뒪??,
                    "諛깆뾽 ?쒖뒪???뚯뒪??,
                    "?덉쟾?μ튂 ?뚯뒪??,
                    "API ?묐떟 ?뚯뒪??,
                    "UI ?묎렐???뚯뒪??,
                    "?ㅼ젙 ?뚯씪 寃利?,
                    "濡쒓렇 ?쒖뒪???뚯뒪??,
                    "?깅뒫 踰ㅼ튂留덊겕"
                ]
            )
        
        st.markdown("---")
        
        # 鍮좊Ⅸ ?≪뀡
        st.markdown("### ??鍮좊Ⅸ ?≪뀡")
        
        if st.button("?룯 ?쒖뒪??吏꾨떒", use_container_width=True):
            st.info("醫낇빀 ?쒖뒪??吏꾨떒???ㅽ뻾?⑸땲??")
        
        if st.button("?뱤 ?깅뒫 蹂닿퀬??, use_container_width=True):
            st.info("?깅뒫 蹂닿퀬?쒕? ?앹꽦?⑸땲??")
        
        if st.button("?뵩 ?먮룞 ?섎━", use_container_width=True):
            st.info("?먮룞 ?섎━ 湲곕뒫? 媛쒕컻 以묒엯?덈떎.")
        
        st.markdown("---")
        
        # ?곹깭 ?뺣낫
        st.markdown("### ?뱄툘 ?쒖뒪???뺣낫")
        
        if test_manager.test_results:
            last_test = max(test_manager.test_results, key=lambda x: x.timestamp)
            st.text(f"留덉?留??뚯뒪?? {last_test.timestamp.strftime('%H:%M:%S')}")
            st.text(f"珥??뚯뒪???? {len(test_manager.test_results)}")
            
            passed_count = len([r for r in test_manager.test_results if r.status == "passed"])
            st.text(f"?듦낵 ?뚯뒪?? {passed_count}")
        else:
            st.text("?뚯뒪???대젰 ?놁쓬")
    
    # 硫붿씤 ??
    tab1, tab2, tab3, tab4 = st.tabs([
        "?룯 ?쒖뒪???곹깭",
        "?㎦ ?뚯뒪???ㅽ뻾", 
        "?뱥 ?뚯뒪??寃곌낵",
        "?뱢 ?깅뒫 遺꾩꽍"
    ])
    
    with tab1:
        render_system_overview(test_manager)
    
    with tab2:
        render_test_execution(test_manager)
    
    with tab3:
        render_test_results(test_manager)
    
    with tab4:
        render_performance_analytics(test_manager)

if __name__ == "__main__":
    main()

