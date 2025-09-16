"""
?듯빀 PassivBot ??쒕낫??
Integrated PassivBot Dashboard
?ㅼ슜?곸씠怨??⑥쑉?곸씤 ?ъ슜???명꽣?섏씠??
"""

import streamlit as st
import json
import os
import datetime
import time
import subprocess
from pathlib import Path
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import requests
from typing import Dict, List, Any, Optional
from ui.port_manager import get_port_manager
import logging
import streamlit.components.v1 as components

# ?섏씠吏 ?ㅼ젙
st.set_page_config(
    page_title="PassivBot ?듯빀 ??쒕낫??, 
    page_icon="??",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 濡쒓퉭 ?ㅼ젙
# logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ?꾩뿭 ?ㅽ????ㅼ젙
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 15px;
        margin-bottom: 2rem;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
        text-align: center;
    }
    
    .status-card {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
        border-left: 4px solid;
        margin-bottom: 1rem;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    
    .status-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.15);
    }
    
    .status-green { border-left-color: #10b981; }
    .status-yellow { border-left-color: #f59e0b; }
    .status-red { border-left-color: #ef4444; }
    .status-blue { border-left-color: #3b82f6; }
    
    .metric-card {
        background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
        padding: 1rem;
        border-radius: 8px;
        text-align: center;
        border: 1px solid #e2e8f0;
    }
    
    .quick-action-btn {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.75rem 1.5rem;
        border-radius: 8px;
        font-weight: 600;
        cursor: pointer;
        transition: transform 0.2s ease;
        width: 100%;
        margin-bottom: 0.5rem;
    }
    
    .quick-action-btn:hover {
        transform: translateY(-1px);
    }
    
    .sidebar-section {
        background: #f8fafc;
        padding: 1rem;
        border-radius: 8px;
        margin-bottom: 1rem;
        border: 1px solid #e2e8f0;
    }
    
    .nav-button {
        background: white;
        border: 1px solid #e2e8f0;
        color: #374151;
        padding: 0.75rem 1rem;
        border-radius: 6px;
        width: 100%;
        text-align: left;
        margin-bottom: 0.25rem;
        cursor: pointer;
        transition: all 0.2s ease;
    }
    
    .nav-button:hover {
        background: #f3f4f6;
        border-color: #d1d5db;
        transform: translateX(2px);
    }
    
    .nav-button.active {
        background: #667eea;
        color: white;
        border-color: #667eea;
    }
    
    .alert-banner {
        background: #fef3cd;
        border: 1px solid #facc15;
        color: #92400e;
        padding: 1rem;
        border-radius: 8px;
        margin-bottom: 1rem;
    }
    
    .success-banner {
        background: #dcfce7;
        border: 1px solid #22c55e;
        color: #15803d;
        padding: 1rem;
        border-radius: 8px;
        margin-bottom: 1rem;
    }
    
    .error-banner {
        background: #fee2e2;
        border: 1px solid #ef4444;
        color: #dc2626;
        padding: 1rem;
        border-radius: 8px;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

class DashboardManager:
    """??쒕낫??愿由??대옒??""
    
    def __init__(self):
        self.service_ports = {
            'main_ui': 8501,
            'investment_config': 8523,
            'advanced_settings': 8550,
            'safety_system': 8551,
            'monitoring': 8540,
            'symbol_manager': 8531,
            'api_server': 8003,
            'backtest_server': 8002
        }
        
        self.service_status = {}
        self.last_check = None
        self.performance_data = []
        
    def check_service_status(self, port: int) -> bool:
        """?쒕퉬???곹깭 ?뺤씤"""
        try:
            response = requests.get(f"http://localhost:{port}/", timeout=3)
            return response.status_code == 200
        except:
            return False
    
    def get_all_service_status(self) -> Dict[str, bool]:
        """紐⑤뱺 ?쒕퉬???곹깭 ?뺤씤"""
        status = {}
        for service, port in self.service_ports.items():
            status[service] = self.check_service_status(port)
        
        self.service_status = status
        self.last_check = datetime.datetime.now()
        return status
    
    def get_service_info(self) -> Dict[str, Dict]:
        """?쒕퉬???뺣낫 諛섑솚"""
        return {
            'main_ui': {
                'name': '硫붿씤 ??쒕낫??,
                'description': '?듯빀 ?쒖뼱 ?쇳꽣',
                'icon': '?룧',
                'port': self.service_ports['main_ui']
            },
            'investment_config': {
                'name': '?ъ옄?ㅼ젙 愿由?,
                'description': '?ъ옄 ?꾨왂 ?ㅼ젙',
                'icon': '?뮳',
                'port': self.service_ports['investment_config']
            },
            'advanced_settings': {
                'name': '怨좉툒 ?ㅼ젙',
                'description': '?꾨Ц媛 ?ㅼ젙 ?꾧뎄',
                'icon': '?숋툘',
                'port': self.service_ports['advanced_settings']
            },
            'safety_system': {
                'name': '?덉쟾?μ튂 ?쇳꽣',
                'description': '湲덉쟾???먯떎 諛⑹?',
                'icon': '?썳截?,
                'port': self.service_ports['safety_system']
            },
            'monitoring': {
                'name': '?쒖뒪??紐⑤땲?곕쭅',
                'description': '?ㅼ떆媛??곹깭 媛먯떆',
                'icon': '?뱻',
                'port': self.service_ports['monitoring']
            },
            'symbol_manager': {
                'name': '?щ낵 愿由?,
                'description': '嫄곕옒 ?щ낵 ?ㅼ젙',
                'icon': '?뱤',
                'port': self.service_ports['symbol_manager']
            },
            'api_server': {
                'name': 'API ?쒕쾭',
                'description': '諛깆뿏??API',
                'icon': '?뵆',
                'port': self.service_ports['api_server']
            },
            'backtest_server': {
                'name': '諛깊뀒?ㅽ듃 ?쒕쾭',
                'description': '?꾨왂 諛깊뀒?ㅽ똿',
                'icon': '?㎦',
                'port': self.service_ports['backtest_server']
            }
        }
    
    def start_service(self, service_name: str) -> bool:
        """?쒕퉬???쒖옉: PortManager???꾩엫?⑸땲??"""
        try:
            pm = get_port_manager()
            ok, msg, port = pm.start_service(service_name)
            if ok:
                logger.info(f"??쒕낫?? ?쒕퉬???쒖옉 ?깃났: {service_name} -> {msg}")
                time.sleep(1)
                return True
            else:
                logger.error(f"??쒕낫?? ?쒕퉬???쒖옉 ?ㅽ뙣: {service_name} -> {msg}")
                return False
        except Exception as e:
            logger.error(f"?쒕퉬???쒖옉 ?ㅽ뙣 ({service_name}): {e}")
            return False
    
    def get_system_metrics(self) -> Dict[str, Any]:
        """?쒖뒪??硫뷀듃由??섏쭛"""
        try:
            import psutil
            
            # ?쒖뒪??由ъ냼??
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            # ?ㅽ듃?뚰겕
            network = psutil.net_io_counters()
            
            # ?꾨줈?몄뒪 ?뺣낫
            python_processes = [p for p in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']) 
                              if 'python' in p.info['name'].lower()]
            
            return {
                'timestamp': datetime.datetime.now(),
                'cpu_percent': cpu_percent,
                'memory_percent': memory.percent,
                'disk_percent': disk.percent,
                'network_sent': network.bytes_sent,
                'network_recv': network.bytes_recv,
                'python_processes': len(python_processes),
                'total_processes': len(psutil.pids())
            }
            
        except Exception as e:
            logger.error(f"硫뷀듃由??섏쭛 ?ㅽ뙣: {e}")
            return {}

def render_main_header():
    """硫붿씤 ?ㅻ뜑 ?뚮뜑留?""
    st.markdown("""
    <div class='main-header'>
        <h1 style='color: white; margin: 0; font-size: 3rem;'>?? PassivBot ?듯빀 ??쒕낫??/h1>
        <p style='color: #e0e7ff; margin: 0.5rem 0 0 0; font-size: 1.3rem;'>
            AI 湲곕컲 ?먮룞???몃젅?대뵫 ?쒖뒪???듯빀 ?쒖뼱?쇳꽣
        </p>
        <p style='color: #bfdbfe; margin: 0.5rem 0 0 0; font-size: 1rem;'>
            ?ㅼ떆媛?紐⑤땲?곕쭅 ??怨좉툒 ?ㅼ젙 ???덉쟾?μ튂 ???ъ옄 愿由?
        </p>
    </div>
    """, unsafe_allow_html=True)

def render_service_status_dashboard(dashboard_manager: DashboardManager):
    """?쒕퉬???곹깭 ??쒕낫???뚮뜑留?""
    st.markdown("## ?뵇 ?쒖뒪???쒕퉬???곹깭")
    
    # ?쒕퉬???곹깭 ?뺤씤
    service_status = dashboard_manager.get_all_service_status()
    service_info = dashboard_manager.get_service_info()
    
    # ?꾩껜 ?곹깭 ?붿빟
    total_services = len(service_status)
    running_services = sum(service_status.values())
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class='metric-card'>
            <h3 style='margin: 0; color: #10b981;'>{running_services}/{total_services}</h3>
            <p style='margin: 0; color: #6b7280;'>?ㅽ뻾 以묒씤 ?쒕퉬??/p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        system_status = "?뺤긽" if running_services >= total_services * 0.7 else "二쇱쓽" if running_services >= total_services * 0.5 else "?꾪뿕"
        status_color = "#10b981" if system_status == "?뺤긽" else "#f59e0b" if system_status == "二쇱쓽" else "#ef4444"
        st.markdown(f"""
        <div class='metric-card'>
            <h3 style='margin: 0; color: {status_color};'>{system_status}</h3>
            <p style='margin: 0; color: #6b7280;'>?쒖뒪???곹깭</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        last_check = dashboard_manager.last_check
        check_time = last_check.strftime("%H:%M:%S") if last_check else "?뺤씤 ?덈맖"
        st.markdown(f"""
        <div class='metric-card'>
            <h3 style='margin: 0; color: #3b82f6;'>{check_time}</h3>
            <p style='margin: 0; color: #6b7280;'>留덉?留??뺤씤</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        if st.button("?봽 ?곹깭 ?덈줈怨좎묠", use_container_width=True):
            st.rerun()
    
    # ?쒕퉬?ㅻ퀎 ?곹깭 移대뱶
    st.markdown("### ?뱥 ?쒕퉬?ㅻ퀎 ?곹깭")
    
    cols = st.columns(3)
    for i, (service_key, is_running) in enumerate(service_status.items()):
        with cols[i % 3]:
            info = service_info[service_key]
            
            status_class = "status-green" if is_running else "status-red"
            status_text = "?윟 ?ㅽ뻾 以? if is_running else "?뵶 以묒???
            
            st.markdown(f"""
            <div class='status-card {status_class}'>
                <div style='display: flex; justify-content: space-between; align-items: center;'>
                    <div>
                        <h4 style='margin: 0; color: #1e293b;'>{info['icon']} {info['name']}</h4>
                        <p style='margin: 0.25rem 0 0 0; color: #6b7280; font-size: 0.9rem;'>{info['description']}</p>
                        <p style='margin: 0.25rem 0 0 0; color: #9ca3af; font-size: 0.8rem;'>Port: {info['port']}</p>
                    </div>
                    <div style='text-align: right;'>
                        <span style='font-weight: 600;'>{status_text}</span>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # ?쒕퉬???쒖뼱 踰꾪듉
            col_start, col_open = st.columns(2)
            
            with col_start:
                if not is_running and st.button(f"?띰툘 ?쒖옉", key=f"start_{service_key}", use_container_width=True):
                    if dashboard_manager.start_service(service_key):
                        st.success(f"{info['name']} ?쒖옉??")
                        time.sleep(1)
                        st.rerun()
                    else:
                        st.error("?쒖옉 ?ㅽ뙣!")
            
            with col_open:
                if is_running and st.button(f"?뵕 ?닿린", key=f"open_{service_key}", use_container_width=True):
                    url = f"http://localhost:{info['port']}"
                    # navigate in the same tab/window
                    components.html(f"<script>window.open('{url}', '_self')</script>", height=0)

def render_quick_actions(dashboard_manager: DashboardManager):
    """鍮좊Ⅸ ?≪뀡 ?뚮뜑留?""
    st.markdown("## ??鍮좊Ⅸ ?≪뀡")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("?? 紐⑤뱺 ?쒕퉬???쒖옉", use_container_width=True, type="primary"):
            with st.spinner("?쒕퉬?ㅻ뱾???쒖옉?섍퀬 ?덉뒿?덈떎..."):
                services_to_start = ['investment_config', 'advanced_settings', 'safety_system', 'monitoring']
                
                for service in services_to_start:
                    dashboard_manager.start_service(service)
                    time.sleep(2)
                
                st.success("二쇱슂 ?쒕퉬?ㅻ뱾???쒖옉?섏뿀?듬땲??")
                time.sleep(1)
                st.rerun()
    
    with col2:
        if st.button("?썳截??덉쟾?μ튂 ?뺤씤", use_container_width=True):
            # ?덉쟾?μ튂 ?쒖뒪???곹깭 ?뺤씤
            safety_running = dashboard_manager.check_service_status(8551)
            if safety_running:
                st.success("?덉쟾?μ튂 ?쒖뒪?쒖씠 ?뺤긽 ?묐룞 以묒엯?덈떎!")
            else:
                st.warning("?덉쟾?μ튂 ?쒖뒪?쒖씠 ?ㅽ뻾?섏? ?딆븯?듬땲??")
                if st.button("?덉쟾?μ튂 ?쒖뒪???쒖옉"):
                    dashboard_manager.start_service('safety_system')
    
    with col3:
        if st.button("?뱤 ?ъ옄?ㅼ젙 ?닿린", use_container_width=True):
            config_running = dashboard_manager.check_service_status(8523)
            if config_running:
                components.html("<script>window.open('http://localhost:8523', '_self')</script>", height=0)
            else:
                if st.button("?ъ옄?ㅼ젙 ?쒖뒪???쒖옉"):
                    dashboard_manager.start_service('investment_config')
    
    with col4:
        if st.button("?뵇 紐⑤땲?곕쭅 ?닿린", use_container_width=True):
            monitoring_running = dashboard_manager.check_service_status(8540)
            if monitoring_running:
                components.html("<script>window.open('http://localhost:8540', '_self')</script>", height=0)
            else:
                if st.button("紐⑤땲?곕쭅 ?쒖뒪???쒖옉"):
                    dashboard_manager.start_service('monitoring')

def render_system_performance(dashboard_manager: DashboardManager):
    """?쒖뒪???깅뒫 ?뚮뜑留?""
    st.markdown("## ?뱢 ?쒖뒪???깅뒫 紐⑤땲?곕쭅")
    
    # ?꾩옱 硫뷀듃由??섏쭛
    metrics = dashboard_manager.get_system_metrics()
    
    if metrics:
        # ?깅뒫 硫뷀듃由?移대뱶
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            cpu_color = "#ef4444" if metrics['cpu_percent'] > 80 else "#f59e0b" if metrics['cpu_percent'] > 60 else "#10b981"
            st.markdown(f"""
            <div class='metric-card'>
                <h3 style='margin: 0; color: {cpu_color};'>{metrics['cpu_percent']:.1f}%</h3>
                <p style='margin: 0; color: #6b7280;'>CPU ?ъ슜瑜?/p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            mem_color = "#ef4444" if metrics['memory_percent'] > 85 else "#f59e0b" if metrics['memory_percent'] > 70 else "#10b981"
            st.markdown(f"""
            <div class='metric-card'>
                <h3 style='margin: 0; color: {mem_color};'>{metrics['memory_percent']:.1f}%</h3>
                <p style='margin: 0; color: #6b7280;'>硫붾え由??ъ슜瑜?/p>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
            <div class='metric-card'>
                <h3 style='margin: 0; color: #3b82f6;'>{metrics['python_processes']}</h3>
                <p style='margin: 0; color: #6b7280;'>Python ?꾨줈?몄뒪</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            disk_color = "#ef4444" if metrics['disk_percent'] > 90 else "#f59e0b" if metrics['disk_percent'] > 75 else "#10b981"
            st.markdown(f"""
            <div class='metric-card'>
                <h3 style='margin: 0; color: {disk_color};'>{metrics['disk_percent']:.1f}%</h3>
                <p style='margin: 0; color: #6b7280;'>?붿뒪???ъ슜瑜?/p>
            </div>
            """, unsafe_allow_html=True)
        
        # ?깅뒫 ?덉뒪?좊━??異붽?
        dashboard_manager.performance_data.append(metrics)
        
        # ?덉뒪?좊━ ?쒗븳 (理쒓렐 50媛?
        if len(dashboard_manager.performance_data) > 50:
            dashboard_manager.performance_data = dashboard_manager.performance_data[-50:]
        
        # ?깅뒫 李⑦듃
        if len(dashboard_manager.performance_data) > 1:
            st.markdown("### ?뱤 ?ㅼ떆媛??깅뒫 李⑦듃")
            
            # ?곗씠??以鍮?
            timestamps = [d['timestamp'] for d in dashboard_manager.performance_data]
            cpu_data = [d['cpu_percent'] for d in dashboard_manager.performance_data]
            memory_data = [d['memory_percent'] for d in dashboard_manager.performance_data]
            
            # 李⑦듃 ?앹꽦
            fig = make_subplots(
                rows=1, cols=2,
                subplot_titles=('CPU ?ъ슜瑜?(%)', '硫붾え由??ъ슜瑜?(%)'),
                specs=[[{"secondary_y": False}, {"secondary_y": False}]]
            )
            
            # CPU 李⑦듃
            fig.add_trace(
                go.Scatter(
                    x=timestamps, 
                    y=cpu_data, 
                    name='CPU %', 
                    line=dict(color='#3b82f6', width=2),
                    fill='tonexty'
                ),
                row=1, col=1
            )
            
            # 硫붾え由?李⑦듃  
            fig.add_trace(
                go.Scatter(
                    x=timestamps, 
                    y=memory_data, 
                    name='Memory %', 
                    line=dict(color='#ef4444', width=2),
                    fill='tonexty'
                ),
                row=1, col=2
            )
            
            fig.update_layout(
                height=300,
                showlegend=False,
                margin=dict(l=0, r=0, t=30, b=0)
            )
            
            st.plotly_chart(fig, use_container_width=True)

def render_navigation_sidebar():
    """?ㅻ퉬寃뚯씠???ъ씠?쒕컮 ?뚮뜑留?""
    with st.sidebar:
        st.markdown("""
        <div class='sidebar-section'>
            <h3 style='margin: 0; color: #1e293b;'>?? PassivBot ?쒖뼱?쇳꽣</h3>
            <p style='margin: 0.5rem 0 0 0; color: #6b7280; font-size: 0.9rem;'>?듯빀 ?쒖뒪??愿由?/p>
        </div>
        """, unsafe_allow_html=True)
        
        # 二쇱슂 ?쒖뒪??留곹겕
        st.markdown("### ?뵕 二쇱슂 ?쒖뒪??)
        
        system_links = [
            ("?뮳 ?ъ옄?ㅼ젙 愿由?, "http://localhost:8523", "?ъ옄 ?꾨왂 諛??ы듃?대━???ㅼ젙"),
            ("?숋툘 怨좉툒 ?ㅼ젙", "http://localhost:8550", "?꾨Ц媛湲??뚭퀬由ъ쬁 ?ㅼ젙"),
            ("?썳截??덉쟾?μ튂 ?쇳꽣", "http://localhost:8551", "湲덉쟾???먯떎 諛⑹? ?쒖뒪??),
            ("?뱻 ?쒖뒪??紐⑤땲?곕쭅", "http://localhost:8540", "?ㅼ떆媛??곹깭 媛먯떆"),
            ("?뱤 ?щ낵 愿由?, "http://localhost:8531", "嫄곕옒 ?щ낵 ?ㅼ젙")
        ]
        
        for name, url, description in system_links:
            if st.button(name, use_container_width=True):
                st.markdown(f"[{name} ?닿린]({url})")
            st.caption(description)
            st.markdown("---")
        
        # ?쒖뒪???뺣낫
        st.markdown("### ?뱄툘 ?쒖뒪???뺣낫")
        
        info_data = {
            "?쒖뒪???쒓컙": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "Python 踰꾩쟾": "3.11+",
            "Streamlit 踰꾩쟾": st.__version__,
            "?ㅽ뻾 紐⑤뱶": "媛쒕컻"
        }
        
        for key, value in info_data.items():
            st.text(f"{key}: {value}")
        
        # 湲닿툒 ?≪뀡
        st.markdown("### ?슚 湲닿툒 ?≪뀡")
        
        if st.button("?썞 紐⑤뱺 ?쒕퉬??以묒?", type="secondary", use_container_width=True):
            if st.confirm("紐⑤뱺 ?쒕퉬?ㅻ? 以묒??섏떆寃좎뒿?덇퉴?"):
                # TODO: 紐⑤뱺 ?쒕퉬??以묒? 濡쒖쭅
                st.warning("?쒕퉬??以묒? 湲곕뒫? 媛쒕컻 以묒엯?덈떎.")
        
        if st.button("?봽 ?쒖뒪???ъ떆??, type="secondary", use_container_width=True):
            if st.confirm("?쒖뒪?쒖쓣 ?ъ떆?묓븯?쒓쿋?듬땲源?"):
                # TODO: ?쒖뒪???ъ떆??濡쒖쭅
                st.warning("?쒖뒪???ъ떆??湲곕뒫? 媛쒕컻 以묒엯?덈떎.")

def render_alerts_and_notifications():
    """?뚮┝ 諛?怨듭??ы빆 ?뚮뜑留?""
    st.markdown("## ?뱼 ?뚮┝ 諛?怨듭??ы빆")
    
    # ?쒖뒪???뚮┝
    alerts = [
        {
            "type": "success",
            "title": "?쒖뒪???뺤긽 ?댁쁺",
            "message": "紐⑤뱺 ?듭떖 ?쒕퉬?ㅺ? ?뺤긽?곸쑝濡??묐룞?섍퀬 ?덉뒿?덈떎.",
            "timestamp": datetime.datetime.now() - datetime.timedelta(minutes=5)
        },
        {
            "type": "warning", 
            "title": "?뺢린 諛깆뾽 沅뚯옣",
            "message": "?ㅼ젙 ?뚯씪???뺢린?곸씤 諛깆뾽??沅뚯옣?⑸땲??",
            "timestamp": datetime.datetime.now() - datetime.timedelta(hours=1)
        },
        {
            "type": "info",
            "title": "?덈줈??湲곕뒫 ?낅뜲?댄듃",
            "message": "怨좉툒 ?ㅼ젙 諛??덉쟾?μ튂 ?쒖뒪?쒖씠 異붽??섏뿀?듬땲??",
            "timestamp": datetime.datetime.now() - datetime.timedelta(hours=2)
        }
    ]
    
    for alert in alerts:
        if alert["type"] == "success":
            st.success(f"??**{alert['title']}** - {alert['message']}")
        elif alert["type"] == "warning":
            st.warning(f"?좑툘 **{alert['title']}** - {alert['message']}")
        elif alert["type"] == "info":
            st.info(f"?뱄툘 **{alert['title']}** - {alert['message']}")
        
        st.caption(f"?뱟 {alert['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}")

def render_recent_activity():
    """理쒓렐 ?쒕룞 ?뚮뜑留?""
    st.markdown("## ?뱷 理쒓렐 ?쒕룞")
    
    # ?꾩떆 ?쒕룞 ?곗씠??
    activities = [
        {
            "time": datetime.datetime.now() - datetime.timedelta(minutes=2),
            "action": "?ъ옄?ㅼ젙 ?섏젙",
            "details": "BTC ?ъ????ш린 議곗젙: $5000 ??$7000",
            "status": "?꾨즺"
        },
        {
            "time": datetime.datetime.now() - datetime.timedelta(minutes=15),
            "action": "?쒖뒪??紐⑤땲?곕쭅 ?쒖옉",
            "details": "?ㅼ떆媛?紐⑤땲?곕쭅 ?쒕퉬???쒖꽦??,
            "status": "?꾨즺"
        },
        {
            "time": datetime.datetime.now() - datetime.timedelta(hours=1),
            "action": "?덉쟾?μ튂 ?낅뜲?댄듃",
            "details": "?쇱씪 ?먯떎 ?쒕룄 ?ㅼ젙: $1000",
            "status": "?꾨즺"
        },
        {
            "time": datetime.datetime.now() - datetime.timedelta(hours=2),
            "action": "諛깆뾽 ?앹꽦",
            "details": "?ㅼ젙 ?뚯씪 ?먮룞 諛깆뾽 ?앹꽦",
            "status": "?꾨즺"
        }
    ]
    
    for activity in activities:
        col1, col2, col3 = st.columns([2, 4, 1])
        
        with col1:
            st.caption(activity["time"].strftime("%H:%M:%S"))
        
        with col2:
            st.write(f"**{activity['action']}**")
            st.caption(activity["details"])
        
        with col3:
            if activity["status"] == "?꾨즺":
                st.success("??)
            else:
                st.warning("??)

def main():
    """硫붿씤 ?⑥닔"""
    # ??쒕낫??留ㅻ땲? 珥덇린??
    if 'dashboard_manager' not in st.session_state:
        st.session_state.dashboard_manager = DashboardManager()
    
    dashboard_manager = st.session_state.dashboard_manager
    
    # ?ㅻ뜑 ?뚮뜑留?
    render_main_header()
    
    # ?ㅻ퉬寃뚯씠???ъ씠?쒕컮
    render_navigation_sidebar()
    
    # 硫붿씤 ??쒕낫????
    tab1, tab2, tab3, tab4 = st.tabs([
        "?룧 ??쒕낫??,
        "?뵇 ?쒕퉬???곹깭", 
        "?뱢 ?쒖뒪???깅뒫",
        "?뱥 ?쒕룞 濡쒓렇"
    ])
    
    with tab1:
        # 鍮좊Ⅸ ?≪뀡
        render_quick_actions(dashboard_manager)
        
        st.markdown("---")
        
        # ?뚮┝ 諛?怨듭??ы빆
        render_alerts_and_notifications()
    
    with tab2:
        render_service_status_dashboard(dashboard_manager)
    
    with tab3:
        render_system_performance(dashboard_manager)
    
    with tab4:
        render_recent_activity()
    
    # ?먮룞 ?덈줈怨좎묠 (30珥덈쭏??
    if st.checkbox("?봽 ?먮룞 ?덈줈怨좎묠 (30珥?", value=False):
        time.sleep(30)
        st.rerun()

if __name__ == "__main__":
    main()

