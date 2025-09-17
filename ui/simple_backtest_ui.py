import streamlit as st
import requests
import json
import datetime
import time

# ?섏씠吏 ?ㅼ젙
st.set_page_config(
    page_title="Passivbot Spot/Futures 諛깊뀒?ㅽ듃", 
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("?쨼 PassivBot Spot/Futures 諛깊뀒?ㅽ듃 ?쒖뒪??)
st.markdown("**Spot怨?Futures 嫄곕옒瑜?紐⑤몢 吏?먰븯??諛깊뀒?ㅽ듃 ?쒖뒪??*")

# ?ъ씠?쒕컮 ?ㅼ젙
with st.sidebar:
    st.header("?숋툘 ?쒕쾭 ?ㅼ젙")
    backtest_url = st.text_input("諛깊뀒?ㅽ듃 ?쒕쾭 二쇱냼", value="http://localhost:8009")
    
    # ?쒕쾭 ?곌껐 ?곹깭 ?뺤씤
    try:
        response = requests.get(f"{backtest_url}/health", timeout=2)
        if response.status_code == 200:
            health_data = response.json()
            st.success("?윟 諛깊뀒?ㅽ듃 ?쒕쾭 ?곌껐??)
            st.info(f"吏??嫄곕옒 ??? {', '.join(health_data.get('trading_types', []))}")
        else:
            st.error("?뵶 諛깊뀒?ㅽ듃 ?쒕쾭 ?ㅻ쪟")
    except:
        st.error("?뵶 諛깊뀒?ㅽ듃 ?쒕쾭 ?곌껐 ?ㅽ뙣")

# 硫붿씤 而⑦뀗痢?
st.header("?㎦ Spot/Futures 諛깊뀒?ㅽ듃")

# 諛깊뀒?ㅽ듃 ?ㅼ젙
col1, col2 = st.columns(2)

with col1:
    st.subheader("?숋툘 湲곕낯 ?ㅼ젙")
    
    config_path = st.selectbox(
        "?ㅼ젙 ?뚯씪",
        ["configs/template.json", "configs/myconfig.json"],
        key="config_select"
    )
    
    start_date = st.date_input("?쒖옉 ?좎쭨", value=datetime.date(2024, 1, 1))
    end_date = st.date_input("醫낅즺 ?좎쭨", value=datetime.date(2024, 12, 31))

with col2:
    st.subheader("?렞 嫄곕옒 ?ㅼ젙")
    
    exchange = st.selectbox("嫄곕옒??, ["okx", "binance", "bybit"])
    
    # 嫄곕옒 ????좏깮
    trading_type = st.radio(
        "嫄곕옒 ???, 
        ["futures", "spot"],
        format_func=lambda x: f"?뵰 ?좊Ъ嫄곕옒 (Futures)" if x == "futures" else f"?뮥 ?꾨Ъ嫄곕옒 (Spot)",
        help="?좊Ъ嫄곕옒: ?덈쾭由ъ? 吏??n?꾨Ъ嫄곕옒: ?덉쟾??留ㅻℓ"
    )
    
    # ?щ낵 ?낅젰
    if trading_type == "spot":
        st.info("?뮥 **?꾨Ъ嫄곕옒 ?щ낵 ?덉떆**\n- BTC, ETH, SOL")
        placeholder = "BTC (?먮룞蹂?? BTC-USDT)"
    else:
        st.info("?뵰 **?좊Ъ嫄곕옒 ?щ낵 ?덉떆**\n- BTC, ETH, SOL")
        placeholder = "BTC (?먮룞蹂?? BTC-USDT-SWAP)"
    
    symbol = st.text_input("?щ낵", placeholder=placeholder)

# ?ㅽ뻾 踰꾪듉怨?寃곌낵
if symbol:
    st.divider()
    
    # ?ㅼ젙 ?붿빟
    col_summary1, col_summary2, col_summary3 = st.columns(3)
    
    with col_summary1:
        st.metric("嫄곕옒??, exchange.upper())
        st.metric("嫄곕옒 ???, "?좊Ъ" if trading_type == "futures" else "?꾨Ъ")
    
    with col_summary2:
        st.metric("?щ낵", symbol)
        st.metric("湲곌컙", f"{start_date} ~ {end_date}")
    
    with col_summary3:
        # ?덉긽 蹂???뺤떇
        if trading_type == "spot":
            if exchange == "okx":
                formatted = f"{symbol.upper()}-USDT" if "-" not in symbol else symbol.upper()
            else:
                formatted = f"{symbol.upper()}USDT" if "USDT" not in symbol else symbol.upper()
        else:
            if exchange == "okx":
                if "-SWAP" not in symbol:
                    if "-" not in symbol:
                        formatted = f"{symbol.upper()}-USDT-SWAP"
                    else:
                        formatted = f"{symbol.upper()}-SWAP"
                else:
                    formatted = symbol.upper()
            else:
                formatted = f"{symbol.upper()}USDT" if "USDT" not in symbol else symbol.upper()
        
        st.metric("蹂?섎맂 ?щ낵", formatted)
    
    # ?ㅽ뻾 踰꾪듉
    col_run, col_status = st.columns([1, 2])
    
    with col_run:
        if st.button("?? 諛깊뀒?ㅽ듃 ?ㅽ뻾", type="primary"):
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
                    st.success(f"??{trading_type.upper()} 諛깊뀒?ㅽ듃 ?쒖옉!")
                    st.balloons()
                    
                    st.info(f"""
                    ?렞 **諛깊뀒?ㅽ듃 ?뺣낫**
                    - ?묒뾽 ID: `{result.get('task_id')}`
                    - ?먮낯 ?щ낵: `{result.get('original_symbol')}`
                    - 蹂?섎맂 ?щ낵: `{result.get('symbol')}`
                    - 嫄곕옒 ??? `{result.get('trading_type').upper()}`
                    """)
                    
                    st.session_state['current_task'] = result.get('task_id')
                else:
                    st.error(f"諛깊뀒?ㅽ듃 ?쒖옉 ?ㅽ뙣: {response.status_code}")
                    
            except Exception as e:
                st.error(f"???ㅻ쪟: {str(e)}")
    
    # ?곹깭 紐⑤땲?곕쭅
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
                        st.info(f"?봽 ?ㅽ뻾 以?.. {progress}%")
                        st.progress(progress / 100)
                    elif status == 'completed':
                        st.success("???꾨즺!")
                        
                        # 寃곌낵 ?먮룞 ?쒖떆
                        try:
                            result_response = requests.get(f"{backtest_url}/backtest/result/{task_id}")
                            if result_response.status_code == 200:
                                result_data = result_response.json()
                                if result_data.get('status') == 'completed':
                                    with st.expander("?뱤 諛깊뀒?ㅽ듃 寃곌낵", expanded=True):
                                        result = result_data.get('result', {})
                                        
                                        # 硫붿씤 吏?쒕? 移대뱶 ?뺥깭濡??쒖떆
                                        col_r1, col_r2, col_r3 = st.columns(3)
                                        with col_r1:
                                            st.metric("珥??섏씡瑜?, result.get('珥??섏씡瑜?, 'N/A'))
                                            st.metric("?밸쪧", result.get('?밸쪧', 'N/A'))
                                        with col_r2:
                                            st.metric("理쒕? ?숉룺", result.get('理쒕? ?숉룺', 'N/A'))
                                            st.metric("嫄곕옒 ?잛닔", result.get('珥?嫄곕옒 ?잛닔', 'N/A'))
                                        with col_r3:
                                            st.metric("?ㅽ봽 鍮꾩쑉", result.get('?ㅽ봽 鍮꾩쑉', 'N/A'))
                                            st.metric("?쒖닔??, result.get('?쒖닔??, 'N/A'))
                                        
                                        # ?곸꽭 寃곌낵 JSON
                                        with st.expander("?곸꽭 寃곌낵 ?곗씠??):
                                            st.json(result)
                        except Exception as e:
                            st.error(f"寃곌낵 議고쉶 ?ㅽ뙣: {str(e)}")
                        
                        # ??諛깊뀒?ㅽ듃 踰꾪듉
                        if st.button("?봽 ??諛깊뀒?ㅽ듃", key="new_backtest"):
                            del st.session_state['current_task']
                            st.rerun()
                            
                        # ?묒뾽 湲곕줉 ??젣 踰꾪듉
                        if st.button("?뿊截??묒뾽 湲곕줉 ??젣", key="clear_completed"):
                            del st.session_state['current_task']
                            st.rerun()
                    elif status == 'error':
                        st.error(f"???ㅽ뙣: {task_info.get('error')}")
                    
                    if st.button("?뿊截??묒뾽 湲곕줉 ??젣"):
                        del st.session_state['current_task']
                        st.rerun()
                        
            except Exception as e:
                st.error(f"?곹깭 議고쉶 ?ㅻ쪟: {str(e)}")
                if st.button("?뿊截??ㅻ쪟 湲곕줉 ??젣"):
                    del st.session_state['current_task']
                    st.rerun()

# ?щ낵 ?뺤떇 ?덈궡
st.divider()
st.subheader("?뱴 ?щ낵 ?뺤떇 ?덈궡")

col_guide1, col_guide2 = st.columns(2)

with col_guide1:
    st.markdown("""
    **?뮥 ?꾨Ъ嫄곕옒 (Spot)**
    - OKX: BTC-USDT, ETH-USDT
    - Binance/Bybit: BTCUSDT, ETHUSDT
    - ?낅젰 ?덉떆: BTC, ETH, SOL
    """)

with col_guide2:
    st.markdown("""
    **?뵰 ?좊Ъ嫄곕옒 (Futures)**
    - OKX: BTC-USDT-SWAP, ETH-USDT-SWAP
    - Binance/Bybit: BTCUSDT, ETHUSDT
    - ?낅젰 ?덉떆: BTC, ETH, SOL
    """)

st.info("?뮕 **??*: ?щ낵留??낅젰?섎㈃ 嫄곕옒?뚯? 嫄곕옒??낆뿉 留욊쾶 ?먮룞?쇰줈 蹂?섎맗?덈떎!")

# ?먮룞 ?덈줈怨좎묠 (諛깊뀒?ㅽ듃媛 吏꾪뻾 以묒씪 ?뚮쭔)
if st.session_state.get('current_task'):
    # ?꾩옱 ?묒뾽 ?곹깭 ?뺤씤
    try:
        task_id = st.session_state['current_task']
        response = requests.get(f"{backtest_url}/backtest/status/{task_id}", timeout=2)
        if response.status_code == 200:
            task_info = response.json()
            status = task_info.get('status')
            
            # ?ㅽ뻾 以묒씪 ?뚮쭔 ?먮룞 ?덈줈怨좎묠
            if status == 'running':
                time.sleep(3)
                st.rerun()
    except:
        pass  # ?먮윭媛 諛쒖깮?섎㈃ ?먮룞 ?덈줈怨좎묠 以묒?

