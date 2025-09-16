"""
System Settings UI
?쒖뒪???ㅼ젙??愿由ы븯??Streamlit ?명꽣?섏씠??
"""
import streamlit as st
import sys
import os
import datetime
from pathlib import Path
import time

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

# ?꾨줈?앺듃 猷⑦듃瑜?Python 寃쎈줈??異붽?
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / 'src'))

try:
    from src.settings_manager import SystemSettings
except ImportError:
    from settings_manager import SystemSettings


def render_settings_page():
    """?ㅼ젙 ?섏씠吏 ?뚮뜑留?""
    st.title("?뵩 ?쒖뒪???ㅼ젙")
    
    # ?ㅼ젙 ?몄뒪?댁뒪 ?앹꽦
    if 'settings' not in st.session_state:
        st.session_state.settings = SystemSettings()
    
    settings = st.session_state.settings
    
    # ??쑝濡??ㅼ젙 遺꾨쪟
    tab1, tab2, tab3, tab4 = st.tabs(["?㈉ ?ъ뒪泥댄겕", "?숋툘 ?쒖뒪??, "?뙋 API", "?렓 UI"])
    
    with tab1:
        render_health_check_settings(settings)
    
    with tab2:
        render_system_settings(settings)
    
    with tab3:
        render_api_settings(settings)
    
    with tab4:
        render_ui_settings(settings)
    
    # ???踰꾪듉
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        if st.button("?뮶 ?ㅼ젙 ???, type="primary", use_container_width=True):
            if settings.save_settings():
                st.success("???ㅼ젙???깃났?곸쑝濡???λ릺?덉뒿?덈떎!")
                st.rerun()
            else:
                st.error("???ㅼ젙 ??μ뿉 ?ㅽ뙣?덉뒿?덈떎.")


def render_health_check_settings(settings: SystemSettings):
    """?ъ뒪泥댄겕 ?ㅼ젙 ?뚮뜑留?""
    st.subheader("?㈉ ?ъ뒪泥댄겕 ?ㅼ젙")
    
    # ?ъ뒪泥댄겕 ?쒖꽦??鍮꾪솢?깊솕
    enabled = st.checkbox(
        "?ъ뒪泥댄겕 ?쒖꽦??,
        value=settings.is_health_check_enabled(),
        help="?쒖뒪???곹깭瑜?二쇨린?곸쑝濡??뺤씤?⑸땲??
    )
    settings.set('health_check.enabled', enabled)
    
    if enabled:
        # 泥댄겕 媛꾧꺽 ?ㅼ젙 (遺??⑥쐞濡?蹂寃?
        interval_minutes = st.slider(
            "泥댄겕 媛꾧꺽 (遺?",
            min_value=1,
            max_value=300,
            value=settings.get_health_check_interval_minutes(),
            step=1,
            help="1遺?300遺?踰붿쐞?먯꽌 ?ㅼ젙 媛?ν빀?덈떎"
        )
        settings.set_health_check_interval_minutes(interval_minutes)
        
        # ??꾩븘???ㅼ젙
        _timeout = st.session_state.get('timeout', 30)
        _timeout = _coerce_number(_timeout, default=30, to_type=int)
        timeout = st.slider(
            "?묐떟 ??꾩븘??(珥?",
            min_value=1,
            max_value=30,
            value=_timeout,
            help="?쒕쾭 ?묐떟??湲곕떎由щ뒗 理쒕? ?쒓컙"
        )
        settings.set('health_check.timeout_seconds', timeout)
        
        # ?ъ떆???잛닔
        retry = st.slider(
            "?ъ떆???잛닔",
            min_value=1,
            max_value=10,
            value=settings.get('health_check.retry_attempts', 3),
            help="?ㅽ뙣???ъ떆?꾪븷 ?잛닔"
        )
        settings.set('health_check.retry_attempts', retry)
        
        # 紐⑤땲?곕쭅???ы듃
        st.subheader("紐⑤땲?곕쭅 ?ы듃")
        current_ports = settings.get_monitored_ports()
        
        col1, col2 = st.columns(2)
        with col1:
            api_ports = st.multiselect(
                "API ?ы듃",
                options=[8003, 8005, 8007, 8008, 8009],
                default=[p for p in current_ports if p < 8500],
                help="API ?쒕쾭 ?ы듃??
            )
        
        with col2:
            ui_ports = st.multiselect(
                "UI ?ы듃",
                options=[8500, 8501, 8502, 8503, 8504, 8505, 8510, 8511, 8512, 8513, 8514],
                default=[p for p in current_ports if p >= 8500],
                help="Streamlit UI ?ы듃??
            )
        
        all_ports = sorted(api_ports + ui_ports)
        settings.set('health_check.ports_to_monitor', all_ports)
        
        # ?꾩옱 ?ㅼ젙 誘몃━蹂닿린
        st.info(f"""
        **?꾩옱 ?ㅼ젙:**
        - 泥댄겕 媛꾧꺽: {interval_minutes}遺?({interval_minutes * 60}珥?
        - ??꾩븘?? {timeout}珥? 
        - ?ъ떆?? {retry}??
        - 紐⑤땲?곕쭅 ?ы듃: {len(all_ports)}媛?({', '.join(map(str, all_ports))})
        """)
    else:
        st.warning("?좑툘 ?ъ뒪泥댄겕媛 鍮꾪솢?깊솕?섏뼱 ?덉뒿?덈떎. ?쒖뒪???곹깭 紐⑤땲?곕쭅??以묐떒?⑸땲??")


def render_system_settings(settings: SystemSettings):
    """?쒖뒪???ㅼ젙 ?뚮뜑留?""
    st.subheader("?숋툘 ?쒖뒪???ㅼ젙")
    
    # ?먮룞 ?꾨줈?몄뒪 ?뺣━
    auto_cleanup = st.checkbox(
        "?먮룞 ?꾨줈?몄뒪 ?뺣━",
        value=settings.get('system.auto_cleanup_processes', True),
        help="以묐났 ?꾨줈?몄뒪瑜??먮룞?쇰줈 ?뺣━?⑸땲??
    )
    settings.set('system.auto_cleanup_processes', auto_cleanup)
    
    # 理쒕? 以묐났 ?꾨줈?몄뒪 ??
    max_duplicates = st.slider(
        "理쒕? 以묐났 ?꾨줈?몄뒪 ??,
        min_value=1,
        max_value=5,
        value=settings.get('system.max_duplicate_processes', 2),
        help="?덉슜??理쒕? 以묐났 ?꾨줈?몄뒪 媛쒖닔"
    )
    settings.set('system.max_duplicate_processes', max_duplicates)
    
    # ?꾨줈?몄뒪 ?쒖옉 吏??
    startup_delay = st.slider(
        "?꾨줈?몄뒪 ?쒖옉 吏??(珥?",
        min_value=0,
        max_value=10,
        value=settings.get_process_startup_delay(),
        help="?꾨줈?몄뒪 ?쒖옉 ?ъ씠???湲??쒓컙"
    )
    settings.set('system.process_startup_delay', startup_delay)
    
    # 濡쒓렇 ?덈꺼
    log_level = st.selectbox(
        "濡쒓렇 ?덈꺼",
        options=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
        index=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"].index(
            settings.get('system.log_level', 'INFO')
        ),
        help="?쒖뒪??濡쒓렇???곸꽭 ?뺣룄"
    )
    settings.set('system.log_level', log_level)


def render_api_settings(settings: SystemSettings):
    """API ?ㅼ젙 ?뚮뜑留?""
    st.subheader("?뙋 API ?ㅼ젙")
    
    # CORS ?쒖꽦??
    cors_enabled = st.checkbox(
        "CORS ?쒖꽦??,
        value=settings.get('api.cors_enabled', True),
        help="Cross-Origin Resource Sharing ?덉슜"
    )
    settings.set('api.cors_enabled', cors_enabled)
    
    # ?붿껌 ??꾩븘??
    request_timeout = st.slider(
        "?붿껌 ??꾩븘??(珥?",
        min_value=5,
        max_value=120,
        value=settings.get('api.request_timeout', 30),
        help="API ?붿껌 泥섎━ 理쒕? ?쒓컙"
    )
    settings.set('api.request_timeout', request_timeout)
    
    # 理쒕? ?숈떆 ?붿껌 ??
    _max_requests = st.session_state.get('max_requests', 10)
    _max_requests = _coerce_number(_max_requests, default=10, to_type=int)
    max_requests = st.slider(
        "理쒕? ?숈떆 ?붿껌 ??,
        min_value=1,
        max_value=50,
        value=_max_requests,
        help="?숈떆??泥섎━?????덈뒗 理쒕? ?붿껌 ??
    )
    settings.set('api.max_concurrent_requests', max_requests)


def render_ui_settings(settings: SystemSettings):
    """UI ?ㅼ젙 ?뚮뜑留?""
    st.subheader("?렓 UI ?ㅼ젙")
    
    # 湲곕낯 ?뚮쭏
    theme = st.selectbox(
        "湲곕낯 ?뚮쭏",
        options=["light", "dark"],
        index=["light", "dark"].index(settings.get('ui.default_theme', 'light')),
        help="?명꽣?섏씠???뚮쭏"
    )
    settings.set('ui.default_theme', theme)
    
    # ?뚮쭏 誘몃━蹂닿린
    if theme == "dark":
        st.markdown("""
        <div style="background-color: #0e1117; color: #fafafa; padding: 10px; border-radius: 5px; margin: 10px 0;">
            <h4>?뙔 ?ㅽ겕 ?뚮쭏 誘몃━蹂닿린</h4>
            <p>?대몢??諛곌꼍??諛앹? ?띿뒪?몃줈 ?쒖떆?⑸땲??</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="background-color: #ffffff; color: #262730; padding: 10px; border-radius: 5px; margin: 10px 0; border: 1px solid #e6e6e6;">
            <h4>?截??쇱씠???뚮쭏 誘몃━蹂닿린</h4>
            <p>諛앹? 諛곌꼍???대몢???띿뒪?몃줈 ?쒖떆?⑸땲??</p>
        </div>
        """, unsafe_allow_html=True)
    
    # ?뚮쭏 ?곸슜 踰꾪듉
    if st.button("?렓 ?뚮쭏 利됱떆 ?곸슜", help="?꾩옱 ?섏씠吏???뚮쭏瑜?諛붾줈 ?곸슜?⑸땲??):
        apply_theme_to_page(theme)
        st.success(f"??{theme} ?뚮쭏媛 ?곸슜?섏뿀?듬땲??")
        st.rerun()
    
    # ?먮룞 ?덈줈怨좎묠 媛꾧꺽
    refresh_interval = st.slider(
        "?먮룞 ?덈줈怨좎묠 媛꾧꺽 (珥?",
        min_value=10,
        max_value=300,
        value=settings.get('ui.auto_refresh_interval', 60),
        help="?섏씠吏 ?먮룞 ?덈줈怨좎묠 二쇨린"
    )
    settings.set('ui.auto_refresh_interval', refresh_interval)
    
    # ?붾쾭洹??뺣낫 ?쒖떆
    show_debug = st.checkbox(
        "?붾쾭洹??뺣낫 ?쒖떆",
        value=settings.get('ui.show_debug_info', False),
        help="媛쒕컻?먯슜 ?붾쾭洹??뺣낫瑜??붾㈃???쒖떆"
    )
    settings.set('ui.show_debug_info', show_debug)
    
    # ?붾쾭洹??뺣낫 誘몃━蹂닿린
    if show_debug:
        st.markdown("---")
        st.subheader("?뵇 ?붾쾭洹??뺣낫 誘몃━蹂닿린")
        debug_info = {
            "?꾩옱 ?쒓컙": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "?뚮쭏": theme,
            "?덈줈怨좎묠 媛꾧꺽": f"{refresh_interval}珥?,
            "?ㅼ젙 ?뚯씪 寃쎈줈": str(settings.config_path),
            "Streamlit 踰꾩쟾": st.__version__ if hasattr(st, '__version__') else "?????놁쓬"
        }
        
        for key, value in debug_info.items():
            st.text(f"{key}: {value}")


def apply_theme_to_page(theme: str):
    """?섏씠吏???뚮쭏 ?곸슜"""
    if theme == "dark":
        st.markdown("""
        <style>
        .stApp {
            background-color: #0e1117;
            color: #fafafa;
        }
        .stSidebar {
            background-color: #262730;
        }
        .stSelectbox > div > div {
            background-color: #262730;
            color: #fafafa;
        }
        .stTextInput > div > div > input {
            background-color: #262730;
            color: #fafafa;
        }
        </style>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <style>
        .stApp {
            background-color: #ffffff;
            color: #262730;
        }
        .stSidebar {
            background-color: #f0f2f6;
        }
        </style>
        """, unsafe_allow_html=True)


if __name__ == "__main__":
    st.set_page_config(
        page_title="?쒖뒪???ㅼ젙",
        page_icon="?숋툘",
        layout="wide"
    )
    render_settings_page()

