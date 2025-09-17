import streamlit as st
import requests
import json
import os
import time
import datetime
import pandas as pd
from ui.utils import coerce_number


# Helper: safely coerce a value to int or float for Streamlit numeric widgets
def _coerce_number(value, default=None, to_type=float):
    # wrapper to preserve previous symbol for backward compatibility
    return coerce_number(value, default=default, to_type=to_type)

# ?섏씠吏 ?ㅼ젙
st.set_page_config(
    page_title="Passivbot UI", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# ?먮룞 ?덈줈怨좎묠???꾪븳 ?몄뀡 ?곹깭 珥덇린??
if 'auto_refresh' not in st.session_state:
    st.session_state.auto_refresh = True
if 'refresh_interval' not in st.session_state:
    st.session_state.refresh_interval = 5

st.title("Passivbot MVP UI")
st.markdown("**간단한 웹 UI로 로컬 Passivbot 인스턴스를 제어하고 모니터링합니다.**")

# ?ъ씠?쒕컮 - ?꾩뿭 ?ㅼ젙
with st.sidebar:
    st.header("UI 설정")
    
    # API ?쒕쾭 ?ㅼ젙
    api_url = st.text_input("API ?쒕쾭 二쇱냼", value="http://localhost:8003", key="api_url_input")
    
    # 자동 새로고침 설정
    st.subheader("자동 새로고침")
    auto_refresh = st.checkbox("자동 새로고침 실행", value=st.session_state.auto_refresh, key="sidebar_auto_refresh")
    _ri = st.session_state.get('refresh_interval', 5)
    _ri = _coerce_number(_ri, default=5, to_type=int)
    refresh_interval = st.slider("간격(초)", min_value=1, max_value=30, value=_ri, key="sidebar_refresh_interval")
    
    # ?몄뀡 ?곹깭 ?낅뜲?댄듃
    st.session_state.auto_refresh = auto_refresh
    st.session_state.refresh_interval = refresh_interval
    
    if st.button("?봽 利됱떆 ?덈줈怨좎묠", key="sidebar_refresh_button"):
        st.rerun()
    
    # ?곌껐 ?곹깭 ?쒖떆
    st.subheader("?뵕 ?곌껐 ?곹깭")
    try:
        response = requests.get(f"{api_url}/status", timeout=2)
        if response.status_code == 200:
            st.success("?윟 API ?쒕쾭 ?곌껐??")
        else:
            st.error("?뵶 API ?쒕쾭 ?ㅻ쪟")
    except:
        st.error("?뵶 API ?쒕쾭 ?곌껐 ?ㅽ뙣")
    
    # ?쒖뒪???뺣낫
    st.subheader("?뱤 ?쒖뒪???뺣낫")
    st.write(f"**留덉?留??낅뜲?댄듃:** {st.session_state.get('last_update', 'N/A')}")
    
    # 鍮좊Ⅸ ?≪뀡
    st.subheader("??鍮좊Ⅸ ?≪뀡")
    if st.button("?썞 湲닿툒 以묒?", type="primary", key="sidebar_emergency_stop"):
        try:
            resp = requests.post(f"{api_url}/stop")
            st.success("湲닿툒 以묒? ?좏샇 ?꾩넚??")
        except:
            st.error("湲닿툒 以묒? ?ㅽ뙣")

# 硫붿씤 而⑦뀗痢좊? ??쑝濡?援ъ꽦
tab1, tab2, tab3, tab4, tab5 = st.tabs(["Live / Controls", "Bot Status", "Backtest", "Portfolio", "Settings"])

with tab1:
    # Config upload / Bot controls
    st.header("Config 업로드 및 Bot 제어")
    # uploader
    config_file = st.file_uploader("Config file upload (e.g. myconfig.json)", type=["json"], key="config_file_uploader")
    # initialize session storage for uploaded config
    if '_uploaded_config_path' not in st.session_state:
        st.session_state['_uploaded_config_path'] = None
    if '_uploaded_config_text' not in st.session_state:
        st.session_state['_uploaded_config_text'] = None

    if config_file is not None:
        upload_path = os.path.join("uploaded_config.json")
        try:
            with open(upload_path, "wb") as f:
                f.write(config_file.read())
            st.success(f"Config uploaded to {upload_path}.")
            try:
                with open(upload_path, "r", encoding="utf-8") as f:
                    cfg = json.load(f)
                cfg_text = json.dumps(cfg, indent=2)
                st.session_state['_uploaded_config_path'] = upload_path
                st.session_state['_uploaded_config_text'] = cfg_text
            except Exception as e:
                st.error(f"Uploaded file saved but failed to parse JSON: {e}")

    # editor (restore from session if present)
    editor_default = st.session_state.get('_uploaded_config_text', '')
    edited = st.text_area("Edit config file", value=editor_default, height=300, key="config_editor")

    # Save edited config
    if st.button("Save edited config", key="config_save_button"):
        cfg_to_save = st.session_state.get('_uploaded_config_path')
        edited_text = st.session_state.get('config_editor', '')
        if cfg_to_save and edited_text:
            try:
                with open(cfg_to_save, "w", encoding="utf-8") as f:
                    f.write(edited_text)
                st.success("Config file saved.")
                st.session_state['_uploaded_config_text'] = edited_text
            except Exception as e:
                st.error(f"Failed to save config: {e}")
        else:
            st.error("No uploaded config to save. Please upload a config first.")

    # Manual config path for start commands
    st.header("Bot 실행/중지")
    manual_config_path = st.text_input("Config 파일 경로 (옵션)", value="ui/uploaded_config.json", key="manual_config_path_input")

    col_status, col_diag = st.columns(2)

    with col_status:
        st.subheader("API 상태:")
        try:
            response = requests.get(f"{api_url}/status", timeout=5)
            if response.status_code == 200:
                st.json(response.json())
            else:
                st.error(f"API 응답 오류: HTTP {response.status_code}")
        except requests.exceptions.RequestException as e:
            st.error(f"API 연결 실패: {e}")

    with col_diag:
        st.subheader("진단")
        c1, c2 = st.columns(2)
        if c1.button("Health 체크", key="health_check_button"):
            try:
                r = requests.get(f"{api_url}/health", timeout=5)
                st.write(r.status_code)
                st.code(r.text)
            except requests.exceptions.RequestException as e:
                st.error(f"health 체크 실패: {e}")
        if c2.button("Diag ( /diag )", key="diag_check_button"):
            try:
                r = requests.get(f"{api_url}/diag", timeout=5)
                st.code(r.text)
                try:
                    st.json(r.json())
                except Exception:
                    pass
            except requests.exceptions.RequestException as e:
                st.error(f"diag 호출 실패: {e}")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Preflight", key="preflight_check_button"):
            chosen = st.session_state.get('_uploaded_config_path') or manual_config_path
            try:
                resp = requests.post(f"{api_url}/preflight", json={"config_path": chosen}, timeout=10)
                st.code(resp.text)
                if resp.ok:
                    try:
                        st.json(resp.json())
                    except Exception:
                        pass
            except requests.exceptions.RequestException as e:
                st.error(str(e))
        if st.button("Start Bot", key="bot_start_button"):
            chosen = st.session_state.get('_uploaded_config_path') or manual_config_path
            try:
                resp = requests.post(f"{api_url}/start", json={"config_path": chosen}, timeout=10)
                st.info(f"Start: {resp.text}")
            except requests.exceptions.RequestException as e:
                st.error(str(e))
    with col2:
        if st.button("Stop Bot", key="bot_stop_button"):
            try:
                resp = requests.post(f"{api_url}/stop")
                st.info(f"Stop: {resp.text}")
            except requests.exceptions.RequestException as e:
                st.error(str(e))

with tab2:
    # ?ㅼ떆媛??곹깭 紐⑤땲?곕쭅
    st.header("Bot Status")

    refresh_interval = st.slider("새로고침 간격(초)", min_value=1, max_value=30, value=5, key="main_refresh_interval")
    auto_refresh = st.checkbox("자동 새로고침 실행?", value=True, key="main_auto_refresh")

    if st.button("?봽 利됱떆 ?덈줈怨좎묠", key="main_refresh_button") or auto_refresh:
        try:
                with st.spinner("Fetching status..."):
                status_response = requests.get(f"{api_url}/status", timeout=5)
                if status_response.status_code == 200:
                    status = status_response.json()
                    
                    # 湲곕낯 ?곹깭 ?뺣낫
                    st.subheader("Bot / Exchange")
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.metric("Status", status.get('status', 'Unknown'))
                        st.metric("Exchange", status.get('exchange', 'N/A'))
                        st.metric("Test mode", "ON" if status.get('test_mode') else "OFF")
                    
                    with col2:
                        balance = status.get('balance', 0)
                        if isinstance(balance, (int, float)):
                            st.metric("Balance", f"{balance:.6f}")
                        else:
                            st.metric("?붽퀬", str(balance))
                        
                        positions = status.get('positions', {})
                        st.metric("Open positions", len(positions))
                        orders = status.get('orders', {})
                        st.metric("Open orders", len(orders))
                    
                    with col3:
                        pid = status.get('pid', 'N/A')
                        st.metric("Process ID", str(pid))
                        st.metric("API configured", "Yes" if status.get('api_configured') else "No")
                        running = status.get('bot_running', False)
                        st.metric("Bot running", "Running" if running else "Stopped")
                    
                    # ?곸꽭 ?뺣낫 ?뱀뀡
                    if positions:
                        st.subheader("?뮳 ?ъ????곸꽭")
                        st.json(positions)
                    
                    if orders:
                        st.subheader("?뱥 二쇰Ц ?곸꽭")
                        st.json(orders)
                        
                    # 留덉?留??낅뜲?댄듃 ?쒓컙 湲곕줉
                    st.session_state['last_update'] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    
                else:
                    st.error(f"API ?쒕쾭 ?ㅻ쪟: HTTP {status_response.status_code}")
                    
        except requests.exceptions.ConnectionError:
            st.error("?좑툘 API ?쒕쾭???곌껐?????놁뒿?덈떎.")
        except requests.exceptions.Timeout:
            st.error("?깍툘 API ?쒕쾭 ?묐떟 ?쒓컙 珥덇낵")
        except Exception as e:
            st.error(f"???ㅻ쪟 諛쒖깮: {str(e)}")

with tab3:
    # 諛깊뀒?ㅽ듃 ??
    st.header("백테스트 실행")
    
    # 諛깊뀒?ㅽ듃 ?ㅼ젙
    st.subheader("?숋툘 諛깊뀒?ㅽ듃 ?ㅼ젙")
    col1, col2 = st.columns(2)
    
    with col1:
        backtest_config = st.selectbox(
            "?ㅼ젙 ?뚯씪 ?좏깮",
            ["ui/uploaded_config.json", "configs/template.json", "configs/myconfig.json"],
            key="backtest_config_select"
        )
        
        start_date = st.date_input("?쒖옉 ?좎쭨", key="backtest_start_date")
        end_date = st.date_input("醫낅즺 ?좎쭨", key="backtest_end_date")
    
    with col2:
        symbol = st.text_input("심볼 (예: BTC/USDT)", placeholder="예: BTC/USDT", key="backtest_symbol")
        exchange = st.selectbox("거래소", ["okx", "binance", "bybit"], key="backtest_exchange")
    
    # 諛깊뀒?ㅽ듃 ?ㅽ뻾
    if st.button("?? 諛깊뀒?ㅽ듃 ?ㅽ뻾", key="run_backtest_button"):
        with st.spinner("諛깊뀒?ㅽ듃 ?ㅽ뻾 以?.. (理쒕? 5遺??뚯슂)"):
            try:
                backtest_data = {
                    "config_path": backtest_config,
                    "exchange": exchange
                }
                
                if start_date:
                    backtest_data["start_date"] = start_date.strftime("%Y-%m-%d")
                if end_date:
                    backtest_data["end_date"] = end_date.strftime("%Y-%m-%d")
                if symbol:
                    backtest_data["symbol"] = symbol
                
                response = requests.post(f"{api_url}/backtest", json=backtest_data, timeout=310)
                
                if response.status_code == 200:
                    result = response.json()
                    st.success("??諛깊뀒?ㅽ듃媛 ?깃났?곸쑝濡??꾨즺?섏뿀?듬땲??")
                    
                    # 寃곌낵 ?쒖떆
                    if "results" in result:
                        st.subheader("?뱤 諛깊뀒?ㅽ듃 寃곌낵")
                        st.json(result["results"])
                    
                    if "stdout" in result:
                        st.subheader("?뱷 ?ㅽ뻾 濡쒓렇")
                        st.code(result["stdout"])
                        
                else:
                    st.error(f"諛깊뀒?ㅽ듃 ?ㅽ뙣: {response.status_code}")
                    st.code(response.text)
                    
            except requests.exceptions.Timeout:
                st.error("?깍툘 諛깊뀒?ㅽ듃 ?쒓컙 珥덇낵 (5遺?")
            except Exception as e:
                st.error(f"??諛깊뀒?ㅽ듃 ?ㅻ쪟: {str(e)}")
    
    # 諛깊뀒?ㅽ듃 寃곌낵 ?덉뒪?좊━
    st.subheader("?뱥 諛깊뀒?ㅽ듃 寃곌낵 ?덉뒪?좊━")
    if st.button("?봽 寃곌낵 紐⑸줉 ?덈줈怨좎묠", key="refresh_backtest_results"):
        try:
            response = requests.get(f"{api_url}/backtest/results", timeout=10)
            if response.status_code == 200:
                results = response.json().get("results", [])
                
                if results:
                    # 寃곌낵 紐⑸줉???뚯씠釉붾줈 ?쒖떆
                    df = pd.DataFrame(results)
                    df['created_time'] = pd.to_datetime(df['created_time'], unit='s')
                    df = df.sort_values('created_time', ascending=False)
                    
                    st.dataframe(df, use_container_width=True)
                    
                    # ?좏깮??寃곌낵 ?곸꽭 蹂닿린
                    if len(results) > 0:
                        selected_file = st.selectbox("?곸꽭 蹂닿린??寃곌낵 ?좏깮", 
                                                   [r["filename"] for r in results],
                                                   key="select_backtest_result")
                        
                        if st.button("?뱤 ?곸꽭 寃곌낵 蹂닿린", key="view_backtest_detail"):
                            detail_response = requests.get(f"{api_url}/backtest/results/{selected_file}")
                            if detail_response.status_code == 200:
                                st.json(detail_response.json())
                            else:
                                st.error("寃곌낵 ?뚯씪??遺덈윭?????놁뒿?덈떎.")
                else:
                    st.info("?꾩쭅 諛깊뀒?ㅽ듃 寃곌낵媛 ?놁뒿?덈떎.")
            else:
                st.error("寃곌낵 紐⑸줉??媛?몄삱 ???놁뒿?덈떎.")
        except Exception as e:
            st.error(f"?ㅻ쪟: {str(e)}")

with tab4:
    st.header("?뱢 李⑦듃 諛?遺꾩꽍")
    st.info("李⑦듃 湲곕뒫? 媛쒕컻 以묒엯?덈떎.")

with tab5:
    st.header("?숋툘 怨좉툒 ?ㅼ젙")
    st.info("怨좉툒 ?ㅼ젙 湲곕뒫? 媛쒕컻 以묒엯?덈떎.")

# Auto-refresh protection: enforce minimum interval and use session to avoid tight reruns
_min_interval = 1
try:
    _ri = int(st.session_state.get('refresh_interval', refresh_interval))
except Exception:
    _ri = refresh_interval if isinstance(refresh_interval, int) else 5
_ri = max(_ri, _min_interval)
if st.session_state.get('auto_refresh', auto_refresh):
    last = st.session_state.get('_last_auto_refresh', 0)
    now_ts = time.time()
    if now_ts - last >= _ri:
        st.session_state['_last_auto_refresh'] = now_ts
        time.sleep(_ri)
        try:
            st.rerun()
        except Exception:
            # in some environments rerun may be unavailable; swallow to avoid crash
            pass

