import streamlit as st
import requests
import json
import datetime
import time

# Simple, cleaned backtest UI
st.set_page_config(page_title="Passivbot Backtest", layout="wide")

st.title("PassivBot Simple Backtest")
st.markdown("Backtest runner for spot and futures strategies.")

with st.sidebar:
    st.header("Backtest service")
    backtest_url = st.text_input("Backtest API URL", value="http://localhost:8009")
    try:
        response = requests.get(f"{backtest_url}/health", timeout=2)
        if response.status_code == 200:
            health_data = response.json()
            st.success("Backtest service healthy")
            st.info(f"Supported trading types: {', '.join(health_data.get('trading_types', []))}")
        else:
            st.error("Backtest service returned error")
    except Exception:
        st.error("Could not reach backtest service")

st.header("Simple Spot/Futures Backtest")

col1, col2 = st.columns(2)
with col1:
    st.subheader("Backtest options")
    config_path = st.selectbox("Config file", ["configs/template.json", "configs/myconfig.json"], key="config_select")
    start_date = st.date_input("Start date", value=datetime.date(2024, 1, 1))
    end_date = st.date_input("End date", value=datetime.date(2024, 12, 31))

with col2:
    st.subheader("Market options")
    exchange = st.selectbox("Exchange", ["okx", "binance", "bybit"])
    trading_type = st.radio("Trading type", ["futures", "spot"], format_func=lambda x: "Futures" if x == "futures" else "Spot", help="Choose futures or spot market")
    if trading_type == "spot":
        placeholder = "BTC (e.g. BTC-USDT)"
    else:
        placeholder = "BTC (e.g. BTC-USDT-SWAP)"
    symbol = st.text_input("Symbol", placeholder=placeholder)

if symbol:
    st.divider()
    col_summary1, col_summary2, col_summary3 = st.columns(3)
    with col_summary1:
        st.metric("Exchange", exchange.upper())
        st.metric("Market", "Futures" if trading_type == "futures" else "Spot")
    with col_summary2:
        st.metric("Symbol", symbol)
        st.metric("Range", f"{start_date} ~ {end_date}")
    with col_summary3:
        if trading_type == "spot":
            formatted = f"{symbol.upper()}-USDT" if "-" not in symbol else symbol.upper()
        else:
            formatted = f"{symbol.upper()}-USDT-SWAP" if "SWAP" not in symbol else symbol.upper()
        st.metric("Formatted symbol", formatted)

    col_run, col_status = st.columns([1, 2])
    with col_run:
        if st.button("Run backtest", type="primary"):
            backtest_data = {
                "symbol": symbol,
                "config_path": config_path,
                "exchange": exchange,
                "trading_type": trading_type,
                "start_date": start_date.strftime("%Y-%m-%d"),
                "end_date": end_date.strftime("%Y-%m-%d")
            }
            try:
                response = requests.post(f"{backtest_url}/backtest/start", json=backtest_data, timeout=30)
                if response.status_code == 200:
                    result = response.json()
                    st.success(f"{trading_type.upper()} backtest started!")
                    st.balloons()
                    st.info(f"Task ID: {result.get('task_id')}")
                    st.session_state['current_task'] = result.get('task_id')
                else:
                    st.error(f"Backtest start failed: {response.status_code}")
            except Exception as e:
                st.error(f"Error: {str(e)}")

    with col_status:
        if 'current_task' in st.session_state:
            task_id = st.session_state['current_task']
            try:
                response = requests.get(f"{backtest_url}/backtest/status/{task_id}")
                if response.status_code == 200:
                    task_info = response.json()
                    status = task_info.get('status')
                    progress = task_info.get('progress', 0)
                    if status == 'running':
                        st.info(f"Backtest running: {progress}%")
                        st.progress(progress / 100)
                    elif status == 'completed':
                        st.success("Backtest completed")
                        try:
                            result_response = requests.get(f"{backtest_url}/backtest/result/{task_id}")
                            if result_response.status_code == 200:
                                result_data = result_response.json()
                                with st.expander("Backtest result", expanded=True):
                                    st.json(result_data)
                        except Exception as e:
                            st.error(f"Result fetch error: {str(e)}")
                        if st.button("Start new backtest", key="new_backtest"):
                            del st.session_state['current_task']
                            st.rerun()
            except Exception as e:
                st.error(f"Status check error: {str(e)}")

st.divider()
st.subheader("Symbol guide")
col_guide1, col_guide2 = st.columns(2)
with col_guide1:
    st.markdown("""
    **Spot (examples)**
    - OKX: BTC-USDT, ETH-USDT
    - Binance/Bybit: BTCUSDT, ETHUSDT
    """)
with col_guide2:
    st.markdown("""
    **Futures (examples)**
    - OKX: BTC-USDT-SWAP
    - Binance/Bybit: BTCUSDT
    """)

if st.session_state.get('current_task'):
    try:
        task_id = st.session_state['current_task']
        response = requests.get(f"{backtest_url}/backtest/status/{task_id}", timeout=2)
        if response.status_code == 200 and response.json().get('status') == 'running':
            time.sleep(3)
            st.rerun()
    except Exception:
        pass

