"""
PassivBot ?쒖뒪??紐⑤땲?곕쭅 ??쒕낫??
System Monitoring Dashboard
"""

import streamlit as st
import json
import time
import subprocess
import threading
from datetime import datetime, timedelta
from pathlib import Path
import psutil
import requests
from system_monitor import SystemMonitor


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

# ?섏씠吏 ?ㅼ젙
st.set_page_config(
    page_title="?쒖뒪??紐⑤땲?곕쭅", 
    page_icon="?뵇",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 紐⑤땲???몄뒪?댁뒪 ?앹꽦 (?몄뀡 ?곹깭?먯꽌 愿由?
if 'monitor' not in st.session_state:
    st.session_state.monitor = SystemMonitor()

with st.sidebar:
    st.markdown("""
    <div style='background: #f1f5f9; padding: 1rem; border-radius: 8px; margin-bottom: 1rem;'>
        <h3 style='color: #1e293b; margin: 0;'>Monitoring Controls</h3>
    </div>
    """, unsafe_allow_html=True)

    # Monitoring control buttons
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Start monitoring", use_container_width=True):
            if not monitor.monitoring:
                monitor.start_monitoring()
                st.success("Monitoring started")
                st.rerun()
            else:
                st.warning("Monitoring is already running")

    with col2:
        if st.button("Stop monitoring", use_container_width=True):
            if monitor.monitoring:
                monitor.stop_monitoring()
                st.success("Monitoring stopped")
                st.rerun()
            else:
                st.warning("Monitoring is not running")

    st.markdown("---")

    st.markdown("### Services")
    if st.button("Start all services", use_container_width=True):
        with st.spinner("Starting services..."):
            monitor.start_all_services()
        st.success("All services started")
        time.sleep(3)
        st.rerun()

    if st.button("Stop all services", use_container_width=True):
        with st.spinner("Stopping services..."):
            monitor.stop_all_services()
        st.success("All services stopped")
        time.sleep(2)
        st.rerun()

    st.markdown("---")

    # Settings
    st.markdown("### Monitoring settings")
    _new_interval = st.session_state.get('new_interval', monitor.check_interval)
    _new_interval = _coerce_number(_new_interval, default=monitor.check_interval, to_type=int)
    new_interval = st.number_input(
        "Check interval (sec)", 
        value=_new_interval, 
        min_value=10, 
        max_value=300, 
        step=10
    )

    _new_max_failures = st.session_state.get('new_max_failures', monitor.max_failures)
    _new_max_failures = _coerce_number(_new_max_failures, default=monitor.max_failures, to_type=int)
    new_max_failures = st.number_input(
        "Max consecutive failures", 
        value=_new_max_failures, 
        min_value=1, 
        max_value=10, 
        step=1
    )

    if st.button("Apply settings"):
        monitor.check_interval = new_interval
        monitor.max_failures = new_max_failures
        st.success("Settings applied")
        "理쒕? ?ㅽ뙣 ?잛닔", 
        value=_new_max_failures, 
        min_value=1, 
        max_value=10, 
        step=1
    )
    
    if st.button("Apply settings"):
        monitor.check_interval = new_interval
        monitor.max_failures = new_max_failures
        st.success("Settings applied")

# 硫붿씤 ??쒕낫??
status = monitor.get_status()

# ?꾩껜 ?곹깭 ?붿빟
col1, col2, col3, col4 = st.columns(4)

with col1:
    monitoring_status = "Running" if status["monitoring"] else "Stopped"
    st.markdown(f"""
    <div style='background: linear-gradient(135deg, #10b981 0%, #059669 100%); padding: 1rem; border-radius: 10px; color: white;'>
    <h3 style='margin: 0; font-size: 1.2rem;'>Monitoring status</h3>
        <p style='margin: 0.5rem 0 0 0; font-size: 1.1rem;'>{monitoring_status}</p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    healthy_services = sum(1 for svc in status["services"].values() if svc["healthy"])
    total_services = len(status["services"])
    st.markdown(f"""
    <div style='background: linear-gradient(135deg, #3b82f6 0%, #1e40af 100%); padding: 1rem; border-radius: 10px; color: white;'>
    <h3 style='margin: 0; font-size: 1.2rem;'>Services</h3>
        <p style='margin: 0.5rem 0 0 0; font-size: 1.1rem;'>{healthy_services}/{total_services} ?뺤긽</p>
    </div>
    """, unsafe_allow_html=True)

with col3:
    cpu_percent = status["system_info"]["cpu_percent"]
    cpu_color = "#ef4444" if cpu_percent > 80 else "#f59e0b" if cpu_percent > 60 else "#10b981"
    st.markdown(f"""
    <div style='background: linear-gradient(135deg, {cpu_color} 0%, {cpu_color}cc 100%); padding: 1rem; border-radius: 10px; color: white;'>
    <h3 style='margin: 0; font-size: 1.2rem;'>CPU usage</h3>
        <p style='margin: 0.5rem 0 0 0; font-size: 1.1rem;'>{cpu_percent:.1f}%</p>
    </div>
    """, unsafe_allow_html=True)

with col4:
    memory_percent = status["system_info"]["memory_percent"]
    memory_color = "#ef4444" if memory_percent > 80 else "#f59e0b" if memory_percent > 60 else "#10b981"
    st.markdown(f"""
    <div style='background: linear-gradient(135deg, {memory_color} 0%, {memory_color}cc 100%); padding: 1rem; border-radius: 10px; color: white;'>
    <h3 style='margin: 0; font-size: 1.2rem;'>Memory usage</h3>
        <p style='margin: 0.5rem 0 0 0; font-size: 1.1rem;'>{memory_percent:.1f}%</p>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ?쒕퉬???곸꽭 ?곹깭
st.markdown("## ?뱤 ?쒕퉬???곸꽭 ?곹깭")

for service_name, service_info in status["services"].items():
    with st.expander(f"?뵩 {service_info['name']} (?ы듃: {service_info['port']})", expanded=not service_info['healthy']):
        col1, col2, col3 = st.columns([2, 2, 1])
        
            with col1:
                # Service health
                if service_info['healthy']:
                    st.success(f"Healthy: {service_info['status']}")
                else:
                    st.error(f"Unhealthy: {service_info['status']}")
            
            # Failure count
            if service_info['failure_count'] > 0:
                st.warning(f"Consecutive failures: {service_info['failure_count']}")
        
        with col2:
            # ??꾩뒪?ы봽 ?뺣낫
            if service_info['last_check']:
                last_check = datetime.fromisoformat(service_info['last_check'])
                st.write(f"**留덉?留?泥댄겕:** {last_check.strftime('%H:%M:%S')}")
            
            if service_info['last_restart']:
                last_restart = datetime.fromisoformat(service_info['last_restart'])
                st.write(f"**留덉?留??ъ떆??** {last_restart.strftime('%H:%M:%S')}")
        
        with col3:
            # 媛쒕퀎 ?쒕퉬???쒖뼱
            col_start, col_stop = st.columns(2)
            
            with col_start:
                if st.button("?윟", key=f"start_{service_name}", help="?쒕퉬???쒖옉"):
                    with st.spinner(f"{service_name} ?쒖옉 以?.."):
                        service = monitor.services[service_name]
                        monitor.start_service(service)
                    st.success(f"{service_name} ?쒖옉??)
                    time.sleep(2)
                    st.rerun()
            
            with col_stop:
                if st.button("?뵶", key=f"stop_{service_name}", help="?쒕퉬??以묒?"):
                    with st.spinner(f"{service_name} 以묒? 以?.."):
                        service = monitor.services[service_name]
                        monitor.kill_service(service)
                    st.success(f"{service_name} 以묒???)
                    time.sleep(2)
                    st.rerun()

# ?몄떆?섑듃 濡쒓렇
st.markdown("## ?뱷 理쒓렐 ?몄떆?섑듃 濡쒓렇")

incident_log_file = Path("logs/incidents.json")
if incident_log_file.exists():
    try:
        with open(incident_log_file, 'r', encoding='utf-8') as f:
            incidents = json.load(f)
        
        if incidents:
            # 理쒓렐 10媛??몄떆?섑듃留??쒖떆
            recent_incidents = incidents[-10:]
            
            for incident in reversed(recent_incidents):
                timestamp = datetime.fromisoformat(incident['timestamp'])
                
                if incident['action'] == "?먮룞 蹂듦뎄 ?깃났":
                    st.success(f"?뵩 {timestamp.strftime('%H:%M:%S')} - {incident['service']}: {incident['action']}")
                elif incident['action'] == "?먮룞 蹂듦뎄 ?ㅽ뙣":
                    st.error(f"??{timestamp.strftime('%H:%M:%S')} - {incident['service']}: {incident['action']}")
                else:
                    st.info(f"?뱄툘 {timestamp.strftime('%H:%M:%S')} - {incident['service']}: {incident['action']}")
                
                with st.expander("?곸꽭 ?뺣낫"):
                    st.text(incident['details'])
        else:
            st.info("?꾩쭅 ?몄떆?섑듃媛 湲곕줉?섏? ?딆븯?듬땲??")
    
    except Exception as e:
        st.error(f"?몄떆?섑듃 濡쒓렇 ?쎄린 ?ㅽ뙣: {e}")
else:
    st.info("?몄떆?섑듃 濡쒓렇 ?뚯씪??議댁옱?섏? ?딆뒿?덈떎.")

# ?먮룞 ?덈줈怨좎묠
st.markdown("---")
col1, col2, col3 = st.columns([1, 1, 1])

with col2:
    auto_refresh = st.checkbox("?봽 ?먮룞 ?덈줈怨좎묠 (10珥?", value=True)

if auto_refresh:
    time.sleep(10)
    st.rerun()

# ?섎룞 ?덈줈怨좎묠 踰꾪듉
if st.button("?봽 吏湲??덈줈怨좎묠", use_container_width=True):
    st.rerun()

# ?명꽣
st.markdown("---")
st.markdown("""
<div style='background: #f8fafc; padding: 2rem; border-radius: 10px; text-align: center; margin-top: 2rem;'>
    <h4 style='margin: 0; color: #1e293b;'>?뵇 ?쒖뒪??紐⑤땲?곕쭅 ?쇳꽣</h4>
    <p style='margin: 0.5rem 0 0 0; color: #64748b;'>PassivBot ?먮룞 蹂듦뎄 ?쒖뒪??v1.0</p>
    <p style='margin: 0.5rem 0 0 0; color: #94a3b8; font-size: 0.9rem;'>24/7 臾댁쨷???쒕퉬??蹂댁옣</p>
</div>
""", unsafe_allow_html=True)

