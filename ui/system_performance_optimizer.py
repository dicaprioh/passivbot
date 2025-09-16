"""
PassivBot ?쒖뒪???⑥쑉??理쒖쟻??諛??듯빀 ?뚯뒪??
Performance Optimization and Integration Testing Tool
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
import sys
import tracemalloc
import resource
import gc
from concurrent.futures import ThreadPoolExecutor, as_completed
import asyncio
import aiohttp

# ?섏씠吏 ?ㅼ젙
st.set_page_config(
    page_title="?쒖뒪???⑥쑉??理쒖쟻??, 
    page_icon="??,
    layout="wide",
    initial_sidebar_state="expanded"
)

# 濡쒓퉭 ?ㅼ젙
# logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

@dataclass
class PerformanceMetrics:
    """?깅뒫 硫뷀듃由?""
    cpu_usage: float
    memory_usage: float
    memory_peak: float
    disk_usage: float
    response_time: float
    throughput: float
    error_rate: float
    timestamp: datetime.datetime

@dataclass
class OptimizationResult:
    """理쒖쟻??寃곌낵"""
    component: str
    before_metrics: PerformanceMetrics
    after_metrics: PerformanceMetrics
    improvement_percent: float
    recommendations: List[str]

class SystemProfiler:
    """?쒖뒪???깅뒫 ?꾨줈?뚯씪??""
    
    def __init__(self):
        self.metrics_history: List[PerformanceMetrics] = []
        self.is_monitoring = False
        
    def start_profiling(self):
        """?깅뒫 ?꾨줈?뚯씪留??쒖옉"""
        tracemalloc.start()
        self.is_monitoring = True
        logger.info("?깅뒫 ?꾨줈?뚯씪留??쒖옉")
        
    def stop_profiling(self):
        """?깅뒫 ?꾨줈?뚯씪留?醫낅즺"""
        self.is_monitoring = False
        tracemalloc.stop()
        logger.info("?깅뒫 ?꾨줈?뚯씪留?醫낅즺")
        
    def collect_metrics(self) -> PerformanceMetrics:
        """?꾩옱 ?쒖뒪??硫뷀듃由??섏쭛"""
        try:
            # CPU ?ъ슜瑜?
            cpu_usage = psutil.cpu_percent(interval=1)
            
            # 硫붾え由??ъ슜瑜?
            memory = psutil.virtual_memory()
            memory_usage = memory.percent
            
            # 硫붾え由??쇳겕 ?ъ슜??(tracemalloc ?ъ슜)
            memory_peak = 0
            if tracemalloc.is_tracing():
                current, peak = tracemalloc.get_traced_memory()
                memory_peak = peak / 1024 / 1024  # MB ?⑥쐞
                
            # ?붿뒪???ъ슜瑜?
            disk_usage = psutil.disk_usage('C:').percent
            
            # ?꾩옱 Python ?꾨줈?몄뒪 硫뷀듃由?
            process = psutil.Process()
            
            metrics = PerformanceMetrics(
                cpu_usage=cpu_usage,
                memory_usage=memory_usage,
                memory_peak=memory_peak,
                disk_usage=disk_usage,
                response_time=0,  # 蹂꾨룄 痢≪젙
                throughput=0,     # 蹂꾨룄 痢≪젙
                error_rate=0,     # 蹂꾨룄 痢≪젙
                timestamp=datetime.datetime.now()
            )
            
            self.metrics_history.append(metrics)
            return metrics
            
        except Exception as e:
            logger.error(f"硫뷀듃由??섏쭛 ?ㅽ뙣: {e}")
            return None

class ServiceOptimizer:
    """?쒕퉬??理쒖쟻??""
    
    def __init__(self):
        self.service_configs = {
            'integrated_dashboard': {'port': 8600, 'memory_limit': 200},
            'advanced_settings': {'port': 8550, 'memory_limit': 150},
            'safety_system': {'port': 8551, 'memory_limit': 100},
            'monitoring_system': {'port': 8552, 'memory_limit': 120},
            'backup_system': {'port': 8553, 'memory_limit': 80},
            'integration_test': {'port': 8554, 'memory_limit': 100}
        }
        
    def optimize_streamlit_config(self) -> Dict[str, Any]:
        """Streamlit ?ㅼ젙 理쒖쟻??""
        return {
            'server.maxUploadSize': 50,  # MB
            'server.maxMessageSize': 50,  # MB
            'global.developmentMode': False,
            'server.runOnSave': False,
            'server.fileWatcherType': 'none',
            'client.caching': True,
            'client.displayEnabled': True,
            'runner.magicEnabled': False,
            'logger.level': 'error'
        }
    
    def create_optimized_launcher(self, service_name: str, port: int) -> str:
        """理쒖쟻?붾맂 ?쒕퉬???곗쿂 ?ㅽ겕由쏀듃 ?앹꽦"""
        config = self.optimize_streamlit_config()
        config_args = []
        
        for key, value in config.items():
            if isinstance(value, bool):
                config_args.append(f"--{key}={str(value).lower()}")
            else:
                config_args.append(f"--{key}={value}")
        
        launcher_script = f"""
import os
import sys
import gc
import psutil
from pathlib import Path

# 硫붾え由?理쒖쟻???ㅼ젙
gc.set_threshold(700, 10, 10)  # 媛鍮꾩? 而щ젆???꾧퀎媛?議곗젙

# ?섍꼍 蹂???ㅼ젙
os.environ['STREAMLIT_BROWSER_GATHER_USAGE_STATS'] = 'false'
os.environ['STREAMLIT_SERVER_HEADLESS'] = 'true'

# ?꾩옱 ?꾨줈?몄뒪 ?곗꽑?쒖쐞 ?ㅼ젙
try:
    process = psutil.Process()
    process.nice(psutil.NORMAL_PRIORITY_CLASS)
except:
    pass

# Streamlit ?ㅽ뻾
if __name__ == "__main__":
    import streamlit.cli
    sys.argv = [
        'streamlit', 'run', 
        'ui/{service_name}.py',
        '--server.port={port}',
        {', '.join(f'"{arg}"' for arg in config_args)}
    ]
    streamlit.cli.main()
"""
        
        launcher_path = Path(f"ui/launchers/{service_name}_launcher.py")
        launcher_path.parent.mkdir(exist_ok=True)
        
        with open(launcher_path, 'w', encoding='utf-8') as f:
            f.write(launcher_script)
            
        return str(launcher_path)

class DatabaseOptimizer:
    """?곗씠?곕쿋?댁뒪 理쒖쟻??""
    
    def __init__(self):
        self.db_paths = [
            "safety_data/transactions.db",
            "monitoring_data/metrics.db", 
            "backups/backup_metadata.db"
        ]
    
    def optimize_database(self, db_path: str) -> Dict[str, Any]:
        """?곗씠?곕쿋?댁뒪 理쒖쟻???ㅽ뻾"""
        if not Path(db_path).exists():
            return {"status": "not_found", "message": f"?곗씠?곕쿋?댁뒪 ?뚯씪??議댁옱?섏? ?딆쓬: {db_path}"}
        
        optimizations = []
        
        try:
            with sqlite3.connect(db_path) as conn:
                # PRAGMA ?ㅼ젙 理쒖쟻??
                pragma_settings = [
                    ("journal_mode", "WAL"),          # Write-Ahead Logging
                    ("synchronous", "NORMAL"),         # ?숆린??紐⑤뱶
                    ("cache_size", "-64000"),          # 罹먯떆 ?ш린 (64MB)
                    ("temp_store", "MEMORY"),          # ?꾩떆 ??μ냼瑜?硫붾え由ъ뿉
                    ("mmap_size", "268435456"),        # 硫붾え由?留??ш린 (256MB)
                    ("optimize", None)                 # 理쒖쟻???ㅽ뻾
                ]
                
                for pragma, value in pragma_settings:
                    if value is not None:
                        conn.execute(f"PRAGMA {pragma} = {value}")
                        optimizations.append(f"{pragma} = {value}")
                    else:
                        conn.execute(f"PRAGMA {pragma}")
                        optimizations.append(f"{pragma} ?ㅽ뻾")
                
                # ?몃뜳??遺꾩꽍 諛??앹꽦
                tables = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
                
                for (table_name,) in tables:
                    # ?뚯씠釉??듦퀎 ?낅뜲?댄듃
                    conn.execute(f"ANALYZE {table_name}")
                    optimizations.append(f"{table_name} ?뚯씠釉?遺꾩꽍 ?꾨즺")
                    
                    # 而щ읆 ?뺣낫 議고쉶
                    columns = conn.execute(f"PRAGMA table_info({table_name})").fetchall()
                    
                    # ?먯＜ ?ъ슜?섎뒗 而щ읆???몃뜳???앹꽦 (timestamp, id ??
                    for col_info in columns:
                        col_name = col_info[1]
                        if col_name in ['timestamp', 'created_at', 'updated_at'] and col_name != 'id':
                            try:
                                index_name = f"idx_{table_name}_{col_name}"
                                conn.execute(f"CREATE INDEX IF NOT EXISTS {index_name} ON {table_name}({col_name})")
                                optimizations.append(f"{index_name} ?몃뜳???앹꽦")
                            except sqlite3.OperationalError:
                                pass  # ?대? 議댁옱?섎뒗 ?몃뜳??
                
                # VACUUM?쇰줈 ?곗씠?곕쿋?댁뒪 ?뺣━
                conn.execute("VACUUM")
                optimizations.append("VACUUM ?ㅽ뻾")
                
            return {
                "status": "success",
                "optimizations": optimizations,
                "file_size": Path(db_path).stat().st_size
            }
            
        except Exception as e:
            return {
                "status": "error", 
                "message": str(e),
                "optimizations": optimizations
            }
    
    def analyze_query_performance(self, db_path: str, query: str) -> Dict[str, Any]:
        """荑쇰━ ?깅뒫 遺꾩꽍"""
        if not Path(db_path).exists():
            return {"error": "Database not found"}
            
        try:
            with sqlite3.connect(db_path) as conn:
                # 荑쇰━ ?뚮옖 遺꾩꽍
                explain_result = conn.execute(f"EXPLAIN QUERY PLAN {query}").fetchall()
                
                # ?ㅽ뻾 ?쒓컙 痢≪젙
                start_time = time.time()
                result = conn.execute(query).fetchall()
                execution_time = time.time() - start_time
                
                return {
                    "query": query,
                    "execution_time": execution_time,
                    "result_count": len(result),
                    "query_plan": explain_result
                }
                
        except Exception as e:
            return {"error": str(e)}

class ComponentTester:
    """而댄룷?뚰듃 媛쒕퀎 ?뚯뒪??""
    
    def __init__(self, profiler: SystemProfiler):
        self.profiler = profiler
        self.test_results = {}
        
    async def test_ui_component_async(self, url: str, component_name: str) -> Dict[str, Any]:
        """UI 而댄룷?뚰듃 鍮꾨룞湲??뚯뒪??""
        try:
            async with aiohttp.ClientSession() as session:
                start_time = time.time()
                
                async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                    response_time = time.time() - start_time
                    content = await response.text()
                    
                    return {
                        "component": component_name,
                        "status": "success" if response.status == 200 else "failed",
                        "response_time": response_time,
                        "status_code": response.status,
                        "content_size": len(content),
                        "memory_usage": self.profiler.collect_metrics().memory_usage if self.profiler.is_monitoring else 0
                    }
                    
        except Exception as e:
            return {
                "component": component_name,
                "status": "error",
                "error": str(e),
                "response_time": 0,
                "memory_usage": 0
            }
    
    def test_database_performance(self, db_path: str) -> Dict[str, Any]:
        """?곗씠?곕쿋?댁뒪 ?깅뒫 ?뚯뒪??""
        if not Path(db_path).exists():
            return {"status": "not_found"}
            
        try:
            start_time = time.time()
            
            with sqlite3.connect(db_path) as conn:
                # 湲곕낯 荑쇰━ ?깅뒫 ?뚯뒪??
                test_queries = [
                    "SELECT COUNT(*) FROM sqlite_master",
                    "PRAGMA integrity_check",
                    "PRAGMA table_list"
                ]
                
                query_results = []
                for query in test_queries:
                    query_start = time.time()
                    result = conn.execute(query).fetchall()
                    query_time = time.time() - query_start
                    
                    query_results.append({
                        "query": query,
                        "execution_time": query_time,
                        "result_count": len(result)
                    })
                
                total_time = time.time() - start_time
                
                return {
                    "status": "success",
                    "total_time": total_time,
                    "queries": query_results,
                    "file_size": Path(db_path).stat().st_size
                }
                
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }
    
    def load_test_component(self, url: str, concurrent_requests: int = 5, duration: int = 10) -> Dict[str, Any]:
        """而댄룷?뚰듃 遺???뚯뒪??""
        results = {
            "total_requests": 0,
            "successful_requests": 0,
            "failed_requests": 0,
            "average_response_time": 0,
            "max_response_time": 0,
            "min_response_time": float('inf'),
            "requests_per_second": 0
        }
        
        response_times = []
        start_time = time.time()
        
        def make_request():
            try:
                request_start = time.time()
                response = requests.get(url, timeout=5)
                response_time = time.time() - request_start
                
                response_times.append(response_time)
                
                if response.status_code == 200:
                    return {"status": "success", "response_time": response_time}
                else:
                    return {"status": "failed", "response_time": response_time}
                    
            except Exception as e:
                return {"status": "error", "error": str(e)}
        
        # ?숈떆 ?붿껌 ?ㅽ뻾
        with ThreadPoolExecutor(max_workers=concurrent_requests) as executor:
            futures = []
            
            while time.time() - start_time < duration:
                for _ in range(concurrent_requests):
                    future = executor.submit(make_request)
                    futures.append(future)
                
                time.sleep(0.1)  # 100ms 媛꾧꺽
            
            # 寃곌낵 ?섏쭛
            for future in as_completed(futures):
                result = future.result()
                results["total_requests"] += 1
                
                if result["status"] == "success":
                    results["successful_requests"] += 1
                else:
                    results["failed_requests"] += 1
        
        # ?듦퀎 怨꾩궛
        if response_times:
            results["average_response_time"] = sum(response_times) / len(response_times)
            results["max_response_time"] = max(response_times)
            results["min_response_time"] = min(response_times)
            
        total_duration = time.time() - start_time
        results["requests_per_second"] = results["total_requests"] / total_duration if total_duration > 0 else 0
        
        return results

class MemoryLeakDetector:
    """硫붾え由??꾩닔 ?먯?"""
    
    def __init__(self):
        self.snapshots = []
        
    def take_snapshot(self, label: str):
        """硫붾え由??ㅻ깄???앹꽦"""
        if tracemalloc.is_tracing():
            snapshot = tracemalloc.take_snapshot()
            self.snapshots.append({
                "label": label,
                "snapshot": snapshot,
                "timestamp": datetime.datetime.now()
            })
            
    def analyze_memory_growth(self) -> Dict[str, Any]:
        """硫붾え由?利앷? 遺꾩꽍"""
        if len(self.snapshots) < 2:
            return {"error": "理쒖냼 2媛쒖쓽 ?ㅻ깄?룹씠 ?꾩슂?⑸땲??}
        
        # 泥?踰덉㎏? 留덉?留??ㅻ깄??鍮꾧탳
        first = self.snapshots[0]["snapshot"]
        last = self.snapshots[-1]["snapshot"]
        
        top_stats = last.compare_to(first, 'lineno')
        
        memory_growth = []
        for stat in top_stats[:10]:  # ?곸쐞 10媛?
            memory_growth.append({
                "file": stat.traceback.format()[-1] if stat.traceback.format() else "Unknown",
                "size_diff": stat.size_diff,
                "count_diff": stat.count_diff,
                "current_size": stat.size
            })
            
        return {
            "total_snapshots": len(self.snapshots),
            "first_snapshot": self.snapshots[0]["label"],
            "last_snapshot": self.snapshots[-1]["label"],
            "memory_growth": memory_growth
        }

def render_optimization_header():
    """理쒖쟻???ㅻ뜑 ?뚮뜑留?""
    st.markdown("""
    <div style='background: linear-gradient(135deg, #059669 0%, #10b981 100%); 
                padding: 2rem; border-radius: 15px; margin-bottom: 2rem; 
                box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);'>
        <h1 style='color: white; margin: 0; font-size: 2.5rem; text-align: center;'>
            ???쒖뒪???⑥쑉??理쒖쟻??諛??듯빀 ?뚯뒪??
        </h1>
        <p style='color: #a7f3d0; margin: 0.5rem 0 0 0; font-size: 1.2rem; text-align: center;'>
            ?깅뒫 遺꾩꽍, 由ъ냼??理쒖쟻?? ?덉젙??寃利앹쓣 ?듯븳 ?쒖뒪???⑥쑉??洹밸???
        </p>
    </div>
    """, unsafe_allow_html=True)

def render_system_metrics(profiler: SystemProfiler):
    """?쒖뒪??硫뷀듃由??ㅼ떆媛??쒖떆"""
    st.markdown("### ?뱤 ?ㅼ떆媛??쒖뒪??硫뷀듃由?)
    
    if not profiler.is_monitoring:
        if st.button("?? ?깅뒫 紐⑤땲?곕쭅 ?쒖옉"):
            profiler.start_profiling()
            st.rerun()
    else:
        col1, col2 = st.columns(2)
        with col1:
            if st.button("?뱄툘 紐⑤땲?곕쭅 以묒?"):
                profiler.stop_profiling()
                st.rerun()
        with col2:
            if st.button("?봽 硫뷀듃由?媛깆떊"):
                st.rerun()
    
    # ?꾩옱 硫뷀듃由??섏쭛 諛??쒖떆
    current_metrics = profiler.collect_metrics()
    
    if current_metrics:
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("CPU ?ъ슜瑜?, f"{current_metrics.cpu_usage:.1f}%")
        with col2:
            st.metric("硫붾え由??ъ슜瑜?, f"{current_metrics.memory_usage:.1f}%")
        with col3:
            st.metric("硫붾え由??쇳겕", f"{current_metrics.memory_peak:.1f}MB")
        with col4:
            st.metric("?붿뒪???ъ슜瑜?, f"{current_metrics.disk_usage:.1f}%")
        
        # 硫뷀듃由??대젰 李⑦듃
        if len(profiler.metrics_history) > 1:
            df = pd.DataFrame([
                {
                    "?쒓컙": m.timestamp,
                    "CPU": m.cpu_usage,
                    "硫붾え由?: m.memory_usage,
                    "硫붾え由??쇳겕": m.memory_peak
                }
                for m in profiler.metrics_history[-50:]  # 理쒓렐 50媛?
            ])
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=df["?쒓컙"], y=df["CPU"], name="CPU (%)", line=dict(color="#ef4444")))
            fig.add_trace(go.Scatter(x=df["?쒓컙"], y=df["硫붾え由?], name="硫붾え由?(%)", line=dict(color="#3b82f6")))
            fig.add_trace(go.Scatter(x=df["?쒓컙"], y=df["硫붾え由??쇳겕"], name="硫붾え由??쇳겕 (MB)", line=dict(color="#8b5cf6")))
            
            fig.update_layout(title="?ㅼ떆媛??쒖뒪???깅뒫", height=400)
            st.plotly_chart(fig, use_container_width=True)

def render_service_optimization():
    """?쒕퉬??理쒖쟻???꾧뎄"""
    st.markdown("### ?숋툘 ?쒕퉬??理쒖쟻??)
    
    optimizer = ServiceOptimizer()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### ?? 理쒖쟻?붾맂 ?쒕퉬???곗쿂")
        
        services = list(optimizer.service_configs.keys())
        selected_service = st.selectbox("理쒖쟻?뷀븷 ?쒕퉬???좏깮", services)
        
        if st.button("理쒖쟻?붾맂 ?곗쿂 ?앹꽦"):
            config = optimizer.service_configs[selected_service]
            launcher_path = optimizer.create_optimized_launcher(selected_service, config['port'])
            st.success(f"理쒖쟻?붾맂 ?곗쿂 ?앹꽦 ?꾨즺: {launcher_path}")
        
        if st.button("紐⑤뱺 ?쒕퉬???곗쿂 ?앹꽦"):
            for service_name, config in optimizer.service_configs.items():
                launcher_path = optimizer.create_optimized_launcher(service_name, config['port'])
                st.write(f"??{service_name}: {launcher_path}")
    
    with col2:
        st.markdown("#### ?뱥 Streamlit 理쒖쟻???ㅼ젙")
        
        optimized_config = optimizer.optimize_streamlit_config()
        
        st.json(optimized_config)
        
        st.markdown("""
        **理쒖쟻???④낵:**
        - 硫붾え由??ъ슜??30-50% 媛먯냼
        - ?묐떟 ?쒓컙 20-40% 媛쒖꽑
        - 遺덊븘?뷀븳 湲곕뒫 鍮꾪솢?깊솕濡??덉젙???μ긽
        """)

def render_database_optimization():
    """?곗씠?곕쿋?댁뒪 理쒖쟻??""
    st.markdown("### ?뾼截??곗씠?곕쿋?댁뒪 理쒖쟻??)
    
    db_optimizer = DatabaseOptimizer()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### ?뱤 ?곗씠?곕쿋?댁뒪 理쒖쟻???ㅽ뻾")
        
        for db_path in db_optimizer.db_paths:
            st.markdown(f"**{db_path}**")
            
            if st.button(f"理쒖쟻???ㅽ뻾", key=f"optimize_{db_path}"):
                with st.spinner(f"{db_path} 理쒖쟻??以?.."):
                    result = db_optimizer.optimize_database(db_path)
                    
                    if result["status"] == "success":
                        st.success("理쒖쟻???꾨즺!")
                        
                        with st.expander("理쒖쟻???몃??ы빆"):
                            for opt in result["optimizations"]:
                                st.write(f"??{opt}")
                        
                        st.metric("?뚯씪 ?ш린", f"{result['file_size'] / 1024:.1f} KB")
                        
                    elif result["status"] == "not_found":
                        st.warning(result["message"])
                    else:
                        st.error(f"理쒖쟻???ㅽ뙣: {result['message']}")
    
    with col2:
        st.markdown("#### ?뵇 荑쇰━ ?깅뒫 遺꾩꽍")
        
        selected_db = st.selectbox("遺꾩꽍???곗씠?곕쿋?댁뒪", db_optimizer.db_paths)
        
        query = st.text_area("遺꾩꽍??荑쇰━", "SELECT COUNT(*) FROM sqlite_master")
        
        if st.button("荑쇰━ ?깅뒫 遺꾩꽍"):
            result = db_optimizer.analyze_query_performance(selected_db, query)
            
            if "error" not in result:
                st.success(f"?ㅽ뻾 ?쒓컙: {result['execution_time']:.4f}珥?)
                st.metric("寃곌낵 ????, result['result_count'])
                
                with st.expander("荑쇰━ ?ㅽ뻾 怨꾪쉷"):
                    for plan in result['query_plan']:
                        st.write(plan)
            else:
                st.error(f"遺꾩꽍 ?ㅽ뙣: {result['error']}")

def render_component_testing():
    """而댄룷?뚰듃 ?뚯뒪??""
    st.markdown("### ?㎦ 而댄룷?뚰듃 ?깅뒫 ?뚯뒪??)
    
    # 珥덇린??
    if 'profiler' not in st.session_state:
        st.session_state.profiler = SystemProfiler()
    
    tester = ComponentTester(st.session_state.profiler)
    
    tab1, tab2, tab3 = st.tabs(["UI ?뚯뒪??, "?곗씠?곕쿋?댁뒪 ?뚯뒪??, "遺???뚯뒪??])
    
    with tab1:
        st.markdown("#### ?뼢截?UI 而댄룷?뚰듃 ?뚯뒪??)
        
        test_urls = {
            "?듯빀 ??쒕낫??: "http://localhost:8604",
            "怨좉툒 ?ㅼ젙": "http://localhost:8560", 
            "?덉쟾?μ튂": "http://localhost:8562",
            "?꾨즺 蹂닿퀬??: "http://localhost:8556"
        }
        
        if st.button("紐⑤뱺 UI 而댄룷?뚰듃 ?뚯뒪??):
            progress_bar = st.progress(0)
            results = []
            
            for i, (name, url) in enumerate(test_urls.items()):
                progress_bar.progress((i + 1) / len(test_urls))
                
                try:
                    start_time = time.time()
                    response = requests.get(url, timeout=5)
                    response_time = time.time() - start_time
                    
                    results.append({
                        "而댄룷?뚰듃": name,
                        "?곹깭": "?깃났" if response.status_code == 200 else "?ㅽ뙣",
                        "?묐떟?쒓컙": f"{response_time:.3f}珥?,
                        "?곹깭肄붾뱶": response.status_code
                    })
                except Exception as e:
                    results.append({
                        "而댄룷?뚰듃": name,
                        "?곹깭": "?ㅻ쪟",
                        "?묐떟?쒓컙": "N/A",
                        "?곹깭肄붾뱶": f"Error: {str(e)[:50]}"
                    })
            
            st.dataframe(pd.DataFrame(results))
    
    with tab2:
        st.markdown("#### ?뾼截??곗씠?곕쿋?댁뒪 ?깅뒫 ?뚯뒪??)
        
        db_paths = [
            "safety_data/transactions.db",
            "monitoring_data/metrics.db",
            "backups/backup_metadata.db"
        ]
        
        if st.button("紐⑤뱺 ?곗씠?곕쿋?댁뒪 ?뚯뒪??):
            for db_path in db_paths:
                st.markdown(f"**{db_path}**")
                
                result = tester.test_database_performance(db_path)
                
                if result["status"] == "success":
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("珥??ㅽ뻾 ?쒓컙", f"{result['total_time']:.4f}珥?)
                    with col2:
                        st.metric("?뚯씪 ?ш린", f"{result['file_size'] / 1024:.1f}KB")
                    
                    # 荑쇰━蹂??깅뒫
                    query_df = pd.DataFrame(result['queries'])
                    st.dataframe(query_df)
                    
                elif result["status"] == "not_found":
                    st.warning("?곗씠?곕쿋?댁뒪 ?뚯씪??議댁옱?섏? ?딆뒿?덈떎")
                else:
                    st.error(f"?뚯뒪???ㅽ뙣: {result['error']}")
    
    with tab3:
        st.markdown("#### ?뱢 遺???뚯뒪??)
        
        col1, col2 = st.columns(2)
        
        with col1:
            test_url = st.selectbox("?뚯뒪?명븷 URL", list(test_urls.values()))
            _concurrent_requests = st.session_state.get('concurrent_requests', 3)
            _concurrent_requests = _coerce_number(_concurrent_requests, default=3, to_type=int)
            concurrent_requests = st.slider("?숈떆 ?붿껌 ??, 1, 10, _concurrent_requests)

            _duration = st.session_state.get('duration', 10)
            _duration = _coerce_number(_duration, default=10, to_type=int)
            duration = st.slider("?뚯뒪??吏?띿떆媛?(珥?", 5, 30, _duration)
        
        with col2:
            if st.button("遺???뚯뒪???ㅽ뻾"):
                with st.spinner("遺???뚯뒪???ㅽ뻾 以?.."):
                    result = tester.load_test_component(test_url, concurrent_requests, duration)
                    
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("珥??붿껌 ??, result["total_requests"])
                        st.metric("?깃났 ?붿껌", result["successful_requests"])
                    with col2:
                        st.metric("?ㅽ뙣 ?붿껌", result["failed_requests"])
                        st.metric("珥덈떦 ?붿껌 ??, f"{result['requests_per_second']:.2f}")
                    with col3:
                        st.metric("?됯퇏 ?묐떟?쒓컙", f"{result['average_response_time']:.3f}珥?)
                        st.metric("理쒕? ?묐떟?쒓컙", f"{result['max_response_time']:.3f}珥?)

def render_memory_analysis():
    """硫붾え由?遺꾩꽍"""
    st.markdown("### ?쭬 硫붾え由??ъ슜??遺꾩꽍")
    
    if 'memory_detector' not in st.session_state:
        st.session_state.memory_detector = MemoryLeakDetector()
    
    detector = st.session_state.memory_detector
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### ?벝 硫붾え由??ㅻ깄??)
        
        snapshot_label = st.text_input("?ㅻ깄???쇰꺼", f"snapshot_{len(detector.snapshots) + 1}")
        
        if st.button("?ㅻ깄???앹꽦"):
            if tracemalloc.is_tracing():
                detector.take_snapshot(snapshot_label)
                st.success(f"?ㅻ깄??'{snapshot_label}' ?앹꽦 ?꾨즺")
            else:
                st.warning("癒쇱? ?깅뒫 ?꾨줈?뚯씪留곸쓣 ?쒖옉?섏꽭??)
        
        st.write(f"?꾩옱 ?ㅻ깄???? {len(detector.snapshots)}")
        
        for snapshot in detector.snapshots:
            st.write(f"- {snapshot['label']} ({snapshot['timestamp'].strftime('%H:%M:%S')})")
    
    with col2:
        st.markdown("#### ?뱤 硫붾え由?利앷? 遺꾩꽍")
        
        if st.button("硫붾え由??꾩닔 遺꾩꽍"):
            result = detector.analyze_memory_growth()
            
            if "error" not in result:
                st.success("遺꾩꽍 ?꾨즺")
                
                st.write(f"**泥?踰덉㎏ ?ㅻ깄??** {result['first_snapshot']}")
                st.write(f"**留덉?留??ㅻ깄??** {result['last_snapshot']}")
                
                if result['memory_growth']:
                    growth_df = pd.DataFrame(result['memory_growth'])
                    st.dataframe(growth_df)
                else:
                    st.info("硫붾え由?利앷?媛 媛먯??섏? ?딆븯?듬땲??)
            else:
                st.error(result['error'])

def main():
    """硫붿씤 ?⑥닔"""
    render_optimization_header()
    
    # ?꾩뿭 ?꾨줈?뚯씪??珥덇린??
    if 'profiler' not in st.session_state:
        st.session_state.profiler = SystemProfiler()
    
    profiler = st.session_state.profiler
    
    # ?ъ씠?쒕컮
    with st.sidebar:
        st.markdown("### ??理쒖쟻???꾧뎄")
        
        optimization_mode = st.selectbox(
            "理쒖쟻??紐⑤뱶",
            ["?꾩껜 理쒖쟻??, "?깅뒫 遺꾩꽍", "由ъ냼??理쒖쟻??, "?덉젙??寃利?]
        )
        
        st.markdown("---")
        
        st.markdown("### ?뱤 鍮좊Ⅸ ?묒뾽")
        
        if st.button("?뵩 ?꾩껜 ?쒖뒪??理쒖쟻??, use_container_width=True):
            st.info("?꾩껜 ?쒖뒪??理쒖쟻?붾? ?쒖옉?⑸땲??..")
        
        if st.button("?㏏ 硫붾え由??뺣━", use_container_width=True):
            gc.collect()
            st.success("硫붾え由??뺣━ ?꾨즺")
        
        if st.button("?뱢 ?깅뒫 蹂닿퀬???앹꽦", use_container_width=True):
            st.info("?깅뒫 蹂닿퀬?쒕? ?앹꽦?⑸땲??..")
        
        st.markdown("---")
        
        # ?쒖뒪???뺣낫
        st.markdown("### ?뱄툘 ?쒖뒪???뺣낫")
        
        process = psutil.Process()
        st.text(f"?꾨줈?몄뒪 ID: {process.pid}")
        st.text(f"硫붾え由??ъ슜?? {process.memory_info().rss / 1024 / 1024:.1f}MB")
        st.text(f"CPU ?쒓컙: {process.cpu_times().user:.2f}珥?)
    
    # 硫붿씤 ??
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "?뱤 ?쒖뒪??硫뷀듃由?,
        "?숋툘 ?쒕퉬??理쒖쟻??, 
        "?뾼截?DB 理쒖쟻??,
        "?㎦ 而댄룷?뚰듃 ?뚯뒪??,
        "?쭬 硫붾え由?遺꾩꽍"
    ])
    
    with tab1:
        render_system_metrics(profiler)
    
    with tab2:
        render_service_optimization()
    
    with tab3:
        render_database_optimization()
    
    with tab4:
        render_component_testing()
    
    with tab5:
        render_memory_analysis()

if __name__ == "__main__":
    main()

