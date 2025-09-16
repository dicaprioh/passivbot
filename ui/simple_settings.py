"""
Simple Settings UI - 媛꾨떒???ㅼ젙 ?명꽣?섏씠??
"""
import streamlit as st
import json
import os
from pathlib import Path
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

st.set_page_config(
    page_title="PassivBot ?ㅼ젙",
    page_icon="?숋툘",
    layout="wide",
)

st.title("?숋툘 PassivBot ?쒖뒪???ㅼ젙")

# ?ㅼ젙 ?뚯씪 寃쎈줈
config_path = Path("configs/system_settings.json")

def load_settings():
    """?ㅼ젙 ?뚯씪 濡쒕뱶"""
    try:
        if config_path.exists():
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            return get_default_settings()
    except Exception as e:
        st.error(f"?ㅼ젙 濡쒕뱶 ?ㅻ쪟: {e}")
        return get_default_settings()

def get_default_settings():
    """湲곕낯 ?ㅼ젙"""
    return {
        "health_check": {
            "enabled": True,
            "interval_minutes": 5,
            "timeout_seconds": 5,
            "retry_attempts": 3,
            "ports_to_monitor": [8003, 8007, 8009, 8520, 8521]
        },
        "system": {
            "auto_cleanup_processes": True,
            "max_duplicate_processes": 2,
            "process_startup_delay": 2,
            "log_level": "INFO"
        },
        "ui": {
            "default_theme": "light",
            "auto_refresh_interval": 60,
            "show_debug_info": False
        }
    }

def save_settings(settings):
    """?ㅼ젙 ???""
    try:
        config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(settings, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        st.error(f"?ㅼ젙 ????ㅻ쪟: {e}")
        return False

# ?ㅼ젙 濡쒕뱶
if 'settings' not in st.session_state:
    st.session_state.settings = load_settings()

settings = st.session_state.settings

# ???앹꽦
tab1, tab2, tab3 = st.tabs(["?㈉ ?ъ뒪泥댄겕", "?숋툘 ?쒖뒪??, "?렓 UI"])

with tab1:
    st.subheader("?㈉ ?ъ뒪泥댄겕 ?ㅼ젙")
    
    # ?ъ뒪泥댄겕 ?쒖꽦??
    enabled = st.checkbox(
        "?ъ뒪泥댄겕 ?쒖꽦??,
        value=settings["health_check"]["enabled"],
        help="?쒖뒪???곹깭瑜?二쇨린?곸쑝濡??뺤씤?⑸땲??
    )
    settings["health_check"]["enabled"] = enabled
    
    if enabled:
        # 泥댄겕 媛꾧꺽 (遺?
        interval = st.slider(
            "泥댄겕 媛꾧꺽 (遺?",
            min_value=1,
            max_value=300,
            value=settings["health_check"]["interval_minutes"],
            help="1遺?300遺?踰붿쐞?먯꽌 ?ㅼ젙 媛??
        )
        settings["health_check"]["interval_minutes"] = interval
        
        # ??꾩븘??
        timeout = st.slider(
            "?묐떟 ??꾩븘??(珥?",
            min_value=1,
            max_value=30,
            value=settings["health_check"]["timeout_seconds"]
        )
        settings["health_check"]["timeout_seconds"] = timeout
        
        # ?ъ떆???잛닔
        retry = st.slider(
            "?ъ떆???잛닔",
            min_value=1,
            max_value=10,
            value=settings["health_check"]["retry_attempts"]
        )
        settings["health_check"]["retry_attempts"] = retry
        
        # 紐⑤땲?곕쭅 ?ы듃
        st.subheader("紐⑤땲?곕쭅 ?ы듃")
        ports_text = st.text_input(
            "?ы듃 紐⑸줉 (?쇳몴濡?援щ텇)",
            value=", ".join(map(str, settings["health_check"]["ports_to_monitor"])),
            help="?? 8003, 8007, 8009, 8520"
        )
        
        try:
            ports = [int(p.strip()) for p in ports_text.split(",") if p.strip()]
            settings["health_check"]["ports_to_monitor"] = ports
        except ValueError:
            st.error("?ы듃 踰덊샇???レ옄濡??낅젰?댁＜?몄슂")
        
        # ?꾩옱 ?ㅼ젙 ?쒖떆
        st.info(f"""
        **?꾩옱 ?ㅼ젙:**
        - 泥댄겕 媛꾧꺽: {interval}遺?({interval * 60}珥?
        - ??꾩븘?? {timeout}珥?
        - ?ъ떆?? {retry}??
        - 紐⑤땲?곕쭅 ?ы듃: {len(settings["health_check"]["ports_to_monitor"])}媛?
        """)

with tab2:
    st.subheader("?숋툘 ?쒖뒪???ㅼ젙")
    
    # ?먮룞 ?꾨줈?몄뒪 ?뺣━
    auto_cleanup = st.checkbox(
        "?먮룞 ?꾨줈?몄뒪 ?뺣━",
        value=settings["system"]["auto_cleanup_processes"]
    )
    settings["system"]["auto_cleanup_processes"] = auto_cleanup
    
    # 理쒕? 以묐났 ?꾨줈?몄뒪
    max_duplicates = st.slider(
        "理쒕? 以묐났 ?꾨줈?몄뒪 ??,
        min_value=1,
        max_value=5,
        value=settings["system"]["max_duplicate_processes"],
        help="媛숈? ?쒕퉬?ㅻ? ?숈떆???ㅽ뻾?????덈뒗 理쒕? 媛쒖닔?낅땲?? ?? 2濡??ㅼ젙?섎㈃ 諛깊뀒?ㅽ듃 ?쒕쾭 2媛쒓퉴吏 ?숈떆 ?ㅽ뻾 ?덉슜"
    )
    settings["system"]["max_duplicate_processes"] = max_duplicates
    
    # ?ㅻ챸 異붽?
    st.info(f"""
    **理쒕?以묐났 ?꾨줈?몄뒪 ??= {max_duplicates}媛?*
    
    ?뮕 **?섎?**: 媛숈? ?쒕퉬?ㅼ쓽 ?몄뒪?댁뒪瑜?理쒕? {max_duplicates}媛쒓퉴吏 ?숈떆 ?ㅽ뻾 ?덉슜
    
    **?덉떆 ?쒕굹由ъ삤:**
    - 諛깊뀒?ㅽ듃 ?쒕쾭 {max_duplicates}媛쒕줈 蹂묐젹 諛깊뀒?ㅽ듃 ?ㅽ뻾
    - A/B ?뚯뒪?? ?ㅻⅨ ?ㅼ젙?쇰줈 ?숈떆 ?뚯뒪??
    - 遺??遺꾩궛: ?붿껌???щ윭 ?쒕쾭濡?遺꾩궛 泥섎━
    
    **?ъ뒪泥댄겕???愿怨?**
    - ???ъ뒪泥댄겕 ?듦낵???뺤긽 ?꾨줈?몄뒪??蹂댄샇??
    - ??鍮꾩젙???꾨줈?몄뒪???곗꽑?곸쑝濡?醫낅즺??
    - ?뽳툘 {max_duplicates}媛?珥덇낵 ?쒖뿉留??먮룞 ?뺣━??
    """)
    
    if max_duplicates == 1:
        st.warning("?좑툘 以묐났 ?덉슜 ?덊븿: 媛숈? ?쒕퉬?ㅻ뒗 1媛쒕쭔 ?ㅽ뻾?⑸땲??)
    elif max_duplicates >= 3:
        st.warning("?좑툘 ?믪? 以묐났 ?덉슜: ?쒖뒪??由ъ냼???ъ슜?됱씠 利앷??????덉뒿?덈떎")
    
    # ?꾨줈?몄뒪 ?쒖옉 吏??
    startup_delay = st.slider(
        "?꾨줈?몄뒪 ?쒖옉 吏??(珥?",
        min_value=0,
        max_value=10,
        value=settings["system"]["process_startup_delay"]
    )
    settings["system"]["process_startup_delay"] = startup_delay
    
    # 濡쒓렇 ?덈꺼
    log_level = st.selectbox(
        "濡쒓렇 ?덈꺼",
        options=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
        index=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"].index(
            settings["system"]["log_level"]
        )
    )
    settings["system"]["log_level"] = log_level

with tab3:
    st.subheader("?렓 UI ?ㅼ젙")
    
    # 湲곕낯 ?뚮쭏
    theme = st.selectbox(
        "湲곕낯 ?뚮쭏",
        options=["light", "dark"],
        index=["light", "dark"].index(settings["ui"]["default_theme"])
    )
    settings["ui"]["default_theme"] = theme
    
    # ?먮룞 ?덈줈怨좎묠 媛꾧꺽
    refresh_interval = st.slider(
        "?먮룞 ?덈줈怨좎묠 媛꾧꺽 (珥?",
        min_value=10,
        max_value=300,
        value=settings["ui"]["auto_refresh_interval"]
    )
    settings["ui"]["auto_refresh_interval"] = refresh_interval
    
    # ?붾쾭洹??뺣낫
    show_debug = st.checkbox(
        "?붾쾭洹??뺣낫 ?쒖떆",
        value=settings["ui"]["show_debug_info"]
    )
    settings["ui"]["show_debug_info"] = show_debug

# ???踰꾪듉
st.markdown("---")
col1, col2, col3 = st.columns([1, 1, 1])

with col2:
    if st.button("?뮶 ?ㅼ젙 ???, type="primary", use_container_width=True):
        if save_settings(settings):
            st.success("???ㅼ젙???깃났?곸쑝濡???λ릺?덉뒿?덈떎!")
            st.balloons()
        else:
            st.error("???ㅼ젙 ??μ뿉 ?ㅽ뙣?덉뒿?덈떎.")

# ?꾩옱 ?ㅼ젙 ?뚯씪 寃쎈줈 ?쒖떆
st.markdown("---")
st.caption(f"?뱚 ?ㅼ젙 ?뚯씪: {config_path.absolute()}")

# ?붾쾭洹??뺣낫
if settings["ui"]["show_debug_info"]:
    st.markdown("---")
    st.subheader("?뵇 ?붾쾭洹??뺣낫")
    st.json(settings)

